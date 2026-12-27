# Test plan: basic_demo_process (Order to Cash)

One row per rule (testing.md, COVERAGE MATRIX). Features are named by the requirement headings: **Check Credit**,
**Order Approval**, **Order Fulfillment**, **App Integration** (requirements.md has no `Feature:` lines). Every scenario creates its own
Customer and Order (repeatable). Users log in as themselves (password p). Timers: the escalation is run with the timer
debug service (`POST /timers/debug/approval_escalation?key=<task>`), never by waiting.

Products (checked in the database): Gadget 150, Widget 90, Doodad 110, Egyptian Cotton Sheets 200.

## Check Credit (`order_to_cash/place_order/check_credit.py`)

| Rule | Scenarios planned | Scenario written |
|---|---|---|
| `Customer.credit_limit_check` (constraint, `<=`) | accepted; accepted at the boundary (balance = limit); rejected on create; rejected on a change | Order within the credit limit is accepted; Order exactly at the credit limit is accepted; Order over the credit limit is rejected; Raising a quantity over the credit limit is rejected |
| `Customer.balance` (sum, where unshipped and not Cancelled) | create a child; change its value; delete it; move it to another Customer; leaves the where (shipped; cancelled) | Order within the credit limit is accepted; Changing a quantity adjusts the balance; Deleting an Item reduces the balance; Moving an Order to another Customer adjusts both balances; Order Fulfillment: Warehouse ships an Order; Order Fulfillment: Cancelling a Started Order |
| `Order.amount_total` (sum) | create; change; delete; move an Item to another Order | Order within the credit limit is accepted; Changing a quantity adjusts the balance; Deleting an Item reduces the balance; Moving an Item to another Order adjusts both Orders |
| `Item.amount` (formula: quantity * unit_price) | change quantity; change unit_price (through the product) | Changing a quantity adjusts the balance; Changing the Product re-copies the price |
| `Item.unit_price` (copy from Product) | create (copied); change the Product (re-copied) | Order within the credit limit is accepted; Changing the Product re-copies the price |

## Order Approval (`order_to_cash/order_approval.py`, `timers/order_to_cash/approval_escalation.py`)

| Rule | Scenarios planned | Scenario written |
|---|---|---|
| `Order.to_approval_queue` (event: inserts the approval task) | fires over the threshold; does not fire at the threshold | Submitting an Order over 1,000 sends it for approval; Submitting an Order of exactly 1,000 needs no approval |
| `needs_approval` (routing condition of the Order's Rule.state) | over 1,000 routed to Awaiting Approval; 1,000 routed to Ready to Ship | Submitting an Order over 1,000 sends it for approval; Submitting an Order of exactly 1,000 needs no approval |
| `SysTaskOrderApproval.task_status` (Rule.state) | claim from Queued; second claim rejected; release; approve; reject; escalate; withdraw | Sales manager claims, and a second claim is rejected; Holder releases the task; Sales manager approves; Sales manager rejects with a reason; Approval not decided in time is escalated; Order Fulfillment: Cancelling an Order awaiting approval |
| `assigned_role` (formula on insert or escalate) | sales_manager on insert; sales_director on escalate | Submitting an Order over 1,000 sends it for approval; Approval not decided in time is escalated |
| `respond_by` (formula on insert or escalate) | 2 days on insert; 2 more days on escalate | Submitting an Order over 1,000 sends it for approval; Approval not decided in time is escalated |
| `escalated_on` (formula on escalate) | set by the timer | Approval not decided in time is escalated |
| `created_by`, `created_on` (formulas on insert) | sam, now | Submitting an Order over 1,000 sends it for approval |
| `created_amount_total` (copy from Order) | the amount when created | Submitting an Order over 1,000 sends it for approval |
| `claimed_by`, `claimed_on` (formulas on claim / release / escalate) | set on claim; cleared on release; cleared on escalate | Sales manager claims, and a second claim is rejected; Holder releases the task; Approval not decided in time is escalated |
| `decided_by`, `decided_on`, `decided_amount_total` (formulas on approve / reject) | recorded on approve | Sales manager approves |
| `reject_needs_reason` (Rule.required) | rejected without a comment; accepted with one | Reject without a reason is refused; Sales manager rejects with a reason |
| `created_by_rule` (constraint) | a task POSTed directly is rejected | An approval task cannot be created directly |
| `claim_by_team` (constraint) | another team's claim rejected; director's claim after escalation accepted, manager's rejected | Warehouse cannot claim an approval; Approval not decided in time is escalated |
| `act_by_holder` (constraint) | another manager's approve rejected | Only the holder can approve |
| `escalate_by_timer` (constraint) | a user's escalate rejected | A user cannot escalate |
| `withdraw_on_cancel` (constraint) | a user's withdraw rejected | A user cannot withdraw an approval task |
| `holder_by_action` (constraint) | PATCH of claimed_by rejected | Claimed By cannot be set by hand |
| `SysTaskOrderApproval.decide_order` (event: requests approve / reject) | approve: Order Ready to Ship; reject: Order Cancelled | Sales manager approves; Sales manager rejects with a reason |
| `Order.decided_on_task` (constraint) | approve on the Order itself rejected | An Order cannot be approved directly |
| DeadlineTimer `approval_escalation` | escalates once; second run refused (409) | Approval not decided in time is escalated |

## Order Fulfillment (`order_to_cash/order_fulfillment.py`)

| Rule | Scenarios planned | Scenario written |
|---|---|---|
| `Order.order_status` (Rule.state) | new Order Started; submit; cancel from Started, Awaiting Approval, Ready to Ship; cancel a Shipped Order rejected; setting the state directly rejected | A new Order is Started; Submitting an Order of exactly 1,000 needs no approval; Cancelling a Started Order; Cancelling an Order awaiting approval; Cancelling an Order ready to ship; A Shipped Order cannot be cancelled; The status cannot be set directly |
| `Order.item_count` (count) | create; delete; move an Item to another Order | Order within the credit limit is accepted; Submit without an Item is rejected; Moving an Item to another Order adjusts both Orders |
| `Order.submit_needs_items` (constraint on submit) | rejected with no Item; accepted with one | Submit without an Item is rejected; Submitting an Order of exactly 1,000 needs no approval |
| `Order.to_warehouse_queue` (event: inserts the fulfillment task) | fires on Ready to Ship (direct, and after approval) | Submitting an Order of exactly 1,000 needs no approval; Sales manager approves |
| `Order.date_shipped` (formula on Shipped) | set to today on ship | Warehouse ships an Order |
| `Order.ship_on_task` (constraint) | ship on the Order itself rejected | An Order cannot be shipped directly |
| `Order.date_shipped_by_ship` (constraint) | PATCH of date_shipped rejected | date_shipped cannot be set by hand |
| `Order.withdraw_open_tasks` (event) | cancel withdraws the open approval task; the open fulfillment task | Cancelling an Order awaiting approval; Cancelling an Order ready to ship |
| `SysTaskOrderFulfillment.task_status` (Rule.state) | claim; ship; release | Warehouse ships an Order; Warehouse releases a claimed task |
| `assigned_role`, `created_by`, `created_on` (formulas on insert) | warehouse | Submitting an Order of exactly 1,000 needs no approval |
| `claimed_by`, `claimed_on` (formulas on claim / release) | set; cleared | Warehouse ships an Order; Warehouse releases a claimed task |
| `decided_by`, `decided_on` (formulas on ship) | recorded | Warehouse ships an Order |
| `created_by_rule`, `withdraw_on_cancel`, `holder_by_action` (constraints) | same shapes as the approval task's, which are tested there | NOT covered here: the same one-line constraints are tested on the approval task |
| `claim_by_team` (constraint) | sales cannot claim a fulfillment task | Sales cannot claim a warehouse task |
| `act_by_holder` (constraint) | another warehouse user cannot ship a claimed task | Only the holder can ship |
| `SysTaskOrderFulfillment.ship_order` (event: requests the Order's ship) | task Shipped: Order Shipped | Warehouse ships an Order |

## App Integration (`order_to_cash/app_integration.py`)

| Rule | Scenarios planned | Scenario written |
|---|---|---|
| `Order.send_order_shipped` (event, after flush: Kafka topic `order_shipped`) | fires once on Shipped; does not fire before that, or on Cancel; does not fire again while Shipped | Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; Changing a Shipped Order sends no second message |

These check the logic log: the message and how often it is sent, with or without a broker. They do not check delivery.

## Users (`security/declare_security.py`, `database/authentication_db.sqlite`)

| Rule | Scenarios planned | Scenario written |
|---|---|---|
| The six people log in (password p) | one per user | Each person in the process logs in |
| Their roles | covered where a role matters: the wrong team cannot claim, only the holder acts | Sales cannot claim a warehouse task; Only the holder can ship (and the approval task's) |

## Close-out

NOT covered: the fulfillment task's `created_by_rule`, `withdraw_on_cancel` and `holder_by_action` (same constraints as
the approval task's, which are covered). Every other rule has at least one scenario.
