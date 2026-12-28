---
title: Sample_Basic_Process
do_process_code_block_titles: True
version: 1.01 (12/23/2026) - Try it first: the walkthrough diagram beside the steps, who's who, each step's how, the timer explained
         1.00 (12/23/2026) - first version, from the build of samples/requirements/basic_demo_process/create_script.txt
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

**How it's created:** you paste one file into your AI assistant: `samples/requirements/basic_demo_process/create_script.md`. It starts from the basic demo database, adds SQL security, and builds the requirements, tests, a walkthrough and the Requirements Traceability Report. The process part of the requirements is seven short lines; the AI supplies the task pattern (queue, claim, deadline, escalation) from its training.

**What to learn from it** - these rules are enough to automate simple processes, with no process engine:

- **[Process (Tasks)](https://apilogicserver.github.io/Docs/Logic-Type-Process):** two team queues, `sys_task_order_approval` and `sys_task_order_fulfillment`. Rules create the tasks when an Order reaches a state.
- **[Transitions (States)](https://apilogicserver.github.io/Docs/Logic-Type-State):** the Order's status and each task's, changed by actions (submit, claim, release, approve, reject, ship, escalate).
- **[Timers](https://apilogicserver.github.io/Docs/Logic-Type-Timer):** a `DeadlineTimer` requests `escalate` when Respond By passes; the rules decide what that means.
- **[Form Validation](https://apilogicserver.github.io/Docs/Logic-Type-Required):** Reject requires a reason.


</blockquote>

&nbsp;

## Try it

**Run the Live Demo first:** start the server on our sample, `samples/basic_demo_process`, then click **Run the Live Demo** on the page that opens (http://localhost:5656; in Codespaces: **Ports** tab, port 5656, click the globe). A project you build yourself does not have it. In one window: the live app, the workflow map (with where the Order is now), and a guide. It starts with the prompt, shows the rules it became, and follows one Order until it ships. About 3 minutes; no logging in and out.

**Can't run it yet?** See the [tour in pictures](https://apilogicserver.github.io/Docs/Sample-Basic-Process-Tour).

**Who's who.** Passwords are all `p`. Security is SQL (users are rows in the authentication database).

| User | Role | What they do |
|---|---|---|
| sam | sales | Place and submit Orders |
| joe, ann | sales_manager | Claim and decide approval tasks |
| pat | sales_director | Gets the approvals nobody decided in time |
| wes, kim | warehouse | Claim and ship fulfillment tasks |
| admin | | Everything |

**Or walk through it yourself.** Start the server (F5, or `python api_logic_server_run.py`), open http://localhost:5656 (in our sample, choose **Open the Admin App**), and log in as each person in turn (log out to switch). The two queues are the **Sys Task Order Approval** and **Sys Task Order Fulfillment** pages; each task also shows on its Order.

**Or let the AI guide you:** in the IDE's AI chat, say "guide me through the walkthrough". It gives you one step at a time, checks that it worked, and waits for your questions.

Steps 1-2 are the pattern. Step 3 links the two processes, and steps 5-6 add the timer; the rest repeat the pattern, with the refusals. Each step names its box on the diagram. Under a step, *Refused* is what the rules stop: try it, or come back to it later.

<div style="display: flex; flex-wrap: wrap; gap: 2em; align-items: flex-start;" markdown>

<div style="flex: 3; min-width: 22em;" markdown>

1. **Order:** sam submits a big Order (10 Gadgets, 1,500).

    - How: open **Order**, press **Add**. In the new row at the top of the list, pick Customer Alice, and click the **checkmark** at the right end of the row (scroll right if you don't see it). Click the new Order to open it. On its Item tab, press **Add Item**: Gadget, 10, **checkmark**. Then press **Submit**. The new task shows on the Order's Sys Task Order Approval tab.
    - **Submit is the key: two arrows leave the Order box.** The arrows are rows of **Sys Order Status Transition**, and they do two jobs:
        - **Route the work.** The two Submit rows differ by a condition, `needs_approval` (over 1,000). sam's 1,500 takes the first, to the Approval queue; 1,000 or less takes the second, straight to the warehouse.
        - **Check the action.** An action is allowed only if a row starts from the Order's current state. Submit starts only from Started, so an Order can't be submitted twice. Cancel (the Order's other button) starts from three states, but not from Shipped: step 9's refusal.

        ```text
        from     action  to                 condition
        Started  submit  Awaiting Approval  needs_approval
        Started  submit  Ready to Ship
        ```
    - *Refused:* creating a task directly. Tasks come only from the process.

2. **Approval queue:** sam's Order arrives as a task in **Sys Task Order Approval**, the queue all the sales managers (joe, ann) see. Respond By is in 2 days.

    - How: log out, log in as **joe**, open **Sys Task Order Approval** (left menu), open sam's task, and press **Claim**. That's how one person takes a task to work on: it's his until he decides or releases it.
    - *Refused:* wes claiming it before joe does (it is for the sales managers), and ann claiming it after (joe holds it).

3. **Approval queue:** joe presses **Approve** on sam's task. The task's decision drives the Order: it is Ready to Ship, and a new task appears in **Sys Task Order Fulfillment** for the warehouse. Two processes, linked through one Order.

    - *Refused:* approving the Order directly, through the API. Decisions are made on the task.

4. **Approval queue:** joe rejects task 2 (Order 7, already his in the seed): enter a Decision Comment, then **Reject**. The Order is Cancelled.

    - *Refused:* Reject with no reason.

5. **Director:** the timer. Nobody pressed a button here: the system did.

    - **How it works:** a timer (`timers/order_to_cash/approval_escalation.py`) reads the approval tasks every hour, looking for ones past their Respond By and still undecided. For each, it requests the task's **escalate** action, as a person pressing a button would. The rules do the rest: the task goes to the sales director, pat, with 2 more days.
    - **See it:** the seed has an approval already past its Respond By, so a minute after the server started, the timer escalated it. Log in as **pat**, open **Sys Task Order Approval**: task 3 is for the sales director, with Escalated On set. **Claim**, then **Approve**.

6. **Director:** see it again, without waiting 2 days. In the IDE's AI chat, ask "simulate a missed deadline" and pick task 1 (nobody claimed it). It back-dates that task's Respond By and runs the timer: pat now has task 1.

    - *Refused:* a second escalation of the same task. It escalates once.

7. **Warehouse queue:** log in as **wes**, open **Sys Task Order Fulfillment**, **Claim** a task, **Ship**. The Order is Shipped, and the customer's balance drops.

    - *Refused:* kim shipping a task wes holds.

8. **Warehouse queue:** wes **Release**s his other task (the seed gave him one); **kim** claims and ships it.
9. **Order:** log in as **sam**, open Order 11, press **Submit** (90: straight to the warehouse), then **Cancel**. It is Cancelled, and its warehouse task is withdrawn.

    - Cancel works any time before Ship: on an Order sam is still entering, one awaiting approval, or one in the warehouse queue. Any open task is withdrawn.
    - *Refused:* cancelling an Order that has shipped.

</div>

<div style="flex: 2; min-width: 18em; position: sticky; top: 4em;" markdown>

```mermaid
flowchart TD
    O["Order<br>sam<br>1 · 9"]
    A["Approval queue<br>joe, ann<br>2 · 3 · 4"]
    D["Director<br>pat<br>5 · 6"]
    W["Warehouse queue<br>wes, kim<br>7 · 8"]
    S([Shipped])
    C([Cancelled])
    O -->|Submit, over 1,000| A
    O -->|Submit, 1,000 or less| W
    A -->|Escalate: timer, 2 days| D
    A -->|Approve| W
    D -->|Approve| W
    A -->|Reject| C
    O -->|Cancel| C
    W -->|Ship| S
```

</div>

</div>

Each step, with the ids and the exact messages: `docs/requirements/order_to_cash/walkthrough.md`. The build wrote it, and checked it against the running server.

&nbsp;

## The requirements

`samples/requirements/basic_demo_process/create_script.md`, less the usual Check Credit rules. What you just did came from these lines:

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

## The rules

**The process is built from two primitives, actions and a timer, plus the usual rules.** Actions are Rule.state: transition rows route each action and allow it only from the right state. The timer requests an action when a deadline passes. A task is a table with its own state and actions.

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
Task = models.SysTaskOrderApproval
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
