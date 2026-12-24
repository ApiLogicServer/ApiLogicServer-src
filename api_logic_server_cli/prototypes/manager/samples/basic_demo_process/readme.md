---
title: Sample_Basic_Process
do_process_code_block_titles: True
version: 1.00 (12/23/2026) - first version, from the build of samples/requirements/basic_demo_process/create_script.txt
source: docs/Sample-Basic-Process
Propagation: see api_logic_server_cli/clone_and_overlay_prototypes/create_readme.py (Manager-readme front matter: basic_demo_process)
---


<blockquote>

**TL;DR - Process: orders with multi-user process flow**


<div style="float: right; width: 330px; margin: 0 0 0.5em 1.5em;" markdown>

```mermaid
flowchart TD
    Customer -->|balance within credit limit| Order
    Order -->|amount_total = sum| Item
    Order -->|over 1,000: Submit| A[Approval task<br>sales managers]
    T((timer)) -->|Respond By passed| A
    A -->|Reject: Cancelled| Order
    A -->|Approve| W[Fulfillment task<br>warehouse]
    Order -->|1,000 or less: Submit| W
    W -->|Ship: date_shipped| Order
```

</div>

**What it is:** orders that several people work on in turn. Sales places an Order and submits it. An Order over 1,000 goes to the **sales managers' queue**: one claims it, then approves or rejects it. If nobody decides within 2 days, a **timer escalates** it to the sales director. Orders ready to ship go to the **warehouse queue**, where one person claims and ships each.

**How it's created:** you paste one file into your AI assistant: `samples/requirements/basic_demo_process/create_script.txt`. It starts from the basic demo database, adds SQL security, and builds the requirements, tests, a walkthrough and the Requirements Traceability Report. The process part of the requirements is seven short lines; the AI supplies the task pattern (queue, claim, deadline, escalation) from its training.

**What to learn from it** - a light workflow, with no process engine:

- **[Process (Tasks)](https://apilogicserver.github.io/Docs/Logic-Type-Process):** two team queues, `sys_task_order_approval` and `sys_task_order_fulfillment`. Rules create the tasks when an Order reaches a state.
- **[Transitions (States)](https://apilogicserver.github.io/Docs/Logic-Type-State):** the Order's status, and each task's status (claim, release, approve, reject, ship, escalate).
- **[Timers](https://apilogicserver.github.io/Docs/Logic-Type-Timer):** a `DeadlineTimer` requests `escalate` when Respond By passes; the rules decide what that means.
- **[Form Validation](https://apilogicserver.github.io/Docs/Logic-Type-Required):** Reject requires a reason.


</blockquote>

&nbsp;

## The requirements

`samples/requirements/basic_demo_process/docs/requirements/basic_demo_process/requirements.md`, less the usual Check Credit rules:

```text
Order Approval
1. When an Order over 1,000 is submitted, it goes to the sales managers for approval,
   to respond within 2 days.
2. Approve lets it ship. Reject requires a reason, and cancels the Order.
3. If it is not decided in time, it is escalated to the sales director, with 2 more days.

Order Fulfillment
1. A new Order is Started. Submit sends it on; it must have at least one Item.
2. An Order ready to ship (submitted, and approved if it needed approval)
   goes to the warehouse team.
3. Ship sets date_shipped.
4. An Order not yet shipped can be cancelled.
```

**The rest is the AI's,** and it lists its choices in `docs/requirements/ad-libs.md` for review. For example: a team member claims a task before acting on it, only the holder can act, and cancelling an Order withdraws its open tasks.

**Two processes on one Order.** Approval and fulfillment each have their own queue and their own task states. They coordinate through the Order: the warehouse gets an Order only once it is ready to ship.

&nbsp;

## The users

Passwords are all `p`. Security is SQL (users are rows in the authentication database).

| User | Role | What they do |
|---|---|---|
| sam | sales | Place and submit Orders |
| joe, ann | sales_manager | Claim and decide approval tasks |
| pat | sales_director | Gets the approvals nobody decided in time |
| wes, kim | warehouse | Claim and ship fulfillment tasks |
| admin | | Everything |

&nbsp;

## Try it

The build writes a walkthrough and checks it against the running server: `docs/requirements/order_to_cash/walkthrough.md`. In short:

1. **sam submits a big Order** (10 Gadgets, 1,500). It is Awaiting Approval, and a task appears in the sales managers' queue, Respond By in 2 days.
2. **joe claims a task.** ann can no longer claim it, and wes (warehouse) is told it is for the sales_manager team.
3. **joe approves.** The Order is Ready to Ship, and a task appears in the warehouse queue.
4. **joe rejects another:** first with no reason (refused), then with one. The Order is Cancelled.
5. **pat gets the late one.** A seeded task was past its Respond By; the timer sent it to the sales director with 2 more days.
6. **Nobody decides in time.** Ask the AI to "simulate a missed deadline", or call the timer debug service. It escalates once; a second call is refused.
7. **wes ships.** kim can't ship a task wes holds. The Order is Shipped, and the customer's balance drops.
8. **wes hands one back** (Release), and kim claims and ships it.
9. **sam cancels** a submitted Order: its warehouse task is withdrawn.

&nbsp;

## The rules

**The approval task:** `logic/logic_discovery/order_to_cash/order_approval.py`. An excerpt:

```python
Rule.row_event(on_class=models.Order, calling=_create_approval_task,
               when_condition=lambda row: row.order_status == 'Awaiting Approval', name="to_approval_queue")
Rule.state(column=models.SysTaskOrderApproval.task_status, action="task_action",
           transitions=models.SysOrderApprovalTransition)
Rule.constraint(validate=models.SysTaskOrderApproval,
                when_condition=lambda row: row.task_action in ('approve', 'reject', 'release'),
                as_condition=lambda row, logic_row: logic_row.old_row.claimed_by == Security.current_user_name(),
                error_msg="Task {row.id}: only the person who claimed it can act on it", name="act_by_holder")
Rule.required(on=models.SysTaskOrderApproval, columns=[models.SysTaskOrderApproval.decision_comment],
              when=lambda row: row.task_action == 'reject',
              error_msg="Reject requires a reason: enter the Decision Comment first", name="reject_needs_reason")
```

**The escalation:** `timers/order_to_cash/approval_escalation.py`.

```python
DeadlineTimer(name="approval_escalation", every="1h",
              table=Task, deadline="respond_by",
              condition=lambda q: q.filter(Task.task_status.in_(['Queued', 'Claimed']), Task.escalated_on == None),
              action="escalate", action_attribute="task_action",
              description="Approvals not decided by their Respond By date: escalate to the sales director")
```

**The warehouse task and the Order's states:** `logic/logic_discovery/order_to_cash/order_fulfillment.py`. A decision on a task requests the Order's own action (approve, reject, ship), so **the Order's rules check it on every path**: the Admin App, the API or an agent.

&nbsp;

## What to look at

- **`docs/requirements/ad-libs.md`:** the patterns the AI recognized (Task, Deadline, States), and its 🔴 Review Required list.
- **`logs/timers.log`:** each timer run, in business terms, and what it did. `logs/als.log` shows the logic, with `user=` and the time on each transaction.
- **The tests:** `test/api_logic_server_behave/features/`, including escalation through the timer debug service, and the Requirements Traceability Report in `docs/requirements/`.
