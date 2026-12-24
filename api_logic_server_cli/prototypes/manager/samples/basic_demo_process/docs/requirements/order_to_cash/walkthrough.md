# Try the Order to Cash process

Several people act in turn: sales places Orders, sales managers approve the big ones, the sales director gets the
late ones, and the warehouse ships. Each team works from a queue: **claim** a task, then act on it.

Passwords are all `p`. Start the server first (F5, or `python api_logic_server_run.py`), open http://localhost:5656,
and log out / log in to switch people. The queues are the pages **SysTaskOrderApproval** (approvals) and
**SysTaskOrderFulfillment** (shipping), in the left menu; filter Task Status = Queued for the team's queue, or
Claimed By = you for your own work. Each task also shows on its Order (tabs at the bottom).

The seed data has Orders waiting in each queue (Orders 6-11). Ids below are those of a freshly seeded database.

1. **sam (sales): place a big Order.** Open Order, press Create: Customer Alice, notes "walkthrough", Save. Under
   Items add 10 Gadget. Press **Submit**.
   You'll see: Order Status Awaiting Approval (1,500 is over 1,000), and on the SysTaskOrderApproval tab a new task
   (id 4): Queued, Assigned Role sales_manager, Respond By two days from now, Created By sam. Alice's balance is now
   4,170 (her unshipped Orders).
   (Try Submit on an Order with no Items: "Order ... has no Items: add one before Submit".)

2. **joe (sales manager): take one from the queue.** Open SysTaskOrderApproval, filter Task Status = Queued. Open
   task 1 (Order 6, Alice, 1,500), press **Claim**.
   You'll see: Task Status Claimed, Claimed By joe.
   Log in as **ann** and press Claim on task 1: "SysTaskOrderApproval: action claim is not allowed in task_status
   Claimed". Log in as **wes** and try: "Task 1 is for the sales_manager team".

3. **joe: approve it.** As joe, on task 1 press **Approve**.
   You'll see: task Approved, Decided By joe, Decided Amount Total 1,500; Order 6 is Ready to Ship, and a new
   fulfillment task (id 3) is Queued for the warehouse.

4. **joe: reject one.** Task 2 (Order 7, Bob, 1,200) is already claimed by joe. Press **Reject**.
   You'll see: "Reject requires a reason: enter the Decision Comment first". Edit the task, enter a Decision Comment
   ("Bob asked for a discount; requote"), Save, then press **Reject**.
   You'll see: task Rejected; Order 7 Cancelled; Bob's balance 0 (a cancelled Order does not count).

5. **pat (sales director): the late one.** Task 3 (Order 8, Alice, 1,080) was past its Respond By in the seed. A minute
   or so after the server started, the escalation timer sent it on: log in as pat and open it.
   You'll see: Queued, Assigned Role sales_director, Escalated On set, a new Respond By two days later, Claimed By
   empty. As joe, Claim now says "Task 3 is for the sales_director team". As pat, press **Claim**, then **Approve**:
   Order 8 is Ready to Ship.

6. **Nobody decides in time.** Nobody waits two days: ask the AI "simulate a missed deadline" and pick task 4 (step 1).
   Or, logged in (any user), `curl -X POST "http://localhost:5656/timers/debug/approval_escalation?key=4"` with your
   token. It saves the database first (database/db_before_timer_debug.sqlite).
   You'll see, as pat: task 4 Queued for sales_director, with a new Respond By. Calling it again is refused (409): it
   escalates once.

7. **wes (warehouse): ship.** Log in as wes. Open SysTaskOrderFulfillment, filter Task Status = Queued: Orders 9, 6
   and 8 are waiting. Open task 1 (Order 9, Charlie, 300), press **Claim**.
   Log in as **kim** and press Ship on task 1: "Task 1: only the person who claimed it can act on it".
   As wes, press **Ship**.
   You'll see: task Shipped, Decided By wes; Order 9 Shipped, Date Shipped today; Charlie's balance drops from 520 to
   220 (a shipped Order does not count).

8. **wes hands one back.** Task 2 (Order 10, Silent) is claimed by wes. Press **Release**: it is Queued again, Claimed By
   empty. Log in as **kim**: **Claim**, then **Ship**. Order 10 is Shipped; Silent's balance is 220.

9. **sam: cancel.** As sam, open Order 11 (Diana, Started), press **Submit** (90: no approval; it goes to the
   warehouse), then **Cancel**.
   You'll see: Order Cancelled, its fulfillment task Withdrawn (it leaves the warehouse queue), Diana's balance 0.
   Cancel on a Shipped Order (Order 9) is refused: "Order: action cancel is not allowed in order_status Shipped".

**What did this show?** The tasks were created by rules when an Order reached a state, not by the screens. A decision on
a task requested the Order's action (approve, reject, ship), and the Order's own rules checked it, so the same policy
holds from the Admin App, the API or an agent. The timer only requested "escalate": the rules decided what that means
(the director's queue, two more days).

*To start over:* stop the server and copy `database/db_seeded.sqlite` over `database/db.sqlite`.
