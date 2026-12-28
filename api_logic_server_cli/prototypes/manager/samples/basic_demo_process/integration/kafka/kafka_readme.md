# Kafka Integration

> **Need a live broker?** It is one container per machine, not per project: set it up once from the Manager
> `README.md`, section *Containers: Podman or Docker*. You do not need it to develop: the debug endpoint and
> fallback mode below work without Kafka.

Full docs: [Integration-EAI](https://apilogicserver.github.io/Docs/Integration-EAI/)

To see a Sample Integration, [click here](https://apilogicserver.github.io/Docs/Sample-Integration/).

Use AI to describe the Kafka integration you want. The prompt can be plain text or Gherkin-style; this readme takes no position on format.

## Sending: deferred by default

A message your rules send is **saved with the data, then sent after the commit** (`deferred=True`, the `sys_outbox` table):

- **Kafka is down:** the message waits, and a timer (`outbox_retry`) sends it when Kafka is back.
- **The transaction fails:** there is no message.
- **A message can arrive twice** (the server stopped at the wrong moment), so receivers must accept a duplicate.

To see what is waiting, look at **SysOutbox** in the Admin App. How it works: `integration/kafka/outbox.py`.

## What you don't have to ask for

Three things below are built into every Kafka subscriber this platform generates —
structural guarantees of the platform, not decisions left to your prompt. You will
not find them mentioned in the example prompt below, and that's deliberate:

1. **The 2-message pattern is always used.** Every generated subscriber saves the
   raw payload first (Tx 1, always commits), then parses and persists in a second
   transaction (Tx 2). A single-transaction consumer that parses inline is never
   generated, whether or not your prompt mentions "2-message pattern" — it's the
   platform's mandatory design, not an option you opt into. See
   `docs/training/eai_subscribe.md` § Critical Design Decision.
2. **Failures are never silent.** If Tx 2 fails (a bad lookup, a rejected business
   rule), the blob row is left with `is_processed = False` **and** an `error_text`
   column recording *why* — queryable directly (`SELECT id, error_text FROM
   <topic>_message WHERE is_processed = 0`), not something you have to dig out of
   a server log. This is as mandatory as the 2-message pattern itself.
3. **Business logic is enforced automatically, on every path.** Whatever
   declarative rules govern your domain (constraints, derivations) fire the same
   way whether the triggering write came from this Kafka consumer, a REST call, a
   custom API, or the Admin App — LogicBank hooks the database commit itself, so
   there's no way to reach the database without going through the rules. Your
   prompt never needs to say "and enforce the existing rules here too."

## Testing helpers — quick reference

These exist so you can develop and test a Kafka pipeline without ever standing up
Kafka, and so live-Kafka testing is repeatable once you do. Details for each are
in the matching section below.

- **No Kafka needed for development.** The `/consume_debug/<topic>` endpoint runs
  the identical parse/persist code the live consumer uses — same mapper, same
  lookups, same LogicBank rules — just triggered by a curl instead of a topic
  message. Build and verify the whole pipeline before ever touching Docker.
- **The server tolerates Kafka being down.** No broker running is not an error
  condition: the server starts normally (`Kafka mode: FALLBACK` in the log) and a
  publish attempt logs a delivery failure after a short timeout instead of
  crashing the request. You will not get paged by "Kafka isn't up yet."
- **Topic setup is one script, not a manual `kafka-topics.sh` dance.** The
  generated `<topic>_reset.sh` both *creates* the topics the first time and resets
  them (delete + recreate, so consumer offsets and old messages don't leak
  between runs) every time after — same command either way.
- **A DB-only reset script exists too**, separate from the topic reset, for
  clearing domain/blob rows between reruns without touching Kafka at all.

## Example

```text
Subscribe to Kafka topic `order_b2b`.

The inbound message format is in `integration/kafka/message_formats/order_b2b.json`.

Field mappings:
- `Account` -> lookup Customer by name, set customer_id
- `Items.Name` -> lookup Product by name
- `Items.QuantityOrdered` -> Item.quantity

Also create a `/consume_debug/order_b2b` endpoint so the flow can be tested without Kafka.
```

Note what's absent from that prompt: no mention of the 2-message pattern, no
mention of error capture, no mention of enforcing existing business rules — all
three happen regardless, per the section above.

Typical generated artifacts include:

- a subscribe handler in `integration/kafka/kafka_subscribe_discovery/`
- a mapper in `integration/`
- a debug endpoint in `api/api_discovery/`
- optional reset/test helpers for repeatable runs

---

## Debug Endpoint (no Kafka required)

`APILOGICPROJECT_CONSUME_DEBUG=true` must be set in `config/default.env`.

The debug endpoint should run the same parse and persist flow as the Kafka consumer, but against a local fixture file instead of a live topic.

```bash
curl 'http://localhost:5656/consume_debug/<topic>?file=integration/kafka/message_formats/<topic>.json'
```

**One real difference from the live Kafka path:** on success, the debug endpoint
creates the blob row itself (single transaction, `is_processed=True` from the
start) — there's no separate Tx 1/Tx 2 to observe. On *failure*, this means no blob
row is created at all, so `error_text` has nothing to attach to; the error only
shows up in the HTTP response and the server log. The `error_text` capture is a
property of the live 2-message Kafka path specifically (Tx 1 already committed the
blob before Tx 2 can fail) — to see it in action, use Live Kafka Test below.

Expected response shape:

```json
{"success": true, "topic": "<topic>", "blob_id": 1}
```

---

## Reset Helpers

Run reset helpers from the **project root** between test reruns.

Typical helpers:

| Script | Purpose |
|---|---|
| `bash integration/kafka/<topic>_reset_db.sh` | Clears domain/blob tables for repeatable reruns |
| `bash integration/kafka/<topic>_reset.sh` | Deletes and recreates Kafka topics for live-Kafka reruns |

Typical reset sequence:

```bash
bash integration/kafka/<topic>_reset_db.sh
bash integration/kafka/<topic>_reset.sh   # only needed for live-Kafka runs
```

---

## Offset Commit

Offsets are **committed by default**: after each message is handled, `FlaskKafka.py` commits its offset, so a server
restart resumes after the last message instead of reading the whole topic again (which would process every message
again, creating duplicate rows). The offset is committed whether the message succeeded or failed. That is safe in the
2-message pattern: Consumer 1 has already saved the raw message, and a failure is recorded on that row (`error_text`).

`APILOGICPROJECT_KAFKA_COMMIT_OFFSETS = false` (in `config/default.env`) turns commits off: every server start then
re-reads the whole topic. Use it only to re-run a pipeline by hand during development, never in production.

Also use a project-unique `KAFKA_CONSUMER_GROUP`: projects sharing a group share the offsets, and split the messages.
To clear test messages between runs, empty the queue: `curl -X POST http://localhost:5656/consume_debug/<topic>/reset`.

---

## Live Kafka Test

### 1. Start the broker

One `broker1` container serves every project on the machine; it is set up once, from the Manager.
See the Manager `README.md`, section *Containers: Podman or Docker*, step 4 (Kafka). It uses plain
`podman run` (or `docker run`), so Podman needs no compose provider.

This project's `integration/kafka/dockercompose_start_kafka.yml` starts the same broker with Docker:
`docker compose -f integration/kafka/dockercompose_start_kafka.yml up -d`. Do not run both: the
container name `broker1` is taken by whichever started first.

### 2. Enable Kafka in the app

In `config/default.env`:

```text
KAFKA_SERVER = localhost:9092
KAFKA_CONSUMER_GROUP = <project>-group1   # keep unique per project clone
```

Without these, the app runs in debug/fallback mode only — see "What you don't have
to ask for" above; this is expected, not an error, if you haven't set them yet.

### 3. Reset topics, start the server, publish a test message

```bash
bash integration/kafka/<topic>_reset.sh    # creates the topic(s) fresh
# F5 to start the server (after Kafka is up, so it picks up the env vars above)
python test/send_<topic>.py
```

Runtime reminders:

- Run exactly **one** server process during Kafka consume testing.
- If topics were reset while the server was running, restart the server before publishing.
- Keep the consumer group unique per cloned or renamed project.
- Stop the broker when done: `podman stop broker1` (or `docker stop broker1`).