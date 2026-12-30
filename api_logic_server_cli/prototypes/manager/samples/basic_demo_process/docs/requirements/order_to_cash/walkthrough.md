# Try the Order to Cash process

Several people act in turn: sales places Orders, sales managers approve the big ones, the sales director gets the
late ones, and the warehouse ships. Each team works from a queue: one person **claims** a task, then acts on it.

**Run the Live Demo first:** start the server, then click **Run the Live Demo** on the page that opens (http://localhost:5656; in Codespaces: **Ports** tab, port 5656, click the globe). In one window: the live app, the workflow map (with where the Order is now), and a guide. It starts with the prompt, shows the rules it became, and follows one Order until it ships. About 3 minutes; no logging in and out.
This page is the detailed version: all ten steps, with the refusals.

**Who's who.** Passwords are all `p`.

| User | Role | What they do |
|---|---|---|
| sam | sales | Place and submit Orders |
| joe, ann | sales_manager | Claim and decide approval tasks |
| pat | sales_director | Gets the approvals nobody decided in time |
| wes, kim | warehouse | Claim and ship fulfillment tasks |

**Start the server** (F5, or `python api_logic_server_run.py`), open http://localhost:5656, choose **Open the Admin App**, and log in as each person
in turn (to switch: click the user name, upper right, then **Logout**). The queues are the pages **Sys Task Order Approval** (approvals) and
**Sys Task Order Fulfillment** (shipping), in the left menu (long names are cut
short there: "Sys Task Order A…", "Sys Task Order F…"); each task also shows on its Order (tabs at the bottom).
The seed data has Orders waiting in each queue (Orders 6-11).

**The Order and task numbers below assume fresh data.** If you have run the Live Demo, or done these steps before, reset the
data first: see *To start over*, at the end.

(Tasks 1 and 2 have a Respond By in 2036, so that only task 3 is late, whenever you run this.)

**Or let the AI guide you:** in the IDE's AI chat, say "guide me through the walkthrough". It gives you one step at a time, checks that it worked, and waits for your questions.

Steps 1-2 are the pattern. Step 3 links the two processes, and steps 5-6 add the timer; the rest repeat the pattern,
with the refusals. Each step names its box on the diagram. Under a step, *Refused* is what the rules stop: try it, or
come back to it later.

<div style="display: flex; flex-wrap: wrap; gap: 2em; align-items: flex-start;" markdown>

<div style="flex: 3; min-width: 22em;" markdown>

1. **Order: sam submits a big Order.**

    - How: as **sam**, open **Order**, press **Add**. A new row opens at the top of the list: Customer Alice, notes
      "walkthrough", then press **Save and open** at the right end of the row. The new Order (12)
      opens. On its Item tab, press **Add Item**: Product Gadget, Quantity 10, **checkmark**. Then
      press **Submit**.
    - You'll see: Order 12, Awaiting Approval (1,500 is over 1,000), and on its Sys Task Order Approval tab a new task 4:
      Queued, Assigned Role sales_manager, Respond By two days from now.
    - **Submit routes the work.** Two arrows leave the Order box: they are rows of **Sys Order Transition**. The
      rows route the action (over 1,000 goes to approval, else straight to the warehouse), and allow it only from the
      current state (Submit only from Started).

        ```text
        from     action  to                 condition
        Started  submit  Awaiting Approval  needs_approval
        Started  submit  Ready to Ship
        ```
    - **Look inside: put a breakpoint on a rule** (optional, for developers). A rule is Python, so your debugger works on it.
      Before you add the Item, with the server running under the debugger (F5), open
      [check_credit.py](../../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) and click in the margin beside
      the Item amount rule, `row.quantity * row.unit_price`. Add the Item: it stops there, and in the Debug Console `row.quantity`
      is 10 and `row.unit_price` is 150. The console's Logic Phase lines show each rule that ran, in order. Remove the
      breakpoint, and press F5 to continue. (The Hands-on Tutorial, `basic_demo`, has more on debugging.)
    - *Refused:* Submit on an Order with no Items: "Order ... needs at least one Item to be submitted".
    - *Refused:* creating a task directly (Sys Task Order Approval, **Add**, Order 11, **checkmark**): "Approval tasks
      are created by the rules (an Order submitted over the threshold), not directly".

2. **Approval queue: joe claims sam's task.** The queue is shared by all the sales managers; claiming is how one of
   them takes a task to work on. It is his until he decides or releases it.

    - How: log in as **joe**, open **Sys Task Order Approval**, open task 4, press **Claim**.
    - You'll see: Task Status Claimed, Claimed By joe.
    - *Refused:* before joe claims, **wes** tries Claim on task 4: "Task 4 is for the sales_manager team". After,
      **ann** opens task 4: there is no Claim button, since joe holds it. (The API refuses it too: "SysTaskOrderApproval:
      action claim is not allowed in task_status Claimed".)

3. **Approval queue: joe approves.** The decision on the task drives the Order: two processes, linked through one
   Order.

    - How: on task 4, press **Approve**.
    - You'll see, on this page: Task Status Approved, Decided By joe, Decided Amount Total 1,500.
    - Then click the Order link (**12**) on the task. A panel shows the Order is Ready to Ship. Press **Open** in the panel
      for the full Order page: its Sys Task Order Fulfillment tab has a new warehouse task 3, Queued.
    - **What stops sam from raising it now?** joe approved 1,500. As **sam**, open that Order and change its Item from 10 to 15.
      *Refused:* "Order 12 is Ready to Ship: what was submitted (customer, items, total) cannot change" (your Order's number).
      Adding an Item, or moving the Order to Bob, is refused too: two rules, one for the Order and one for its Items (`order_fulfillment.py`).
    - *Refused:* approving an Order without its task. The Order has no Approve button, but the API takes the action:
      as joe, `curl -X PATCH "http://localhost:5656/api/Order/7/" -H "Authorization: Bearer <token>"
      -H "Content-Type: application/vnd.api+json" -d '{"data": {"type": "Order", "id": "7", "attributes": {"order_action": "approve"}}}'`:
      "Order 7: approve is done on its task, not on the Order".

4. **Approval queue: joe rejects one.** Task 2 (Order 7, Bob, 1,200) is already his in the seed.

    - How: press **Reject** (refused, below); edit the task, enter a Decision Comment ("Bob asked for a discount;
      requote"), **Save** (the task is still Claimed: saving the comment does not reject it). Then press **Reject** again.
    - You'll see, on this page: Task Status Rejected, Decided By joe.
    - Then click the Order link (**7**): the panel shows the Order is Cancelled. The balance is on the Customer, not
      the Order: click **Bob** (in the panel, or on the Order page) to see it is 0 (a cancelled Order does not count).
    - *Refused:* Reject with no reason: "Reject requires a reason (decision_comment)".

5. **Director: the timer.** Nobody pressed a button here: the system did.

    - How it works: a timer (`timers/order_to_cash/approval_escalation.py`) reads the approval tasks every hour for
      ones past their Respond By and still undecided. For each, it requests the task's **escalate** action, as a
      person pressing a button would. The rules do the rest: the task goes to the sales director, with 2 more days.
    - See it: task 3 (Order 8, Alice, 1,080) was past its Respond By in the seed, so about a minute after the server
      started, the timer escalated it (`logs/timers.log` shows the run). Log in as **pat**, open
      **Sys Task Order Approval**, open task 3: Queued, Assigned Role sales_director, Escalated On set, a new Respond By.
      Press **Claim**, then **Approve**. Click the Order link (**8**): the panel shows it is Ready to Ship.

6. **Director: see it again, without waiting 2 days.** Task 1 (Order 6) is still in the queue; nobody claimed it.

    - How: in the IDE's AI chat, ask "simulate a missed deadline" and pick task 1. Or, logged in (any user),
      `curl -X POST "http://localhost:5656/timers/debug/approval_escalation?key=1"` with your token. It saves the
      database first (database/db_before_timer_debug.sqlite), back-dates task 1's Respond By, and runs the timer.
    - You'll see, as pat: task 1 Queued for sales_director, with a new Respond By.
    - *Refused:* calling it again is refused (409): a task escalates once.

7. **Warehouse queue: wes ships.**

    - How: log in as **wes**, open **Sys Task Order Fulfillment**: Orders 9, 12 and 8 are Queued. Open task 1 (Order 9,
      Charlie, 300), **Claim**, then **Ship**.
    - You'll see, on this page: Task Status Shipped, Decided By wes.
    - Then click the Order link (**9**): the panel shows Shipped, Date Shipped today. Click **Charlie** in the panel: the
      balance dropped from 520 to 220 (a shipped Order does not count).
    - Shipping also told another system: open **Sys Outbox** (left menu). The message is the Order's key, `{"id": 9}`, on
      the topic `order_shipped`. Its status is Not Configured: with no Kafka here, it was logged, not sent. To send new
      ones, set `KAFKA_SERVER` in `config/default.env`. You can customize the message to carry more than the key.
    - *Refused:* before wes ships, **kim** presses Ship on task 1: "Task 1: only the person who claimed it can ship it".

8. **Warehouse queue: wes hands one back.** Task 2 (Order 10) is his in the seed: press **Release** (Queued again,
   Claimed By empty). Log in as **kim**: **Claim**, then **Ship**. Order 10 is Shipped.

9. **Order: sam cancels.** Cancel works any time before Ship: on an Order sam is still entering, one awaiting approval,
   or one in the warehouse queue. Any open task is withdrawn.

    - How: as **sam**, open Order 11 (Diana, Started), press **Submit** (90: no approval; it goes to the warehouse),
      then **Cancel**.
    - You'll see, on this page: Order Status Cancelled; on the Sys Task Order Fulfillment tab, task 5 is Withdrawn. Click
      **Diana**: the balance is 0.
    - *Refused:* a Shipped Order (Order 9) has no Cancel button. (The API refuses it too: "Order: action cancel is not
      allowed in order_status Shipped".)

10. **Try to get around it.** The requirements didn't ask for these controls; they were built in, and listed as
    assumptions in [ad-libs.md](../ad-libs.md).

    - **What was submitted can't change.** As **sam**, open Order 12 and change its Item to 20 Gadgets: "Order 12 is Ready
      to Ship: ... cannot change". Swapping it for other goods at the same total is refused too.
    - **You can't approve your own request.** As **joe**, add an Order for Bob with 7 Gadgets, and **Submit** it. Then open
      its approval task and press **Claim**: "you cannot approve your own request". **ann** can claim it.
    - **The record is kept.** As anyone, change Decided By on task 4: "the decision (who, when, what) is set only by Approve
      or Reject".
    - **Only an admin changes the controls.** As **sam**, change the Approval Threshold in **Sys Config**: "Only an admin
      changes the process controls". As **admin**, it is allowed.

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

**What did this show?** The process is built from two primitives: **actions** (transition rows route each one and allow
it only from the right state) and a **timer** (it requests an action when a deadline passes). The tasks were created
by rules when an Order reached a state, not by the screens. A decision on a task requested the Order's action, and the
Order's own rules checked it, so the same policy holds from the Admin App, the API or an agent.

*To start over:* stop the server and copy `database/db_seeded.sqlite` over `database/db.sqlite`.
