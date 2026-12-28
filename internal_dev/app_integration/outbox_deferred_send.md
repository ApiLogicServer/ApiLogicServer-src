# Outbox: Deferred Send for Kafka Messages

**Date:** 2026-12-27
**Status:** Built 2026-12-27, for the next release. Code: `prototypes/base/integration/kafka/outbox.py`. The rest of this note is the design as proposed.

**What changed while building it:**

- A `status` column (Pending, Sent, Not Configured), and `claimed_on` for a sender's claim.
- A rule that comes with each project (`outbox_guard.py`) refuses changes to `sys_outbox` through the API. Otherwise anyone could post a message for us to send.
- The outbox has its own Kafka producer, which gives up on a message after 3 seconds. The shared one keeps it for 5 minutes, and would send it again after our retry.
- Timers have a `quiet` option, so the retry does not write to the log every minute.

**Open:** the bridge inside a subscriber (`eai_subscribe.md`) also sends before the commit, so its second step could look for the saved message too early. Not changed.

## TL;DR

- **Today, a Kafka message is sent before the commit.** It can be lost, or announce something that never happened.
- **Proposal:** save the message as a row in `sys_outbox`, in the same transaction. Send it right after the commit. A timer retries whatever was not sent.
- **In a rule, it is one argument:** `deferred=True`. Existing projects do not change.

## 1. The problem

`kafka_producer.py` sends from an `after_flush_row_event`, while the transaction is still open.

| What happens | Result today |
|---|---|
| Kafka is down, or not reachable | The error is logged, the Order still ships, and **the message is never sent** |
| The transaction fails after the send | The receiver hears about a shipment that did not happen |
| The receiver is fast | The default message is only the key, `{"id": 12}`. The receiver reads the Order through the API, and can get there before our commit |

The second case needs no database failure. In LogicBank's `after_flush` (`exec_trans_logic/listeners.py`), a row's commit constraints run *after* its after-flush events, so a constraint can refuse the transaction when the message has already gone.

**Why it matters:** in a request and reply with another system (section 6), a lost message leaves the Order waiting for an answer that will never come.

## 2. The design

1. **Save.** The rule calls `publish_kafka_message(..., deferred=True)`. This inserts a `sys_outbox` row in the current transaction. The Order and its message are both saved, or neither is.
2. **Send after the commit.** An `after_commit` listener sends the new rows and marks them sent. This is the usual path, with almost no delay.
3. **Retry.** A timer, about once a minute, sends rows that are still unsent. Usually it finds none.

Why both 2 and 3: `after_commit` alone does not help if Kafka is down, or if the server stops just after the commit. The timer alone would delay every message.

**Delivery is at least once.** If the server stops after sending but before marking the row, the message goes out again. Receivers must accept duplicates.

## 3. What to build

### The table: `sys_outbox`, one per database

| Column | Use |
|---|---|
| `id` | Primary key; also the sending order |
| `topic`, `message_key`, `payload` | The message, built when the rule runs |
| `created_on` | When it was saved |
| `sent_on` | Empty until it is sent |
| `attempts`, `last_error` | For retry and support |

It must be in the **same database as the row being announced**, or the two cannot be saved together. In a project with several databases, each one that sends messages needs its own.

### The argument

```python
kafka_producer.publish_kafka_message(topic="order_shipped", logic_row=logic_row, deferred=True)
```

- Add it to `publish_kafka_message`, `send_kafka_message`, and `send_row_to_kafka` (through its `with_args`). The shared work goes in one helper.
- **The default is `False`,** so existing projects behave as they do now.
- If `deferred=True` and there is no `sys_outbox` table, fail with a clear message. Do not fall back to an immediate send.

### Requirements and training

- The phrase **"deferred send"** in requirements asks for this.
- **People should not have to ask.** Training should have the AI write `deferred=True` for every message in new projects, and use an immediate send only when the requirements say so.
- It then shows in the rule, where a reviewer can see it.

## 4. Details to get right

- **Inserting during `after_flush`.** It is too late to add a row through the ORM. Insert directly on the session's own connection: same transaction, no rules run, and database-assigned keys are already known.
- **`after_commit` cannot run SQL on that session.** Use a new, short transaction to mark the row sent.
- **A failed send must never raise.** The Order is already saved, so a Kafka problem must not look like a failed request. Record it in `last_error`.
- **Forget the pending messages on rollback,** so a reused session does not try to send them later.
- **Shorten the wait.** The user waits for the send, up to 10 seconds today. With a retry behind it, the limit can be much shorter.
- **Two senders, one row.** The timer skips rows less than a minute old, and a sender claims a row before sending it. Several servers may share one database.
- **Order.** If message 1 for an Order fails and message 2 succeeds, they arrive out of order. Do not send a message while an earlier one with the same key is unsent.
- **No Kafka configured.** Demos log the message today. Keep that, and decide what happens to the row (section 7).
- **Timers off.** With `TIMER_MODE=off` nothing retries. With `external`, the scheduler needs an entry for this timer. Say so in the timers readme.

## 5. Tests

1. Kafka down: the Order ships and the row stays unsent. Kafka returns: the timer sends it.
2. The transaction is refused by a commit constraint: no row, and no message.
3. The server stops between the commit and the send: the message goes out after a restart.
4. A receiver that reads the Order as soon as the message arrives sees the committed state.
5. Two senders at once: the row is normally sent once.
6. Two messages with the same key, the first failing: they arrive in order.
7. `deferred` not given: behavior is unchanged.

Run on SQLite and PostgreSQL.

## 6. Example: wait for another system

An Order goes to corporate, whose workflow system replies proceed or cancel.

1. Submit moves the Order to **Awaiting Corporate**, and sends `order_for_review` (deferred).
2. Corporate sends `order_decision`: `{"order_id": 12, "decision": "proceed"}`.
3. Our consumer saves the raw message, then sets the Order's action. The Order's own rules allow it or refuse it.

The outbox makes step 1 reliable. The example also needs these, which are **not part of this proposal**:

- An id for each request, so a late reply to an earlier request is not taken for the current one
- A message to corporate if we cancel while they are deciding
- A timer for no reply
- `proceed` and `decline` accepted only from the consumer
- The Order locked while it waits

## 7. Decisions

1. **Where does the table come from?** Suggested: the AI adds it when a project first sends a message, as it does for task tables. The alternative is to put it in `starter.sqlite`.
2. **With no Kafka configured, what happens to the row?** Suggested: log the message and mark the row as not sent because Kafka is not configured, so old demo messages do not go out when someone later turns Kafka on.
3. **How long are sent rows kept?** Suggested: keep them for now, and add cleanup when someone needs it.
4. **Which sample shows it?** Suggested: `basic_demo_process`, by changing `order_shipped` to a deferred send.

## 8. A smaller first step

Moving today's send to `after_commit`, with no table, would fix the false announcements and the fast receiver. It would **not** fix lost messages, so it is worth doing only if the outbox has to wait.
