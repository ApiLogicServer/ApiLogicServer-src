# Requirements Traceability Report (RTR)

*Unlike most requirements documents, this one is derived from the running system, so it cannot drift from what the system does. That is possible because the logic is rules, not code: declarations you can read, enforced on every update. Each requirement is shown with the rules that implement it and the tests that prove it.*

<blockquote>

**About this system** _(from [readme_standard.md](../../readme_standard.md))_

<div style="float: right; width: 400px; margin: 0 0 0.5em 1.5em;" markdown>

```mermaid
flowchart LR
    Customer -->|balance = sum, within credit limit| Order
    Order -->|amount_total = sum| Item
    Order -->|over 1,000: Submit| A[Approval task<br>sales managers]
    A -->|Approve| W[Fulfillment task<br>warehouse]
    A -->|Reject: Cancelled| Order
    Order -->|1,000 or less: Submit| W
    W -->|Ship: date_shipped| Order
    T((timer)) -->|Respond By passed:<br>to the sales director| A
```

</div>

**What it is:** Orders that several people work on in turn. Sales (sam) places an Order and submits it; the Customer's balance (unshipped, not cancelled Orders) must stay within the credit limit, and an Order must have an Item. An Order over 1,000 goes to the sales managers' queue: one claims it, then approves it (on to the warehouse) or rejects it with a reason (the Order is cancelled). If it is not decided within 2 days, a timer escalates it to the sales director. Orders ready to ship go to the warehouse queue, where one person claims and ships them (date_shipped is set). Try it: [docs/requirements/order_to_cash/walkthrough.md](../../docs/requirements/order_to_cash/walkthrough.md).

**How it's created:** created by `genai-logic create` from the database; see [project_creation_report.md](../../docs/requirements/project_creation_report.md).

<div style="clear: both;"></div>

</blockquote>

&nbsp;


**Project:** basic_demo_process &nbsp;|&nbsp; **Generated:** December 23, 2026 15:09 &nbsp;|&nbsp; **Rules:** 50 &nbsp;|&nbsp; **Test scenarios:** 37 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.44

**Last test run:** December 23, 2026 15:08, took 1.4 s (0m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 3 requirements implemented; all tested; all 37 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 37 passed, 0 failed (December 23, 2026 15:08, 0m ago); took 1.4 s |
| Rules | 50 (44 declarative, 6 Python events) |
| Rule coverage | 49 of 50 rules ran in tests; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **9 to review** 🔴, 21 FYI 🟡: the assumptions the AI made beyond the requirements ([ad-libs.md](ad-libs.md)) |
| Security | enabled (SQL provider); 11 roles, 1 row-level grant |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._

<details markdown>
<summary>Background: what this report is, and how to read it</summary>

This project began as natural-language requirements, fleshed out by AI into a running system of business rules that are *executable documentation*. This report is how you govern the result.

A governable system is one you can **read**, **trust**, and **maintain**: each requirement is listed beside the rules that implement it (*read*); the tests and logic logs show those rules running (*trust*); re-run it after any change and it flags the gaps — an untested requirement, an untraced rule, a channel no test checks (*maintain*).

It is generated from the project's own files, nothing written by hand, so it is as current as the last run and covers the whole project, not a sample.


&nbsp;

<details markdown>
<summary>Requirements are business policies, expressed in natural language</summary>

<br>

A **requirement** is a statement of business behavior - how data is computed, validated, and transmitted - written in plain language. It lives in the project at `docs/requirements/<name>/requirements.md`.  For example:

&nbsp;

```
On Placing Orders, Check Credit
    1. The Customer's balance does not exceed the credit limit
    2. The Customer's balance is the sum of the unshipped Order amount_total
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price
    5. The Item unit_price is copied from the Product unit_price
```

</details>

&nbsp;

<details markdown>
<summary>Rules implement requirements</summary>

<br>

A requirement is written at a high level, and AI fills in details as it builds — as it should — so the requirement no longer says exactly what the system does. The rules do. That's a Goldilocks answer to the question of what you review:

* **Requirements say too little** — incomplete by design; AI fills in the details.
* **Code says too much** — business language in, hundreds of lines of procedural code out. The work moves from writing to reading, and if you can't read it, you can't govern it.
* **Rules are just right** — close to the requirement's own level, but complete and deterministic.

Code could be treated like machine language — never read, only trusted — if it were produced deterministically. Generation from natural language isn't. Rules restore that contract: a readable source, deterministically executed.

The requirements above become rules like this:

```
Rule.copy(derive=models.Item.unit_price, from_parent=models.Product.unit_price)
Rule.formula(derive=models.Item.amount,
             as_expression=lambda row: row.quantity * row.unit_price)
Rule.sum(derive=models.Order.amount_total, as_sum_of=models.Item.amount)
Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total,
         where=lambda row: row.date_shipped is None)
Rule.constraint(
    validate=models.Customer,
    as_condition=lambda row: row.balance <= row.credit_limit,
    error_msg="balance ({row.balance}) exceeds credit limit ({row.credit_limit})")
```

Rules are ***executable documentation*** that you can read and trust:

* **Read:** rules stay near the requirement's level, so this report can list them side by side and you can check one against the other. 5 rules vs. ~200 lines in our [A/B test](https://github.com/ApiLogicServer/ApiLogicServer-src/blob/main/api_logic_server_cli/prototypes/manager/samples/basic_demo_logic_gov/logic/procedural/declarative-vs-procedural-comparison.md) — **~40x less to review**, whether generated or hand-coded.
* **Trust:** the document is enforced, not just descriptive.
    * **What you read is what runs** — no drift between description and behavior.
    * **Dependencies:** with code, you analyze every execution path to know it runs at the right times. With rules: if the rule is there, it runs, in the right order.
    * **All sources and paths:** the engine hooks into every commit — API, UI or agent — insert, update and delete, including related rows. No bypass.
    * **Seeing is believing:** each scenario in *Tests and Results* below embeds its logic log — every rule that ran, in order, with old and new values.

Better AI makes generating code easier. It doesn't change what you have to read. The problem is the representation, not the capability. And governance is active, not just process: the engine enforces the rules on every transaction, and this report — regenerated from the project itself — shows it happening.

&nbsp;

</details>

&nbsp;

<details markdown>
<summary>Process overview: creation and iteration</summary>

<br>

![governance loop](https://apilogicserver.github.io/Docs/images/agile/governance_loop.svg)

In two phases. First, `genai-logic create` builds a working system from the database: API, Admin App, data model. Then behavior is added from requirements — the typical sequence, each step a request to an AI assistant:

1. Write each requirement in natural language, in `docs/requirements/<name>/requirements.md`.
2. `implement reqs <name>` — creates the rules, API endpoints and Kafka integrations.
3. `create tests from rules` — writes the test scenarios and steps.
4. `run the tests` — starts the server if needed, runs the suite, reports pass/fail.
5. `run the requirements traceability report` — regenerates this report.

Optional: `create logic diagram for each requirement` (needs Graphviz).

What makes steps 3–5 possible: rules are high-level enough that AI can read them too. The tests, the logic diagrams and this report are all generated by reading the same rules you review — where logic is Python code, the report can only quote its docstring.

The report connects the chain: requirement → rules and handlers → tests → logic log. How *this* project was actually built is recorded under Provenance.

</details>

&nbsp;

<details markdown>
<summary>How to read this report</summary>

<br>

| If you are...  | Start with                                                        | Look for                                                                                     |
| -------------- | ----------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| Business owner | *Requirements in detail*                                          | The requirement text, then the **Tests** line under it: does a test exist, and did it pass?  |
| Auditor        | *Coverage summary*, *Rule coverage by tests*, *Messages and APIs* | Gaps (untested, untraced), the date of the last test run, and how each rule was shown to run |
| Developer      | *Tests and Results*                                               | Each scenario's logic log: every rule that ran, in order, with old and new values            |

</details>

&nbsp;

<details markdown>
<summary>What this report can and can't tell you</summary>

<br>

**It shows**

- Which files and rules implement each requirement, read from the project's source.
- Which scenarios ran in the last test run, and whether each passed.
- Which rules the engine logged as running in each scenario.

**It doesn't show**

- Whether the requirements are right or complete. It traces what was written down.
- Whether an event did anything. Events run on every commit of their class and decide for themselves whether to act, so appearing in the log doesn't mean the event had an effect.
- Whether a constraint works. A constraint appears in the log only when it rejects a transaction, so look for a scenario that makes it reject.
- Whether a message arrived. Unless a test step looks for it on the broker or endpoint, a passing scenario doesn't prove delivery. The *Messages and APIs* table flags channels no test mentions.
- Whether the results are current. They are as old as the last test run, shown in the header, which also warns if files changed since.
- Which version of a requirement the code was built from, or which clause of a requirement a given rule serves.

</details>

&nbsp;

<details markdown>
<summary>Terms</summary>

<br>

| Term        | Meaning                                                                                              |
| ----------- | ---------------------------------------------------------------------------------------------------- |
| Requirement | A statement of business behavior, in plain language; the unit this report traces.                    |
| Rule        | A declaration about data (sum, count, formula, copy, constraint) that the engine enforces at every commit. |
| Event       | Python code the engine calls when a row of a given class changes (for example, to publish a message). |
| Handler     | Code that serves an API endpoint or consumes a Kafka topic.                                          |
| Scenario    | One Behave test: a short Given / When / Then script run against the live API.                        |
| Logic log   | The engine's record of every rule it ran in a transaction, nested to show cascades (an Item change adjusts its Order, which adjusts its Customer). |
| Phase       | The step of a commit: ROW LOGIC (derivations, constraints), COMMIT LOGIC (checks that need finished totals), AFTER_FLUSH LOGIC (events that need database-assigned keys, such as publishing). |
| Seen        | The engine reported running the rule in that scenario's log.                                         |

</details>

</details>


&nbsp;
&nbsp;

## Contents

- [Requirements Coverage](#requirements-coverage)
- [Data Model](#data-model)
- [Security (RBAC)](#security-rbac)
- [Messages and APIs](#messages-and-apis)
- [Tests and Results](#tests-and-results)
- [Provenance](#provenance)


&nbsp;
&nbsp;

## Requirements Coverage

Every requirement should have rules that implement it, and tests that prove it. This section checks that chain in both directions: a requirement missing rules or tests is a gap, and rules or tests that belong to no requirement are flagged too. The matching uses the requirement names, `Feature:` names and `§N` tags that requirements, code and tests share. Requirements may be grouped into a use case (for example Place Order), read from the logic folder or the prompt; the level is optional.


&nbsp;

### Coverage summary

| Measure | Result |
|---|---|
| Requirements | 3 |
| Implemented (at least one file) | 3 of 3 |
| Tested (at least one scenario) | 3 of 3 |
| Processes | 1: Order To Cash |
| Use cases | 1: Place Order |
| Implementation not traced to a requirement | `security/declare_security.py` |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 37 passed, 0 failed; took 1.4 s |
| Scenarios with a logic log | 36 of 37 |
| Rules seen in at least one scenario's log | 49 of 50 (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

_Test results are as current as the last run (see the header). A gap is any requirement with no implementation or no test._

<details markdown>
<summary>How to read this table</summary>

Test results are read from `logs/behave.log`, so they are only as current as that run. Not recorded here: which version of a requirement the code was built against, and which clause of a requirement a given rule serves.

</details>



&nbsp;

### Traceability matrix

This is the requirements traceability matrix (RTM) that auditors expect: each requirement, what implements it, and the tests that cover it. The sections that follow go further, with the logs that show the rules ran.


<details markdown>
<summary>Show the matrix: 3 requirements, the files that implement them, and their tests</summary>

| Process | Use case | Requirement | Implemented by | Rules | Tests |
|---|---|---|---|---|---|
| Order To Cash | Place Order | Check Credit | [logic/logic_discovery/order_to_cash/place_order/check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) | 5 | ✅ 9 scenarios: 9 passed |
| Order To Cash | - | Order Approval | [logic/logic_discovery/order_to_cash/order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) | 22 | ✅ 14 scenarios: 14 passed |
| Order To Cash | - | Order Fulfillment | [logic/logic_discovery/order_to_cash/order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) | 22 | ✅ 14 scenarios: 14 passed |

</details>



&nbsp;

### Rule coverage by tests

**49 of 50 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `Order.row_event → _create_approval_task() [when order_status == 'Awaiting Approval']` | Order Approval | 13: Submitting an Order over 1,000 sends it for approval; Warehouse cannot claim an approval; Holder releases the task; +10 more |
| `Order: logic_row.nest_level > 0` | Order Approval | 4: An Order cannot be approved directly; Submit without an Item is rejected; An Order cannot be shipped directly; +1 more |
| `SysTaskOrderApproval.row_event → _request_order_decision() [when task_status in ('Approved', 'Rejected')]` | Order Approval | 3: Sales manager approves; Reject without a reason is refused; Sales manager rejects with a reason |
| `Rule.state(column=SysTaskOrderApproval.task_status, action="task_action", transitions=SysOrderApprovalTransition)` | Order Approval | 10: Warehouse cannot claim an approval; Holder releases the task; Only the holder can approve; +7 more |
| `SysTaskOrderApproval.assigned_role = SysConfig.current().escalation_role if task_action == 'escalate' else SysConfig.current().approval_role set on is_inserted() or task_action == 'escalate'` | Order Approval | 14: Submitting an Order over 1,000 sends it for approval; Warehouse cannot claim an approval; Holder releases the task; +11 more |
| `SysTaskOrderApproval.respond_by = now() + datetime.timedelta(days=SysConfig.current().escalation_respond_days if task_action == 'escalate' else SysConfig.current().approval_respond_days) set on is_inserted() or task_action == 'escalate'` | Order Approval | 14: Submitting an Order over 1,000 sends it for approval; Warehouse cannot claim an approval; Holder releases the task; +11 more |
| `SysTaskOrderApproval.escalated_on = now() set on task_action == 'escalate'` | Order Approval | 14: Submitting an Order over 1,000 sends it for approval; Warehouse cannot claim an approval; Holder releases the task; +11 more |
| `SysTaskOrderApproval.created_by = Security.current_user_name() set on is_inserted()` | Order Approval | 14: Submitting an Order over 1,000 sends it for approval; Warehouse cannot claim an approval; Holder releases the task; +11 more |
| `SysTaskOrderApproval.created_on = now() set on is_inserted()` | Order Approval | 14: Submitting an Order over 1,000 sends it for approval; Warehouse cannot claim an approval; Holder releases the task; +11 more |
| `SysTaskOrderApproval.created_amount_total = copy of Order.amount_total` | Order Approval | 14: Submitting an Order over 1,000 sends it for approval; Warehouse cannot claim an approval; Holder releases the task; +11 more |
| `SysTaskOrderApproval.claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')` | Order Approval | 14: Submitting an Order over 1,000 sends it for approval; Warehouse cannot claim an approval; Holder releases the task; +11 more |
| `SysTaskOrderApproval.claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')` | Order Approval | 14: Submitting an Order over 1,000 sends it for approval; Warehouse cannot claim an approval; Holder releases the task; +11 more |
| `SysTaskOrderApproval.decided_by = Security.current_user_name() set on task_action in DECISIONS` | Order Approval | 14: Submitting an Order over 1,000 sends it for approval; Warehouse cannot claim an approval; Holder releases the task; +11 more |
| `SysTaskOrderApproval.decided_on = now() set on task_action in DECISIONS` | Order Approval | 14: Submitting an Order over 1,000 sends it for approval; Warehouse cannot claim an approval; Holder releases the task; +11 more |
| `SysTaskOrderApproval.decided_amount_total = Decimal(str(order.amount_total or 0)) set on task_action in DECISIONS` | Order Approval | 14: Submitting an Order over 1,000 sends it for approval; Warehouse cannot claim an approval; Holder releases the task; +11 more |
| `SysTaskOrderApproval: required decision_comment [when task_action == 'reject']` | Order Approval | 8: Warehouse cannot claim an approval; Only the holder can approve; Reject without a reason is refused; +5 more |
| `SysTaskOrderApproval: not logic_row.is_inserted() or logic_row.nest_level > 0` | Order Approval | 8: Warehouse cannot claim an approval; Only the holder can approve; Reject without a reason is refused; +5 more |
| `SysTaskOrderApproval: Security.current_user_has_role(assigned_role)` | Order Approval | 8: Warehouse cannot claim an approval; Only the holder can approve; Reject without a reason is refused; +5 more |
| `SysTaskOrderApproval: logic_row.old_row.claimed_by == Security.current_user_name()` | Order Approval | 8: Warehouse cannot claim an approval; Only the holder can approve; Reject without a reason is refused; +5 more |
| `SysTaskOrderApproval: timer_context.get() is not None` | Order Approval | 8: Warehouse cannot claim an approval; Only the holder can approve; Reject without a reason is refused; +5 more |
| `SysTaskOrderApproval: logic_row.nest_level > 0` | Order Approval | 8: Warehouse cannot claim an approval; Only the holder can approve; Reject without a reason is refused; +5 more |
| `SysTaskOrderApproval: logic_row.is_inserted() or task_action in ('claim', 'release', 'escalate') or not logic_row.are_attributes_changed([SysTaskOrderApproval.claimed_by, SysTaskOrderApproval.assigned_role, SysTaskOrderApproval.respond_by])` | Order Approval | 8: Warehouse cannot claim an approval; Only the holder can approve; Reject without a reason is refused; +5 more |
| `Rule.state(column=Order.order_status, action="order_action", transitions=SysOrderStatusTransition, conditions={"needs_approval": lambda row:` | Order Fulfillment | 23: Submitting an Order over 1,000 sends it for approval; Warehouse cannot claim an approval; Holder releases the task; +20 more |
| `Order.item_count = count(Item)` | Order Fulfillment | 35: Order within the credit limit is accepted; Order exactly at the credit limit is accepted; Order over the credit limit is rejected; +32 more |
| `Order: item_count > 0` | Order Fulfillment | 4: An Order cannot be approved directly; Submit without an Item is rejected; An Order cannot be shipped directly; +1 more |
| `Order.row_event → _create_fulfillment_task() [when order_status == 'Ready to Ship']` | Order Fulfillment | 9: Sales manager approves; Submitting an Order of exactly 1,000 needs no approval; Warehouse ships an Order; +6 more |
| `Order.date_shipped = today() set on order_status == 'Shipped'` | Order Fulfillment | 36: Order within the credit limit is accepted; Order exactly at the credit limit is accepted; Order over the credit limit is rejected; +33 more |
| `Order: logic_row.nest_level > 0` | Order Fulfillment | 4: An Order cannot be approved directly; Submit without an Item is rejected; An Order cannot be shipped directly; +1 more |
| `Order: order_action == 'ship' or (date_shipped is None if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.date_shipped]))` | Order Fulfillment | 4: An Order cannot be approved directly; Submit without an Item is rejected; An Order cannot be shipped directly; +1 more |
| `Order.row_event → _withdraw_open_tasks() [when order_status == 'Cancelled']` | Order Fulfillment | 5: Reject without a reason is refused; Sales manager rejects with a reason; Cancelling a Started Order; +2 more |
| `Rule.state(column=SysTaskOrderFulfillment.task_status, action="task_action", transitions=SysOrderFulfillmentTransition)` | Order Fulfillment | 6: Warehouse ships an Order; Warehouse releases a claimed task; Sales cannot claim a warehouse task; +3 more |
| `SysTaskOrderFulfillment.assigned_role = SysConfig.current().fulfillment_role set on is_inserted()` | Order Fulfillment | 9: Sales manager approves; Submitting an Order of exactly 1,000 needs no approval; Warehouse ships an Order; +6 more |
| `SysTaskOrderFulfillment.created_by = Security.current_user_name() set on is_inserted()` | Order Fulfillment | 9: Sales manager approves; Submitting an Order of exactly 1,000 needs no approval; Warehouse ships an Order; +6 more |
| `SysTaskOrderFulfillment.created_on = now() set on is_inserted()` | Order Fulfillment | 9: Sales manager approves; Submitting an Order of exactly 1,000 needs no approval; Warehouse ships an Order; +6 more |
| `SysTaskOrderFulfillment.claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release')` | Order Fulfillment | 9: Sales manager approves; Submitting an Order of exactly 1,000 needs no approval; Warehouse ships an Order; +6 more |
| `SysTaskOrderFulfillment.claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release')` | Order Fulfillment | 9: Sales manager approves; Submitting an Order of exactly 1,000 needs no approval; Warehouse ships an Order; +6 more |
| `SysTaskOrderFulfillment.decided_by = Security.current_user_name() set on task_action == 'ship'` | Order Fulfillment | 9: Sales manager approves; Submitting an Order of exactly 1,000 needs no approval; Warehouse ships an Order; +6 more |
| `SysTaskOrderFulfillment.decided_on = now() set on task_action == 'ship'` | Order Fulfillment | 9: Sales manager approves; Submitting an Order of exactly 1,000 needs no approval; Warehouse ships an Order; +6 more |
| `SysTaskOrderFulfillment: not logic_row.is_inserted() or logic_row.nest_level > 0` | Order Fulfillment | 1: Sales cannot claim a warehouse task |
| `SysTaskOrderFulfillment: Security.current_user_has_role(assigned_role)` | Order Fulfillment | 1: Sales cannot claim a warehouse task |
| `SysTaskOrderFulfillment: logic_row.old_row.claimed_by == Security.current_user_name()` | Order Fulfillment | 1: Sales cannot claim a warehouse task |
| `SysTaskOrderFulfillment: logic_row.nest_level > 0` | Order Fulfillment | 1: Sales cannot claim a warehouse task |
| `SysTaskOrderFulfillment: logic_row.is_inserted() or task_action in ('claim', 'release') or not logic_row.are_attributes_changed([SysTaskOrderFulfillment.claimed_by, SysTaskOrderFulfillment.assigned_role])` | Order Fulfillment | 1: Sales cannot claim a warehouse task |
| `SysTaskOrderFulfillment.row_event → _request_order_ship() [when task_status == 'Shipped']` | Order Fulfillment | 2: Warehouse ships an Order; A Shipped Order cannot be cancelled |
| `Customer: balance <= credit_limit` | Check Credit | 2: Order over the credit limit is rejected; Raising a quantity over the credit limit is rejected |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None and order_status != 'Cancelled'` | Check Credit | 36: Order within the credit limit is accepted; Order exactly at the credit limit is accepted; Order over the credit limit is rejected; +33 more |
| `Order.amount_total = sum(Item.amount)` | Check Credit | 35: Order within the credit limit is accepted; Order exactly at the credit limit is accepted; Order over the credit limit is rejected; +32 more |
| `Item.amount = quantity * unit_price` | Check Credit | 35: Order within the credit limit is accepted; Order exactly at the credit limit is accepted; Order over the credit limit is rejected; +32 more |
| `Item.unit_price = copy of Product.unit_price` | Check Credit | 35: Order within the credit limit is accepted; Order exactly at the credit limit is accepted; Order over the credit limit is rejected; +32 more |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |

</details>


_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**50 rules implement these requirements** (44 declarative, 6 Python events).

Each requirement below is shown with the rules that implement it. **The rules are what runs:** the engine enforces them on every change to the data, from every source (Admin App, API, messages), so they cannot be skipped. Read a requirement beside its rules, and you have traced it from business policy to the running system.

_Declarative rules are shown exactly as declared. Events are Python code: the report shows what each one says it does (its docstring), not an analysis of the code. Where a logic diagram is shown, click it to see how the rules connect._

<details markdown>
<summary>How to create the missing logic diagrams</summary>

Needs Graphviz (`brew install graphviz`). Tell your AI assistant:

```
create logic diagram for each requirement
```

or run this from the project root:

```
python docs/generators/logic_diagram_gv.py --each
```

Each diagram is saved under `docs/requirements/<name>/logic_diagrams/`. Then regenerate this report (`python requirements_traceability_report.py run`, from `test/api_logic_server_behave`).

</details>

&nbsp;


#### Check Credit

Process: Order To Cash

Use case: Place Order

Tests: ✅ 9 scenarios: 9 passed

```
1. The Customer's balance is less than the credit limit.
2. The Customer's balance is the sum of the unshipped, not Cancelled, Order amount_total.
3. The Order's amount_total is the sum of the Item amount.
4. The Item amount is the quantity * unit_price.
5. The Item unit_price is copied from the Product unit_price.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Customer: balance <= credit_limit` | constraint | declarative | Error: Customer {row.name}: balance ({row.balance}) exceeds credit limit ({row.credit_limit}) | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None and order_status != 'Cancelled'` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Order.amount_total = sum(Item.amount)` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Item.amount = quantity * unit_price` | formula | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Item.unit_price = copy of Product.unit_price` | copy | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |

#### Order Approval

Process: Order To Cash

Tests: ✅ 14 scenarios: 14 passed

```
**Process: Order to Cash**

**Order Approval:**

1. When an Order over 1,000 is submitted, it goes to the sales managers for approval,
   to respond within 2 days.
2. Approve lets it ship. Reject requires a reason, and cancels the Order.
3. If it is not decided in time, it is escalated to the sales director, with 2 more days.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Order.row_event → _create_approval_task() [when order_status == 'Awaiting Approval']` | row_event | event (Python) | Order event: an Order submitted over the approval threshold (routed to Awaiting Approval) goes to the sales managers - inserts its approval task (a row in their queue); the task's own rules set the team, Respond By, who and when, and the amount snapshot. | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `Order: logic_row.nest_level > 0` | constraint | declarative | Error: Order {row.id}: Approve and Reject are done on its approval task, by a sales manager | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.row_event → _request_order_decision() [when task_status in ('Approved', 'Rejected')]` | row_event | event (Python) | SysTaskOrderApproval event: the approver decided - requests the Order's approve or reject action, so the Order's own Rule.state changes it (Ready to Ship, or Cancelled). | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `Rule.state(column=SysTaskOrderApproval.task_status, action="task_action", transitions=SysOrderApprovalTransition)` | state | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.assigned_role = SysConfig.current().escalation_role if task_action == 'escalate' else SysConfig.current().approval_role set on is_inserted() or task_action == 'escalate'` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.respond_by = now() + datetime.timedelta(days=SysConfig.current().escalation_respond_days if task_action == 'escalate' else SysConfig.current().approval_respond_days) set on is_inserted() or task_action == 'escalate'` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.escalated_on = now() set on task_action == 'escalate'` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.created_by = Security.current_user_name() set on is_inserted()` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.created_on = now() set on is_inserted()` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.created_amount_total = copy of Order.amount_total` | copy | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.decided_by = Security.current_user_name() set on task_action in DECISIONS` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.decided_on = now() set on task_action in DECISIONS` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.decided_amount_total = Decimal(str(order.amount_total or 0)) set on task_action in DECISIONS` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: required decision_comment [when task_action == 'reject']` | required | declarative | Error: Reject requires a reason: enter the Decision Comment first | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: not logic_row.is_inserted() or logic_row.nest_level > 0` | constraint | declarative | Error: An approval task is created when its Order is submitted, not directly | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: Security.current_user_has_role(assigned_role)` | constraint | declarative | Error: Task {row.id} is for the {row.assigned_role} team | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: logic_row.old_row.claimed_by == Security.current_user_name()` | constraint | declarative | Error: Task {row.id}: only the person who claimed it can act on it | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: timer_context.get() is not None` | constraint | declarative | Error: Task {row.id}: escalation is done by the timer, when Respond By passes | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: logic_row.nest_level > 0` | constraint | declarative | Error: Task {row.id} is withdrawn only by cancelling its Order | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: logic_row.is_inserted() or task_action in ('claim', 'release', 'escalate') or not logic_row.are_attributes_changed([SysTaskOrderApproval.claimed_by, SysTaskOrderApproval.assigned_role, SysTaskOrderApproval.respond_by])` | constraint | declarative | Error: Task {row.id}: who holds it and Respond By change only by its actions | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |

**States: SysTaskOrderApproval.task_status** (from [logic/logic_discovery/order_to_cash/order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py)). Declared by `Rule.state`, 9 transitions.

```mermaid
stateDiagram-v2
    state "Queued" as s0
    state "Claimed" as s1
    state "Approved" as s2
    state "Rejected" as s3
    state "Withdrawn" as s4
    [*] --> s0
    s0 --> s1 : claim
    s1 --> s0 : release
    s1 --> s2 : approve
    s1 --> s3 : reject
    s0 --> s0 : escalate
    s1 --> s0 : escalate
    s0 --> s4 : withdraw
    s1 --> s4 : withdraw
    s2 --> [*]
    s3 --> [*]
    s4 --> [*]
```

#### Order Fulfillment

Process: Order To Cash

Tests: ✅ 14 scenarios: 14 passed

```
**Process: Order to Cash**

**Order Fulfillment:**

1. A new Order is Started. Submit sends it on; it must have at least one Item.
2. An Order ready to ship (submitted, and approved if it needed approval)
   goes to the warehouse team.
3. Ship sets date_shipped.
4. An Order not yet shipped can be cancelled.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Rule.state(column=Order.order_status, action="order_action", transitions=SysOrderStatusTransition, conditions={"needs_approval": lambda row:` | state | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.item_count = count(Item)` | count | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: item_count > 0` | constraint | declarative | Error: Order {row.id} has no Items: add one before Submit | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.row_event → _create_fulfillment_task() [when order_status == 'Ready to Ship']` | row_event | event (Python) | Order event: an Order that becomes Ready to Ship goes to the warehouse team - inserts its fulfillment task (a row in the team's queue); the task's own rules set who, when and the team. | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.date_shipped = today() set on order_status == 'Shipped'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: logic_row.nest_level > 0` | constraint | declarative | Error: Order {row.id}: Ship is done on its fulfillment task, by the warehouse | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: order_action == 'ship' or (date_shipped is None if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.date_shipped]))` | constraint | declarative | Error: Order {row.id}: date_shipped is set only by Ship | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.row_event → _withdraw_open_tasks() [when order_status == 'Cancelled']` | row_event | event (Python) | Order event: a cancelled Order leaves the team queues - requests withdraw on each of its open approval and fulfillment tasks. | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Rule.state(column=SysTaskOrderFulfillment.task_status, action="task_action", transitions=SysOrderFulfillmentTransition)` | state | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.assigned_role = SysConfig.current().fulfillment_role set on is_inserted()` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.created_by = Security.current_user_name() set on is_inserted()` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.created_on = now() set on is_inserted()` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release')` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release')` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.decided_by = Security.current_user_name() set on task_action == 'ship'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.decided_on = now() set on task_action == 'ship'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment: not logic_row.is_inserted() or logic_row.nest_level > 0` | constraint | declarative | Error: A fulfillment task is created when its Order is ready to ship, not directly | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment: Security.current_user_has_role(assigned_role)` | constraint | declarative | Error: Task {row.id} is for the {row.assigned_role} team | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment: logic_row.old_row.claimed_by == Security.current_user_name()` | constraint | declarative | Error: Task {row.id}: only the person who claimed it can act on it | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment: logic_row.nest_level > 0` | constraint | declarative | Error: Task {row.id} is withdrawn only by cancelling its Order | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment: logic_row.is_inserted() or task_action in ('claim', 'release') or not logic_row.are_attributes_changed([SysTaskOrderFulfillment.claimed_by, SysTaskOrderFulfillment.assigned_role])` | constraint | declarative | Error: Task {row.id}: who holds it changes only by Claim or Release | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.row_event → _request_order_ship() [when task_status == 'Shipped']` | row_event | event (Python) | SysTaskOrderFulfillment event: the warehouse shipped the task - requests the Order's ship action, so the Order's own Rule.state and constraints check it (and date_shipped is set). | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |

**States: Order.order_status** (from [logic/logic_discovery/order_to_cash/order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py)). Declared by `Rule.state`, 9 transitions. submit is routed: the rules choose its target.

```mermaid
stateDiagram-v2
    state "Started" as s0
    state "Awaiting Approval" as s1
    state "Ready to Ship" as s2
    state "Cancelled" as s3
    state "Shipped" as s4
    [*] --> s0
    s0 --> s1 : submit [needs_approval]
    s0 --> s2 : submit
    s1 --> s2 : approve
    s1 --> s3 : reject
    s2 --> s4 : ship
    s0 --> s3 : cancel
    s1 --> s3 : cancel
    s2 --> s3 : cancel
    s3 --> [*]
    s4 --> [*]
```

**States: SysTaskOrderFulfillment.task_status** (from [logic/logic_discovery/order_to_cash/order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py)). Declared by `Rule.state`, 6 transitions.

```mermaid
stateDiagram-v2
    state "Queued" as s0
    state "Claimed" as s1
    state "Shipped" as s2
    state "Withdrawn" as s3
    [*] --> s0
    s0 --> s1 : claim
    s1 --> s0 : release
    s1 --> s2 : ship
    s0 --> s3 : withdraw
    s1 --> s3 : withdraw
    s2 --> [*]
    s3 --> [*]
```


&nbsp;
&nbsp;

## Data Model

The tables the rules run over. Derived columns (in italics) are computed by rules — no code writes them. Tinted groups are the subtypes.

![db diagram](db_diagram.generated.svg)

_Generated from `docs/db.dbml` (parents above children; shaded rows are derived by rules). To use your own layout, save it as `docs/db_diagram.png`._



&nbsp;

### Derived columns


<details markdown>
<summary>Show the 24 derived columns and their rules</summary>

| Table | Column | Rule | Definition |
|---|---|---|---|
| SysTaskOrderApproval | assigned_role | formula | `SysTaskOrderApproval.assigned_role = SysConfig.current().escalation_role if task_action == 'escalate' else SysConfig.current().approval_role set on is_inserted() or task_action == 'escalate'` |
| SysTaskOrderApproval | respond_by | formula | `SysTaskOrderApproval.respond_by = now() + datetime.timedelta(days=SysConfig.current().escalation_respond_days if task_action == 'escalate' else SysConfig.current().approval_respond_days) set on is_inserted() or task_action == 'escalate'` |
| SysTaskOrderApproval | escalated_on | formula | `SysTaskOrderApproval.escalated_on = now() set on task_action == 'escalate'` |
| SysTaskOrderApproval | created_by | formula | `SysTaskOrderApproval.created_by = Security.current_user_name() set on is_inserted()` |
| SysTaskOrderApproval | created_on | formula | `SysTaskOrderApproval.created_on = now() set on is_inserted()` |
| SysTaskOrderApproval | created_amount_total | copy | `SysTaskOrderApproval.created_amount_total = copy of Order.amount_total` |
| SysTaskOrderApproval | claimed_by | formula | `SysTaskOrderApproval.claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')` |
| SysTaskOrderApproval | claimed_on | formula | `SysTaskOrderApproval.claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')` |
| SysTaskOrderApproval | decided_by | formula | `SysTaskOrderApproval.decided_by = Security.current_user_name() set on task_action in DECISIONS` |
| SysTaskOrderApproval | decided_on | formula | `SysTaskOrderApproval.decided_on = now() set on task_action in DECISIONS` |
| SysTaskOrderApproval | decided_amount_total | formula | `SysTaskOrderApproval.decided_amount_total = Decimal(str(order.amount_total or 0)) set on task_action in DECISIONS` |
| Order | item_count | count | `Order.item_count = count(Item)` |
| Order | date_shipped | formula | `Order.date_shipped = today() set on order_status == 'Shipped'` |
| SysTaskOrderFulfillment | assigned_role | formula | `SysTaskOrderFulfillment.assigned_role = SysConfig.current().fulfillment_role set on is_inserted()` |
| SysTaskOrderFulfillment | created_by | formula | `SysTaskOrderFulfillment.created_by = Security.current_user_name() set on is_inserted()` |
| SysTaskOrderFulfillment | created_on | formula | `SysTaskOrderFulfillment.created_on = now() set on is_inserted()` |
| SysTaskOrderFulfillment | claimed_by | formula | `SysTaskOrderFulfillment.claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release')` |
| SysTaskOrderFulfillment | claimed_on | formula | `SysTaskOrderFulfillment.claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release')` |
| SysTaskOrderFulfillment | decided_by | formula | `SysTaskOrderFulfillment.decided_by = Security.current_user_name() set on task_action == 'ship'` |
| SysTaskOrderFulfillment | decided_on | formula | `SysTaskOrderFulfillment.decided_on = now() set on task_action == 'ship'` |
| Customer | balance | sum | `Customer.balance = sum(Order.amount_total) where date_shipped is None and order_status != 'Cancelled'` |
| Order | amount_total | sum | `Order.amount_total = sum(Item.amount)` |
| Item | amount | formula | `Item.amount = quantity * unit_price` |
| Item | unit_price | copy | `Item.unit_price = copy of Product.unit_price` |

</details>



&nbsp;

### Ontology and Lineage

The ontology describes this system's data for other tools, in the W3C standards OWL and SHACL: the classes, their subtypes and properties, every rule, and column-level lineage (which columns each value is computed from). It is generated from the models, rules and requirements, so it cannot drift from them. It describes; the rules engine enforces.


Not created yet for this project. To create it, ask your AI assistant: *create the ontology*. It writes `docs/ontology/` (the OWL ontology, SHACL shapes, lineage as CSV and JSON, and a readable page).

**Heads-up: lineage for your data catalog.** Export of this lineage to [OpenLineage](https://openlineage.io), the open standard that data catalogs import (for example Google Cloud Knowledge Catalog, Atlan and Marquez), is planned. **Why you might want it:** a catalog usually infers lineage from SQL and pipelines, while rules declare it, so the catalog's impact analysis ("what is affected if this column changes?") becomes exact.



&nbsp;
&nbsp;

## Security (RBAC)

Who can do what: each role's permissions, and which rows each role can see.

**Security enabled: yes** (`SECURITY_ENABLED` in `config/default.env`).


&nbsp;

### Roles and CRUD (DefaultRolePermission)

| Role | Read | Insert | Update | Delete |
|---|---|---|---|---|
| sa | ✅ | ✅ | ✅ | ✅ |
| tenant | ✅ | — | — | ✅ |
| CS_ADMIN | ✅ | ✅ | ✅ | ✅ |
| manager | ✅ | ✅ | ✅ | — |
| teller | ✅ | ✅ | ✅ | — |
| customer | ✅ | ✅ | ✅ | — |
| readonly | ✅ | — | — | — |
| public | ✅ | — | — | — |
| default-roles-kcals | ✅ | ✅ | ✅ | — |
| uma_authorization | ✅ | ✅ | ✅ | — |
| _role | ✅ | ✅ | ✅ | — |


&nbsp;

### Row-level grants (Grant)

| Table | Role | Filter | Requirement |
|---|---|---|---|
| Item | sales |  |  |


&nbsp;
&nbsp;

## Messages and APIs

How data enters and leaves beyond the standard API: Kafka topics in and out, custom HTTP endpoints — and whether any test touches each one.

No Kafka topics or custom API endpoints found.


&nbsp;
&nbsp;

## Tests and Results

**✅ 37 scenarios: 37 passed, 0 failed; took 1.4 s** (from the last run, `logs/behave.log`).

Each test drives the running system the way any client would — create an order, change a quantity, ship it — and checks the result.

**The logic log** is what makes them more than pass/fail. Business rules run inside the server on every commit, so the server records exactly what they did, and this report embeds that record for each scenario. Two things to look for:

1. **It shows every rule that runs.** Each line is one rule execution, with the row's state, old and new values. You see not just that a test passed, but which rules ran and what each one changed.
2. **The nesting shows multi-table chaining.** Indentation follows the cascade: a change to an Item adjusts its Order, which adjusts its Customer.

<details markdown>
<summary>How to read the logic log</summary>

Open a scenario's "Rules exercised and logic log" block to see it. The log is shown in full, attribute values included, because those values are what you diagnose from when a rule produces an unexpected result.

To read a log line:

```
....Order[16] {Update - Adjusting order: amount_total} id: 16, customer_id: 19, amount_total:  [0.0-->] 90.0

```

- The leading dots are the depth in the cascade: Item (2 dots), its Order (4), its Customer (6).
- `Order[16]` is the row; `{...}` is the rule or action that ran; the rest is the row's attribute values at that step.
- `[0.0-->] 90.0` marks a value the rules changed, with its old and new value.
- The log is in phases: **ROW LOGIC** (derivations and constraints, as rows change), **COMMIT LOGIC** (checks that need the finished aggregates), and **AFTER_FLUSH LOGIC** (events that need database-assigned keys, such as the Kafka publish).

More: [Logic Log](https://apilogicserver.github.io/Docs/Logic-Debug/#logic-log).

</details>

&nbsp;

<details markdown>
<summary>How to add more tests, and run them</summary>

**1. Have AI create them.** This project's context tells your AI assistant how (`.github/copilot-instructions.md`, `docs/training/testing.md`). Just say:

```

create tests from rules

```

The assistant reads `database/models.py`, the logic files and the custom APIs, then writes `.feature` files and step implementations under `test/api_logic_server_behave/features/`. Then say `run the tests` and `run the requirements traceability report` and the assistant does both.

Or, to have each requirement's tests linked in the Tests column above (it matches on `Feature:` name), say which names to use:

```

create tests from rules, one Feature per requirement, named exactly:
- Check Credit
- Order Approval
- Order Fulfillment

```

_Tests with other names still run and appear below; they just aren't linked to a requirement._

**2. You can also define tests manually.** Add a `<name>.feature` file (Gherkin) under `test/api_logic_server_behave/features/` and its steps under `features/steps/`. The steps call the running API, so tests exercise the same rules as any client. See `docs/training/testing.md` for the patterns that keep tests repeatable.

**Or run them yourself** (server running, from `test/api_logic_server_behave`):

```

python behave_run.py --outfile=logs/behave.log
python requirements_traceability_report.py run

```

</details>

<details markdown>
<summary>Show the 37 scenarios, each with the rules it ran and its logic log</summary>


&nbsp;
&nbsp;

### Feature: Check Credit  

&nbsp;
&nbsp;

#### Scenario: Order within the credit limit is accepted ✅ (0.03 s)
&emsp;  Scenario: Order within the credit limit is accepted  
&emsp;&emsp;    Given a new Customer with credit limit 2000  
&emsp;&emsp;    When sam creates an Order with 4 Gadget  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Item unit_price is 150  
&emsp;&emsp;    And the Item amount is 600  
&emsp;&emsp;    And the Order amount_total is 600  
&emsp;&emsp;    And the Order item_count is 1  
&emsp;&emsp;    And the Customer balance is 600  
&emsp;&emsp;    And the logic log shows "balance as Sum"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order within the credit limit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order within the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x1097e49d0, at=15:08:11.821, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,821 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x109f33ed0  session: 0x1097e49d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,821 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x109f33ed0  session: 0x1097e49d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,821 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x109f33ed0  session: 0x1097e49d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,821 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1097e49d0, at=15:08:11.822, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,822 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1097e49d0, at=15:08:11.823, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,823 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x109f33ed0  session: 0x1097e49d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,823 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109dc2650, at=15:08:11.827, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,827 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 12, product_id: 1, quantity: 4, amount: None, unit_price: None  row: 0x109f17f50  session: 0x109dc2650  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,827 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 12, product_id: 1, quantity: 4, amount: None, unit_price: 150.0000000000  row: 0x109f17f50  session: 0x109dc2650  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,828 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 12, product_id: 1, quantity: 4, amount: 600.0000000000, unit_price: 150.0000000000  row: 0x109f17f50  session: 0x109dc2650  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,828 - logic_logger - INFO
....Order[12] {Update - Adjusting order: item_count, amount_total} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 600.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x109fa4f50  session: 0x109dc2650  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,828 - logic_logger - INFO
......Customer[6] {Update - Adjusting customer: balance} id: 6, name: Test 1798067291812502000, balance:  [0E-10-->] 600.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x109fa84d0  session: 0x109dc2650  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,829 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109dc2650, at=15:08:11.829, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,829 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109dc2650, at=15:08:11.831, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,831 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 600.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x109fa4f50  session: 0x109dc2650  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,831 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order exactly at the credit limit is accepted ✅ (0.02 s)
&emsp;  Scenario: Order exactly at the credit limit is accepted  
&emsp;&emsp;    Given a new Customer with credit limit 1500  
&emsp;&emsp;    When sam creates an Order with 10 Gadget  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Customer balance is 1500  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order exactly at the credit limit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order exactly at the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27240, at=15:08:11.849, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,849 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x109fa5bd0  session: 0x109f27240  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,849 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x109fa5bd0  session: 0x109f27240  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,849 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x109fa5bd0  session: 0x109f27240  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,849 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27240, at=15:08:11.850, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,850 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27240, at=15:08:11.850, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,850 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x109fa5bd0  session: 0x109f27240  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,850 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27790, at=15:08:11.853, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,853 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 13, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x109f69d50  session: 0x109f27790  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,853 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 13, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x109f69d50  session: 0x109f27790  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,854 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 13, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x109f69d50  session: 0x109f27790  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,854 - logic_logger - INFO
....Order[13] {Update - Adjusting order: item_count, amount_total} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10a94e210  session: 0x109f27790  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,854 - logic_logger - INFO
......Customer[7] {Update - Adjusting customer: balance} id: 7, name: Test 1798067291845345000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 1500.0000000000, email: None, email_opt_out: None  row: 0x10a964dd0  session: 0x109f27790  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,854 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27790, at=15:08:11.855, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,855 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27790, at=15:08:11.856, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,856 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10a94e210  session: 0x109f27790  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,856 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order over the credit limit is rejected ✅ (0.02 s)
&emsp;  Scenario: Order over the credit limit is rejected  
&emsp;&emsp;    Given a new Customer with credit limit 1000  
&emsp;&emsp;    When sam creates an Order with 7 Gadget  
&emsp;&emsp;    Then the request is rejected with "exceeds credit limit"  
&emsp;&emsp;    And the Customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order over the credit limit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
    2. Constraint Customer.credit_limit_check  
  Order  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order over the credit limit is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27130, at=15:08:11.865, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,865 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x109ab1310  session: 0x109f27130  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,865 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x109ab1310  session: 0x109f27130  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,866 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x109ab1310  session: 0x109f27130  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,866 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27130, at=15:08:11.866, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,866 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27130, at=15:08:11.866, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,866 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x109ab1310  session: 0x109f27130  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,867 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27bd0, at=15:08:11.869, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,869 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 14, product_id: 1, quantity: 7, amount: None, unit_price: None  row: 0x10a95e5d0  session: 0x109f27bd0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,870 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 14, product_id: 1, quantity: 7, amount: None, unit_price: 150.0000000000  row: 0x10a95e5d0  session: 0x109f27bd0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,870 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 14, product_id: 1, quantity: 7, amount: 1050.0000000000, unit_price: 150.0000000000  row: 0x10a95e5d0  session: 0x109f27bd0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,870 - logic_logger - INFO
....Order[14] {Update - Adjusting order: item_count, amount_total} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1050.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10a94fb10  session: 0x109f27bd0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,870 - logic_logger - INFO
......Customer[8] {Update - Adjusting customer: balance} id: 8, name: Test 1798067291861404000, balance:  [0E-10-->] 1050.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a966450  session: 0x109f27bd0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,872 - logic_logger - INFO
......Customer[8] {Constraint Failure (Customer.credit_limit_check): Customer Test 1798067291861404000: balance (1050.0000000000) exceeds credit limit (1000.0000000000)} id: 8, name: Test 1798067291861404000, balance:  [0E-10-->] 1050.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a966450  session: 0x109f27bd0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,872 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Raising a quantity over the credit limit is rejected ✅ (0.02 s)
&emsp;  Scenario: Raising a quantity over the credit limit is rejected  
&emsp;&emsp;    Given a new Customer with credit limit 1000  
&emsp;&emsp;    And sam creates an Order with 2 Gadget  
&emsp;&emsp;    When sam changes the Item quantity to 7  
&emsp;&emsp;    Then the request is rejected with "exceeds credit limit"  
&emsp;&emsp;    And the Customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Raising a quantity over the credit limit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
    2. Constraint Customer.credit_limit_check  
  Order  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Raising a quantity over the credit limit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27240, at=15:08:11.882, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,882 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aa52990  session: 0x109f27240  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,882 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aa52990  session: 0x109f27240  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,882 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa52990  session: 0x109f27240  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,882 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27240, at=15:08:11.883, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,883 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27240, at=15:08:11.883, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,883 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa52990  session: 0x109f27240  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,883 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26e00, at=15:08:11.886, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,886 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 15, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a965650  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,886 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 15, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a965650  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,887 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 15, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a965650  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,887 - logic_logger - INFO
....Order[15] {Update - Adjusting order: item_count, amount_total} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa532f0  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,887 - logic_logger - INFO
......Customer[9] {Update - Adjusting customer: balance} id: 9, name: Test 1798067291878382000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10aa740d0  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,887 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26e00, at=15:08:11.888, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,888 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26e00, at=15:08:11.888, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,888 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa532f0  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,889 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26cf0, at=15:08:11.892, user=sam, request=PATCH /api/Item/14/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,892 - logic_logger - INFO
..Item[14] {Update - client} id: 14, order_id: 15, product_id: 1, quantity:  [2-->] 7, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10aa5ef50  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,892 - logic_logger - INFO
..Item[14] {Formula amount} id: 14, order_id: 15, product_id: 1, quantity:  [2-->] 7, amount:  [300.0000000000-->] 1050.0000000000, unit_price: 150.0000000000  row: 0x10aa5ef50  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,892 - logic_logger - INFO
....Order[15] {Update - Adjusting order: amount_total} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 1050.0000000000, order_status: Started, item_count: 1  row: 0x10aa53f70  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,893 - logic_logger - INFO
......Customer[9] {Update - Adjusting customer: balance} id: 9, name: Test 1798067291878382000, balance:  [300.0000000000-->] 1050.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10aa769d0  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,893 - logic_logger - INFO
......Customer[9] {Constraint Failure (Customer.credit_limit_check): Customer Test 1798067291878382000: balance (1050.0000000000) exceeds credit limit (1000.0000000000)} id: 9, name: Test 1798067291878382000, balance:  [300.0000000000-->] 1050.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10aa769d0  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,893 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing a quantity adjusts the balance ✅ (0.03 s)
&emsp;  Scenario: Changing a quantity adjusts the balance  
&emsp;&emsp;    Given a new Customer with credit limit 2000  
&emsp;&emsp;    And sam creates an Order with 2 Gadget  
&emsp;&emsp;    When sam changes the Item quantity to 5  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Item amount is 750  
&emsp;&emsp;    And the Order amount_total is 750  
&emsp;&emsp;    And the Customer balance is 750  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing a quantity adjusts the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Changing a quantity adjusts the balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa846b0, at=15:08:11.903, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,903 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aa52d50  session: 0x10aa846b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,903 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aa52d50  session: 0x10aa846b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,903 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa52d50  session: 0x10aa846b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,903 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa846b0, at=15:08:11.904, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,904 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa846b0, at=15:08:11.904, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,904 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa52d50  session: 0x10aa846b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,904 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26cf0, at=15:08:11.907, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,907 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 16, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10aa77dd0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,907 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 16, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10aa77dd0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,908 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 16, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10aa77dd0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,908 - logic_logger - INFO
....Order[16] {Update - Adjusting order: item_count, amount_total} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa531b0  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,908 - logic_logger - INFO
......Customer[10] {Update - Adjusting customer: balance} id: 10, name: Test 1798067291898852000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aa77750  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,908 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26cf0, at=15:08:11.909, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,909 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26cf0, at=15:08:11.909, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,909 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa531b0  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,909 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26e00, at=15:08:11.913, user=sam, request=PATCH /api/Item/15/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,913 - logic_logger - INFO
..Item[15] {Update - client} id: 15, order_id: 16, product_id: 1, quantity:  [2-->] 5, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10aa76ed0  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,913 - logic_logger - INFO
..Item[15] {Formula amount} id: 15, order_id: 16, product_id: 1, quantity:  [2-->] 5, amount:  [300.0000000000-->] 750.0000000000, unit_price: 150.0000000000  row: 0x10aa76ed0  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,913 - logic_logger - INFO
....Order[16] {Update - Adjusting order: amount_total} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 750.0000000000, order_status: Started, item_count: 1  row: 0x10aa52df0  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,913 - logic_logger - INFO
......Customer[10] {Update - Adjusting customer: balance} id: 10, name: Test 1798067291898852000, balance:  [300.0000000000-->] 750.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a965cd0  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,913 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26e00, at=15:08:11.914, user=sam, request=PATCH /api/Item/15/)   										 - 2026-12-23 15:08:11,914 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26e00, at=15:08:11.915, user=sam, request=PATCH /api/Item/15/)   										 - 2026-12-23 15:08:11,915 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 750.0000000000, order_status: Started, item_count: 1  row: 0x10aa52df0  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,915 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting an Item reduces the balance ✅ (0.03 s)
&emsp;  Scenario: Deleting an Item reduces the balance  
&emsp;&emsp;    Given a new Customer with credit limit 2000  
&emsp;&emsp;    And sam creates an Order with 2 Gadget  
&emsp;&emsp;    And sam adds 3 Widget to the Order  
&emsp;&emsp;    When sam deletes the first Item  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Order amount_total is 270  
&emsp;&emsp;    And the Order item_count is 1  
&emsp;&emsp;    And the Customer balance is 270  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting an Item reduces the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Deleting an Item reduces the balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27020, at=15:08:11.928, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,928 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10a94ef30  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,928 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10a94ef30  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,928 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10a94ef30  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,928 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27020, at=15:08:11.929, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,929 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27020, at=15:08:11.929, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,929 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10a94ef30  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,929 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27bd0, at=15:08:11.932, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,932 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 17, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x109ed7c50  session: 0x109f27bd0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,932 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 17, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x109ed7c50  session: 0x109f27bd0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,933 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 17, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x109ed7c50  session: 0x109f27bd0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,933 - logic_logger - INFO
....Order[17] {Update - Adjusting order: item_count, amount_total} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa7ce10  session: 0x109f27bd0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,933 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Test 1798067291924600000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a9704d0  session: 0x109f27bd0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,933 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27bd0, at=15:08:11.934, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,934 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27bd0, at=15:08:11.934, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,934 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa7ce10  session: 0x109f27bd0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,934 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27f00, at=15:08:11.937, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,937 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 17, product_id: 2, quantity: 3, amount: None, unit_price: None  row: 0x10aa5e150  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,937 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 17, product_id: 2, quantity: 3, amount: None, unit_price: 90.0000000000  row: 0x10aa5e150  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,938 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 17, product_id: 2, quantity: 3, amount: 270.0000000000, unit_price: 90.0000000000  row: 0x10aa5e150  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,938 - logic_logger - INFO
....Order[17] {Update - Adjusting order: item_count, amount_total} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 570.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10aa7c910  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,938 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Test 1798067291924600000, balance:  [300.0000000000-->] 570.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a973dd0  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,938 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27f00, at=15:08:11.939, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,939 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27f00, at=15:08:11.939, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,939 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 570.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10aa7c910  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,940 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27ce0, at=15:08:11.943, user=sam, request=DELETE /api/Item/16/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,943 - logic_logger - INFO
..Item[16] {Delete - client} id: 16, order_id: 17, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x109f6bad0  session: 0x109f27ce0  ins_upd_dlt: dlt, initial: dlt - 2026-12-23 15:08:11,943 - logic_logger - INFO
....Order[17] {Update - Adjusting order: item_count, amount_total} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [570.0000000000-->] 270.0000000000, order_status: Started, item_count:  [2-->] 1  row: 0x10aa7df90  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,943 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Test 1798067291924600000, balance:  [570.0000000000-->] 270.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a973750  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,944 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27ce0, at=15:08:11.944, user=sam, request=DELETE /api/Item/16/)   										 - 2026-12-23 15:08:11,944 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27ce0, at=15:08:11.945, user=sam, request=DELETE /api/Item/16/)   										 - 2026-12-23 15:08:11,945 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [570.0000000000-->] 270.0000000000, order_status: Started, item_count:  [2-->] 1  row: 0x10aa7df90  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,945 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an Order to another Customer adjusts both balances ✅ (0.03 s)
&emsp;  Scenario: Moving an Order to another Customer adjusts both balances  
&emsp;&emsp;    Given a new Customer with credit limit 2000  
&emsp;&emsp;    And sam creates an Order with 2 Gadget  
&emsp;&emsp;    And a second new Customer with credit limit 2000  
&emsp;&emsp;    When sam moves the Order to the second Customer  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Customer balance is 0  
&emsp;&emsp;    And the second Customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an Order to another Customer adjusts both balances
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an Order to another Customer adjusts both balances (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27020, at=15:08:11.957, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,957 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aa528f0  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,957 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aa528f0  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,957 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa528f0  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,957 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27020, at=15:08:11.958, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,958 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27020, at=15:08:11.958, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,958 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa528f0  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,958 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27350, at=15:08:11.961, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,961 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 18, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a964850  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,961 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 18, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a964850  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,961 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 18, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a964850  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,961 - logic_logger - INFO
....Order[18] {Update - Adjusting order: item_count, amount_total} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa52490  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,961 - logic_logger - INFO
......Customer[12] {Update - Adjusting customer: balance} id: 12, name: Test 1798067291953418000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aa5eb50  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,962 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27350, at=15:08:11.963, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,963 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27350, at=15:08:11.963, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,963 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa52490  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,963 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27240, at=15:08:11.969, user=sam, request=PATCH /api/Order/18/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,969 - logic_logger - INFO
..Order[18] {Update - client} id: 18, notes: behave test, customer_id:  [12-->] 13, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10aa7d8b0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,969 - logic_logger - INFO
....Customer[13] {Update - Adjusting customer: balance, balance} id: 13, name: Test 1798067291965285000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aa74b50  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,970 - logic_logger - INFO
....Customer[12] {Update - Adjusting Old customer} id: 12, name: Test 1798067291953418000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aa74f50  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,970 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27240, at=15:08:11.971, user=sam, request=PATCH /api/Order/18/)   										 - 2026-12-23 15:08:11,971 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27240, at=15:08:11.971, user=sam, request=PATCH /api/Order/18/)   										 - 2026-12-23 15:08:11,971 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: behave test, customer_id:  [12-->] 13, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10aa7d8b0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,971 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an Item to another Order adjusts both Orders ✅ (0.04 s)
&emsp;  Scenario: Moving an Item to another Order adjusts both Orders  
&emsp;&emsp;    Given a new Customer with credit limit 5000  
&emsp;&emsp;    And sam creates an Order with 2 Gadget  
&emsp;&emsp;    And sam creates a second Order with 1 Widget  
&emsp;&emsp;    When sam moves the first Item to the second Order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Order amount_total is 0  
&emsp;&emsp;    And the Order item_count is 0  
&emsp;&emsp;    And the second Order amount_total is 390  
&emsp;&emsp;    And the second Order item_count is 2  
&emsp;&emsp;    And the Customer balance is 390  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an Item to another Order adjusts both Orders
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an Item to another Order adjusts both Orders (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa84c00, at=15:08:11.982, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,982 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aa51810  session: 0x10aa84c00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,983 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aa51810  session: 0x10aa84c00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,983 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa51810  session: 0x10aa84c00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,983 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa84c00, at=15:08:11.983, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,983 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa84c00, at=15:08:11.984, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,984 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa51810  session: 0x10aa84c00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,984 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26690, at=15:08:11.986, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,986 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 19, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10aa76fd0  session: 0x109f26690  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,986 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 19, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10aa76fd0  session: 0x109f26690  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,987 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 19, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10aa76fd0  session: 0x109f26690  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,987 - logic_logger - INFO
....Order[19] {Update - Adjusting order: item_count, amount_total} id: 19, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa52ad0  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,987 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1798067291978875000, balance:  [0E-10-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aa746d0  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,987 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26690, at=15:08:11.988, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,988 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26690, at=15:08:11.989, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,989 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa52ad0  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,989 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26f10, at=15:08:11.991, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,991 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aa53070  session: 0x109f26f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,991 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aa53070  session: 0x109f26f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,992 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa53070  session: 0x109f26f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,992 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26f10, at=15:08:11.992, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,992 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26f10, at=15:08:11.992, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:11,992 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa53070  session: 0x109f26f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,992 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26cf0, at=15:08:11.995, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:11,995 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 20, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10aa74e50  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,995 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 20, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10aa74e50  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,996 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 20, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10aa74e50  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:11,996 - logic_logger - INFO
....Order[20] {Update - Adjusting order: item_count, amount_total} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa52990  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,996 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1798067291978875000, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aa5d1d0  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,996 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26cf0, at=15:08:11.997, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,997 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26cf0, at=15:08:11.997, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:11,997 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa52990  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:11,997 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27350, at=15:08:12.001, user=sam, request=PATCH /api/Item/19/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,001 - logic_logger - INFO
..Item[19] {Update - client} id: 19, order_id:  [19-->] 20, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10aa748d0  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,001 - logic_logger - INFO
..Item[19] {Prune Formula: amount [['quantity', 'unit_price']]} id: 19, order_id:  [19-->] 20, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10aa748d0  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,001 - logic_logger - INFO
....Order[20] {Update - Adjusting order: item_count, item_count, amount_total, amount_total} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10a94f6b0  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,001 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1798067291978875000, balance:  [390.0000000000-->] 690.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10a97c650  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,001 - logic_logger - INFO
....Order[19] {Update - Adjusting Old order} id: 19, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, order_status: Started, item_count:  [1-->] 0  row: 0x10a94f890  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,002 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1798067291978875000, balance:  [690.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10a97c650  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,003 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27350, at=15:08:12.003, user=sam, request=PATCH /api/Item/19/)   										 - 2026-12-23 15:08:12,003 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27350, at=15:08:12.004, user=sam, request=PATCH /api/Item/19/)   										 - 2026-12-23 15:08:12,004 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10a94f6b0  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,004 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, order_status: Started, item_count:  [1-->] 0  row: 0x10a94f890  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,004 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing the Product re-copies the price ✅ (0.03 s)
&emsp;  Scenario: Changing the Product re-copies the price  
&emsp;&emsp;    Given a new Customer with credit limit 2000  
&emsp;&emsp;    And sam creates an Order with 2 Gadget  
&emsp;&emsp;    When sam changes the Item product to Widget  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Item unit_price is 90  
&emsp;&emsp;    And the Item amount is 180  
&emsp;&emsp;    And the Customer balance is 180  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing the Product re-copies the price
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Changing the Product re-copies the price (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27350, at=15:08:12.022, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,022 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10a94fb10  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,022 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10a94fb10  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,023 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10a94fb10  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,023 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27350, at=15:08:12.023, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,023 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27350, at=15:08:12.024, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,024 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10a94fb10  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,024 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26cf0, at=15:08:12.026, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,027 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 21, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a9720d0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,027 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 21, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a9720d0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,027 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 21, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a9720d0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,027 - logic_logger - INFO
....Order[21] {Update - Adjusting order: item_count, amount_total} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa51ef0  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,027 - logic_logger - INFO
......Customer[15] {Update - Adjusting customer: balance} id: 15, name: Test 1798067292018195000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a972350  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,028 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26cf0, at=15:08:12.028, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,028 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26cf0, at=15:08:12.029, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,029 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa51ef0  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,029 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27240, at=15:08:12.032, user=sam, request=PATCH /api/Item/21/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,032 - logic_logger - INFO
..Item[21] {Update - client} id: 21, order_id: 21, product_id:  [1-->] 2, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a972c50  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,032 - logic_logger - INFO
..Item[21] {copy_rules for role: product - unit_price} id: 21, order_id: 21, product_id:  [1-->] 2, quantity: 2, amount: 300.0000000000, unit_price:  [150.0000000000-->] 90.0000000000  row: 0x10a972c50  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,033 - logic_logger - INFO
..Item[21] {Formula amount} id: 21, order_id: 21, product_id:  [1-->] 2, quantity: 2, amount:  [300.0000000000-->] 180.0000000000, unit_price:  [150.0000000000-->] 90.0000000000  row: 0x10a972c50  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,033 - logic_logger - INFO
....Order[21] {Update - Adjusting order: amount_total} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 180.0000000000, order_status: Started, item_count: 1  row: 0x10aa51e50  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,033 - logic_logger - INFO
......Customer[15] {Update - Adjusting customer: balance} id: 15, name: Test 1798067292018195000, balance:  [300.0000000000-->] 180.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aa5ded0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,033 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27240, at=15:08:12.034, user=sam, request=PATCH /api/Item/21/)   										 - 2026-12-23 15:08:12,034 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27240, at=15:08:12.035, user=sam, request=PATCH /api/Item/21/)   										 - 2026-12-23 15:08:12,035 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 180.0000000000, order_status: Started, item_count: 1  row: 0x10aa51e50  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,035 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Order Approval  

&nbsp;
&nbsp;

#### Scenario: Submitting an Order over 1,000 sends it for approval ✅ (0.03 s)
&emsp;  Scenario: Submitting an Order over 1,000 sends it for approval  
&emsp;&emsp;    Given a new Customer with credit limit 5000  
&emsp;&emsp;    And sam creates an Order with 10 Gadget  
&emsp;&emsp;    When sam presses submit on the Order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Order status is "Awaiting Approval"  
&emsp;&emsp;    And the approval task is "Queued" for "sales_manager"  
&emsp;&emsp;    And the approval task was created by "sam" for amount 1500  
&emsp;&emsp;    And the approval task Respond By is 2 days from now  
&emsp;&emsp;    And the Order has no fulfillment task  
&emsp;&emsp;    And the logic log shows "SysTaskOrderApproval"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submitting an Order over 1,000 sends it for approval
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    13. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    14. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    16. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
```
**Logic Log** in Scenario: Submitting an Order over 1,000 sends it for approval (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f26e00, at=15:08:12.048, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,048 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aa7e350  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,048 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aa7e350  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,048 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa7e350  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,048 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26e00, at=15:08:12.048, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,048 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26e00, at=15:08:12.049, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,049 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa7e350  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,049 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f279b0, at=15:08:12.052, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,052 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 22, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10a9703d0  session: 0x109f279b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,052 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 22, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10a9703d0  session: 0x109f279b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,052 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 22, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10a9703d0  session: 0x109f279b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,052 - logic_logger - INFO
....Order[22] {Update - Adjusting order: item_count, amount_total} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa7f4d0  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,052 - logic_logger - INFO
......Customer[16] {Update - Adjusting customer: balance} id: 16, name: Test 1798067292043901000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10a964e50  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,053 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f279b0, at=15:08:12.054, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,054 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f279b0, at=15:08:12.054, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,054 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa7f4d0  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,054 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26e00, at=15:08:12.057, user=sam, request=POST /api/Order/22/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,057 - logic_logger - INFO
..Order[22] {Update - client} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10aa51590  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,057 - logic_logger - INFO
..Order[22] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aa51590  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,058 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 22 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 22 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 22 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.060038, reason: Order 22 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.060038, reason: Order 22 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.060038, reason: Order 22 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.060260, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f26e00, at=15:08:12.060, user=sam, request=POST /api/Order/22/submit)   										 - 2026-12-23 15:08:12,060 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26e00, at=15:08:12.061, user=sam, request=POST /api/Order/22/submit)   										 - 2026-12-23 15:08:12,061 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aa51590  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,061 - logic_logger - INFO
....SysTaskOrderApproval[4] {AfterFlush Event} id: 4, order_id: 22, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.060038, reason: Order 22 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.060260, created_amount_total: 1500.0000000000  (+7 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales manager claims, and a second claim is rejected ✅ (0.04 s)
&emsp;  Scenario: Sales manager claims, and a second claim is rejected  
&emsp;&emsp;    Given an Order of 10 Gadget awaiting approval  
&emsp;&emsp;    When joe presses claim on the approval task  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the approval task is "Claimed" for "sales_manager"  
&emsp;&emsp;    And the approval task is claimed by "joe"  
&emsp;&emsp;    When ann presses claim on the approval task  
&emsp;&emsp;    Then the request is rejected with "not allowed in task_status Claimed"  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: Warehouse cannot claim an approval ✅ (0.03 s)
&emsp;  Scenario: Warehouse cannot claim an approval  
&emsp;&emsp;    Given an Order of 10 Gadget awaiting approval  
&emsp;&emsp;    When wes presses claim on the approval task  
&emsp;&emsp;    Then the request is rejected with "is for the sales_manager team"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Warehouse cannot claim an approval
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    13. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    14. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    16. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    21. Constraint SysTaskOrderApproval.claim_by_team  
```
**Logic Log** in Scenario: Warehouse cannot claim an approval (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f26f10, at=15:08:12.120, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,120 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aa537f0  session: 0x109f26f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,121 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aa537f0  session: 0x109f26f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,121 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa537f0  session: 0x109f26f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,121 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26f10, at=15:08:12.121, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,121 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26f10, at=15:08:12.121, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,122 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa537f0  session: 0x109f26f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,122 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27f00, at=15:08:12.124, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,124 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 24, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10a970ad0  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,124 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 24, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10a970ad0  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,125 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 24, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10a970ad0  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,125 - logic_logger - INFO
....Order[24] {Update - Adjusting order: item_count, amount_total} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aabe030  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,125 - logic_logger - INFO
......Customer[18] {Update - Adjusting customer: balance} id: 18, name: Test 1798067292116892000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aa5d3d0  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,125 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27f00, at=15:08:12.126, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,126 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27f00, at=15:08:12.126, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,127 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aabe030  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,127 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa84380, at=15:08:12.130, user=sam, request=POST /api/Order/24/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,130 - logic_logger - INFO
..Order[24] {Update - client} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10aabe850  session: 0x10aa84380  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,130 - logic_logger - INFO
..Order[24] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aabe850  session: 0x10aa84380  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,130 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 24 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 24 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 24 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.132194, reason: Order 24 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.132194, reason: Order 24 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.132194, reason: Order 24 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.132380, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10aa84380, at=15:08:12.132, user=sam, request=POST /api/Order/24/submit)   										 - 2026-12-23 15:08:12,132 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa84380, at=15:08:12.132, user=sam, request=POST /api/Order/24/submit)   										 - 2026-12-23 15:08:12,132 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aabe850  session: 0x10aa84380  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,133 - logic_logger - INFO
....SysTaskOrderApproval[6] {AfterFlush Event} id: 6, order_id: 24, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.132194, reason: Order 24 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.132380, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10aa847c0, at=15:08:12.141, user=wes, request=POST /api/SysTaskOrderApproval/6/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,141 - logic_logger - INFO
..SysTaskOrderApproval[6] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[6] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[6] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+14 not shown)
..SysTaskOrderApproval[6] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 15:08:12.141772  (+13 not shown)
..SysTaskOrderApproval[6] {Constraint Failure (SysTaskOrderApproval.claim_by_team): Task 6 is for the sales_manager team} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 15:08:12.141772  (+13 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Holder releases the task ✅ (0.04 s)
&emsp;  Scenario: Holder releases the task  
&emsp;&emsp;    Given an Order of 10 Gadget awaiting approval  
&emsp;&emsp;    And joe presses claim on the approval task  
&emsp;&emsp;    When joe presses release on the approval task  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the approval task is "Queued" for "sales_manager"  
&emsp;&emsp;    And the approval task is claimed by nobody  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Holder releases the task
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    13. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    14. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    16. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. State Rule SysTaskOrderApproval.task_status (action: task_action)  
```
**Logic Log** in Scenario: Holder releases the task (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa848d0, at=15:08:12.149, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,149 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aabfbb0  session: 0x10aa848d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,149 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aabfbb0  session: 0x10aa848d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,149 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aabfbb0  session: 0x10aa848d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,149 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa848d0, at=15:08:12.150, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,150 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa848d0, at=15:08:12.150, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,150 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aabfbb0  session: 0x10aa848d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,150 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27f00, at=15:08:12.153, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,153 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 25, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10aa76c50  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,153 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 25, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10aa76c50  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,153 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 25, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10aa76c50  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,153 - logic_logger - INFO
....Order[25] {Update - Adjusting order: item_count, amount_total} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aabfe30  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,153 - logic_logger - INFO
......Customer[19] {Update - Adjusting customer: balance} id: 19, name: Test 1798067292145022000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10a964ad0  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,154 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27f00, at=15:08:12.154, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,154 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27f00, at=15:08:12.155, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,155 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aabfe30  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,155 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26f10, at=15:08:12.158, user=sam, request=POST /api/Order/25/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,158 - logic_logger - INFO
..Order[25] {Update - client} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10aabf110  session: 0x109f26f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,158 - logic_logger - INFO
..Order[25] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aabf110  session: 0x109f26f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,158 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 25 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 25 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 25 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.160477, reason: Order 25 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.160477, reason: Order 25 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.160477, reason: Order 25 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.160675, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f26f10, at=15:08:12.160, user=sam, request=POST /api/Order/25/submit)   										 - 2026-12-23 15:08:12,160 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26f10, at=15:08:12.161, user=sam, request=POST /api/Order/25/submit)   										 - 2026-12-23 15:08:12,161 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aabf110  session: 0x109f26f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,161 - logic_logger - INFO
....SysTaskOrderApproval[7] {AfterFlush Event} id: 7, order_id: 25, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.160477, reason: Order 25 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.160675, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f26e00, at=15:08:12.168, user=joe, request=POST /api/SysTaskOrderApproval/7/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,168 - logic_logger - INFO
..SysTaskOrderApproval[7] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[7] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[7] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[7] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.168966  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f26e00, at=15:08:12.169, user=joe, request=POST /api/SysTaskOrderApproval/7/claim)   										 - 2026-12-23 15:08:12,169 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26e00, at=15:08:12.169, user=joe, request=POST /api/SysTaskOrderApproval/7/claim)   										 - 2026-12-23 15:08:12,169 - logic_logger - INFO
..SysTaskOrderApproval[7] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.168966  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f26cf0, at=15:08:12.174, user=joe, request=POST /api/SysTaskOrderApproval/7/release) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,174 - logic_logger - INFO
..SysTaskOrderApproval[7] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[7] {State task_status: Claimed --release--> Queued} task_status:  [Claimed-->] Queued  (+15 not shown)
..SysTaskOrderApproval[7] {Formula claimed_by} task_status:  [Claimed-->] Queued, claimed_by:  [joe-->] None  (+14 not shown)
..SysTaskOrderApproval[7] {Formula claimed_on} task_status:  [Claimed-->] Queued, claimed_by:  [joe-->] None, claimed_on:  [2026-12-23 15:08:12.168966-->] None  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f26cf0, at=15:08:12.175, user=joe, request=POST /api/SysTaskOrderApproval/7/release)   										 - 2026-12-23 15:08:12,175 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26cf0, at=15:08:12.175, user=joe, request=POST /api/SysTaskOrderApproval/7/release)   										 - 2026-12-23 15:08:12,175 - logic_logger - INFO
..SysTaskOrderApproval[7] {AfterFlush Event} task_status:  [Claimed-->] Queued, claimed_by:  [joe-->] None, claimed_on:  [2026-12-23 15:08:12.168966-->] None  (+13 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only the holder can approve ✅ (0.03 s)
&emsp;  Scenario: Only the holder can approve  
&emsp;&emsp;    Given an Order of 10 Gadget awaiting approval  
&emsp;&emsp;    And joe presses claim on the approval task  
&emsp;&emsp;    When ann presses approve on the approval task  
&emsp;&emsp;    Then the request is rejected with "only the person who claimed it"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Only the holder can approve
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    13. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    14. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    16. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    21. Constraint SysTaskOrderApproval.act_by_holder  
```
**Logic Log** in Scenario: Only the holder can approve (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f26e00, at=15:08:12.187, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,187 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aa51950  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,188 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aa51950  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,188 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa51950  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,188 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26e00, at=15:08:12.188, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,188 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26e00, at=15:08:12.189, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,189 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa51950  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,189 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26470, at=15:08:12.191, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,191 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 26, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10aaa06d0  session: 0x109f26470  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,191 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 26, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10aaa06d0  session: 0x109f26470  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,192 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 26, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10aaa06d0  session: 0x109f26470  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,192 - logic_logger - INFO
....Order[26] {Update - Adjusting order: item_count, amount_total} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aabe8f0  session: 0x109f26470  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,192 - logic_logger - INFO
......Customer[20] {Update - Adjusting customer: balance} id: 20, name: Test 1798067292183884000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aa5d5d0  session: 0x109f26470  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,192 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26470, at=15:08:12.193, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,193 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26470, at=15:08:12.194, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,194 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aabe8f0  session: 0x109f26470  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,194 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26690, at=15:08:12.197, user=sam, request=POST /api/Order/26/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,197 - logic_logger - INFO
..Order[26] {Update - client} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10aabf610  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,197 - logic_logger - INFO
..Order[26] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aabf610  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,197 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 26 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 26 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 26 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.199287, reason: Order 26 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.199287, reason: Order 26 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.199287, reason: Order 26 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.199469, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f26690, at=15:08:12.199, user=sam, request=POST /api/Order/26/submit)   										 - 2026-12-23 15:08:12,199 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26690, at=15:08:12.200, user=sam, request=POST /api/Order/26/submit)   										 - 2026-12-23 15:08:12,200 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aabf610  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,200 - logic_logger - INFO
....SysTaskOrderApproval[8] {AfterFlush Event} id: 8, order_id: 26, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.199287, reason: Order 26 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.199469, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f27240, at=15:08:12.207, user=joe, request=POST /api/SysTaskOrderApproval/8/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,207 - logic_logger - INFO
..SysTaskOrderApproval[8] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[8] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[8] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[8] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.207700  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f27240, at=15:08:12.207, user=joe, request=POST /api/SysTaskOrderApproval/8/claim)   										 - 2026-12-23 15:08:12,207 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27240, at=15:08:12.208, user=joe, request=POST /api/SysTaskOrderApproval/8/claim)   										 - 2026-12-23 15:08:12,208 - logic_logger - INFO
..SysTaskOrderApproval[8] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.207700  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f27240, at=15:08:12.213, user=ann, request=POST /api/SysTaskOrderApproval/8/approve) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,213 - logic_logger - INFO
..SysTaskOrderApproval[8] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[8] {State task_status: Claimed --approve--> Approved} task_status:  [Claimed-->] Approved  (+15 not shown)
..SysTaskOrderApproval[8] {Formula decided_by} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann  (+14 not shown)
..SysTaskOrderApproval[8] {Formula decided_on} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann, decided_on:  [None-->] 2026-12-23 15:08:12.213874  (+13 not shown)
..SysTaskOrderApproval[8] {Formula decided_amount_total} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann, decided_on:  [None-->] 2026-12-23 15:08:12.213874, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
..SysTaskOrderApproval[8] {Constraint Failure (SysTaskOrderApproval.act_by_holder): Task 8: only the person who claimed it can act on it} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann, decided_on:  [None-->] 2026-12-23 15:08:12.213874, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales manager approves ✅ (0.06 s)
&emsp;  Scenario: Sales manager approves  
&emsp;&emsp;    Given an Order of 10 Gadget awaiting approval  
&emsp;&emsp;    And joe presses claim on the approval task  
&emsp;&emsp;    When joe presses approve on the approval task  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the approval task is "Approved" for "sales_manager"  
&emsp;&emsp;    And the approval task was decided by "joe" for amount 1500  
&emsp;&emsp;    And the Order status is "Ready to Ship"  
&emsp;&emsp;    And the fulfillment task is "Queued" for "warehouse"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Sales manager approves
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
  Item  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    9. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    14. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    15. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    18. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    19. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    21. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    22. RowEvent SysTaskOrderApproval._request_order_decision() name: decide_order  
  SysTaskOrderFulfillment  
    23. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    24. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    25. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    26. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    27. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    28. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    29. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: Sales manager approves (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f26cf0, at=15:08:12.221, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,221 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aabe030  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,221 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aabe030  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,221 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aabe030  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,221 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26cf0, at=15:08:12.222, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,222 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26cf0, at=15:08:12.222, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,222 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aabe030  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,222 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26be0, at=15:08:12.225, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,225 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 27, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10aa76dd0  session: 0x109f26be0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,225 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 27, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10aa76dd0  session: 0x109f26be0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,225 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 27, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10aa76dd0  session: 0x109f26be0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,226 - logic_logger - INFO
....Order[27] {Update - Adjusting order: item_count, amount_total} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa532f0  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,226 - logic_logger - INFO
......Customer[21] {Update - Adjusting customer: balance} id: 21, name: Test 1798067292217384000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10a970250  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,226 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26be0, at=15:08:12.227, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,227 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26be0, at=15:08:12.227, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,227 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa532f0  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,227 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa84af0, at=15:08:12.230, user=sam, request=POST /api/Order/27/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,230 - logic_logger - INFO
..Order[27] {Update - client} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10aa53250  session: 0x10aa84af0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,231 - logic_logger - INFO
..Order[27] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aa53250  session: 0x10aa84af0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,231 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 27 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 27 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 27 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.232908, reason: Order 27 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.232908, reason: Order 27 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.232908, reason: Order 27 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.233093, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10aa84af0, at=15:08:12.233, user=sam, request=POST /api/Order/27/submit)   										 - 2026-12-23 15:08:12,233 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa84af0, at=15:08:12.233, user=sam, request=POST /api/Order/27/submit)   										 - 2026-12-23 15:08:12,233 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aa53250  session: 0x10aa84af0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,233 - logic_logger - INFO
....SysTaskOrderApproval[9] {AfterFlush Event} id: 9, order_id: 27, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.232908, reason: Order 27 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.233093, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f26be0, at=15:08:12.242, user=joe, request=POST /api/SysTaskOrderApproval/9/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,242 - logic_logger - INFO
..SysTaskOrderApproval[9] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[9] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[9] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[9] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.242591  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f26be0, at=15:08:12.242, user=joe, request=POST /api/SysTaskOrderApproval/9/claim)   										 - 2026-12-23 15:08:12,242 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26be0, at=15:08:12.243, user=joe, request=POST /api/SysTaskOrderApproval/9/claim)   										 - 2026-12-23 15:08:12,243 - logic_logger - INFO
..SysTaskOrderApproval[9] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.242591  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f27350, at=15:08:12.248, user=joe, request=POST /api/SysTaskOrderApproval/9/approve) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,248 - logic_logger - INFO
..SysTaskOrderApproval[9] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[9] {State task_status: Claimed --approve--> Approved} task_status:  [Claimed-->] Approved  (+15 not shown)
..SysTaskOrderApproval[9] {Formula decided_by} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[9] {Formula decided_on} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 15:08:12.248944  (+13 not shown)
..SysTaskOrderApproval[9] {Formula decided_amount_total} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 15:08:12.248944, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[27] {Update - approved on approval task 9} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10aabe530  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,249 - logic_logger - INFO
....Order[27] {State order_status: Awaiting Approval --approve--> Ready to Ship} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1  row: 0x10aabe530  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,249 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a12e0  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,250 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 27 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a12e0  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,250 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 27 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a12e0  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,251 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 27 is ready to ship, created_by: joe, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a12e0  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,251 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 27 is ready to ship, created_by: joe, created_on: 2026-12-23 15:08:12.251287, decided_by: None, decided_on: None  row: 0x10a9a12e0  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,251 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27350, at=15:08:12.251, user=joe, request=POST /api/SysTaskOrderApproval/9/approve)   										 - 2026-12-23 15:08:12,251 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27350, at=15:08:12.252, user=joe, request=POST /api/SysTaskOrderApproval/9/approve)   										 - 2026-12-23 15:08:12,252 - logic_logger - INFO
..SysTaskOrderApproval[9] {AfterFlush Event} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 15:08:12.248944, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1  row: 0x10aabe530  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,252 - logic_logger - INFO
......SysTaskOrderFulfillment[3] {AfterFlush Event} id: 3, order_id: 27, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 27 is ready to ship, created_by: joe, created_on: 2026-12-23 15:08:12.251287, decided_by: None, decided_on: None  row: 0x10a9a12e0  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,252 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Reject without a reason is refused ✅ (0.04 s)
&emsp;  Scenario: Reject without a reason is refused  
&emsp;&emsp;    Given an Order of 10 Gadget awaiting approval  
&emsp;&emsp;    And joe presses claim on the approval task  
&emsp;&emsp;    When joe presses reject on the approval task  
&emsp;&emsp;    Then the request is rejected with "Reject requires a reason"  
&emsp;&emsp;    And the Order status is "Awaiting Approval"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Reject without a reason is refused
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    9. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    14. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    15. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    18. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    19. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    21. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    22. Required SysTaskOrderApproval.reject_needs_reason decision_comment  
    23. RowEvent SysTaskOrderApproval._request_order_decision() name: decide_order  
```
**Logic Log** in Scenario: Reject without a reason is refused (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f26e00, at=15:08:12.285, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,285 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10739cc30  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,285 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10739cc30  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,286 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10739cc30  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,286 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26e00, at=15:08:12.286, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,286 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26e00, at=15:08:12.287, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,287 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10739cc30  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,287 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26be0, at=15:08:12.289, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,289 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 28, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10a970450  session: 0x109f26be0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,289 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 28, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10a970450  session: 0x109f26be0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,290 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 28, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10a970450  session: 0x109f26be0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,290 - logic_logger - INFO
....Order[28] {Update - Adjusting order: item_count, amount_total} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa51a90  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,290 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test 1798067292281773000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aaa1ad0  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,290 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26be0, at=15:08:12.291, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,291 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26be0, at=15:08:12.292, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,292 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aa51a90  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,292 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f279b0, at=15:08:12.295, user=sam, request=POST /api/Order/28/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,295 - logic_logger - INFO
..Order[28] {Update - client} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10aa51810  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,295 - logic_logger - INFO
..Order[28] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aa51810  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,295 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 28 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 28 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 28 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.297492, reason: Order 28 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.297492, reason: Order 28 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.297492, reason: Order 28 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.297688, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f279b0, at=15:08:12.297, user=sam, request=POST /api/Order/28/submit)   										 - 2026-12-23 15:08:12,297 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f279b0, at=15:08:12.298, user=sam, request=POST /api/Order/28/submit)   										 - 2026-12-23 15:08:12,298 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aa51810  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,298 - logic_logger - INFO
....SysTaskOrderApproval[10] {AfterFlush Event} id: 10, order_id: 28, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.297492, reason: Order 28 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.297688, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f27df0, at=15:08:12.305, user=joe, request=POST /api/SysTaskOrderApproval/10/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,305 - logic_logger - INFO
..SysTaskOrderApproval[10] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[10] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[10] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[10] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.306306  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f27df0, at=15:08:12.306, user=joe, request=POST /api/SysTaskOrderApproval/10/claim)   										 - 2026-12-23 15:08:12,306 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27df0, at=15:08:12.306, user=joe, request=POST /api/SysTaskOrderApproval/10/claim)   										 - 2026-12-23 15:08:12,306 - logic_logger - INFO
..SysTaskOrderApproval[10] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.306306  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f27f00, at=15:08:12.312, user=joe, request=POST /api/SysTaskOrderApproval/10/reject) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,312 - logic_logger - INFO
..SysTaskOrderApproval[10] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[10] {State task_status: Claimed --reject--> Rejected} task_status:  [Claimed-->] Rejected  (+15 not shown)
..SysTaskOrderApproval[10] {Formula decided_by} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[10] {Formula decided_on} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 15:08:12.312517  (+13 not shown)
..SysTaskOrderApproval[10] {Formula decided_amount_total} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 15:08:12.312517, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
..SysTaskOrderApproval[10] {Required Failure (collected) (SysTaskOrderApproval.reject_needs_reason): Reject requires a reason: enter the Decision Comment first} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 15:08:12.312517, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[28] {Update - rejected on approval task 10} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10aabd090  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,312 - logic_logger - INFO
....Order[28] {State order_status: Awaiting Approval --reject--> Cancelled} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10aabd090  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,313 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test 1798067292281773000, balance:  [1500.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aaa1b50  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,313 - logic_logger - INFO
..SysTaskOrderApproval[10] {Constraint Failures (collected): 1} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 15:08:12.312517, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales manager rejects with a reason ✅ (0.06 s)
&emsp;  Scenario: Sales manager rejects with a reason  
&emsp;&emsp;    Given an Order of 10 Gadget awaiting approval  
&emsp;&emsp;    And joe presses claim on the approval task  
&emsp;&emsp;    And joe sets the approval task decision comment to "customer asked for too much"  
&emsp;&emsp;    When joe presses reject on the approval task  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the approval task is "Rejected" for "sales_manager"  
&emsp;&emsp;    And the Order status is "Cancelled"  
&emsp;&emsp;    And the Customer balance is 0  
&emsp;&emsp;    And the Order has no fulfillment task  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Sales manager rejects with a reason
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    9. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    14. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    15. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    18. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    19. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    21. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    22. RowEvent SysTaskOrderApproval._request_order_decision() name: decide_order  
```
**Logic Log** in Scenario: Sales manager rejects with a reason (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f26470, at=15:08:12.323, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,323 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aabe030  session: 0x109f26470  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,323 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aabe030  session: 0x109f26470  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,323 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aabe030  session: 0x109f26470  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,324 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26470, at=15:08:12.324, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,324 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26470, at=15:08:12.324, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,324 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aabe030  session: 0x109f26470  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,324 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26690, at=15:08:12.327, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,327 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 29, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x109f01fd0  session: 0x109f26690  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,327 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 29, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x109f01fd0  session: 0x109f26690  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,328 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 29, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x109f01fd0  session: 0x109f26690  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,328 - logic_logger - INFO
....Order[29] {Update - Adjusting order: item_count, amount_total} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadc9b0  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,328 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Test 1798067292319687000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10a970cd0  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,328 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26690, at=15:08:12.329, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,329 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26690, at=15:08:12.330, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,330 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadc9b0  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,330 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27130, at=15:08:12.333, user=sam, request=POST /api/Order/29/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,333 - logic_logger - INFO
..Order[29] {Update - client} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10aadd1d0  session: 0x109f27130  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,333 - logic_logger - INFO
..Order[29] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aadd1d0  session: 0x109f27130  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,334 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 29 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 29 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 29 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.335879, reason: Order 29 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.335879, reason: Order 29 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.335879, reason: Order 29 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.336075, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f27130, at=15:08:12.336, user=sam, request=POST /api/Order/29/submit)   										 - 2026-12-23 15:08:12,336 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27130, at=15:08:12.336, user=sam, request=POST /api/Order/29/submit)   										 - 2026-12-23 15:08:12,336 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aadd1d0  session: 0x109f27130  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,336 - logic_logger - INFO
....SysTaskOrderApproval[11] {AfterFlush Event} id: 11, order_id: 29, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.335879, reason: Order 29 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.336075, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f27350, at=15:08:12.345, user=joe, request=POST /api/SysTaskOrderApproval/11/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,345 - logic_logger - INFO
..SysTaskOrderApproval[11] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[11] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[11] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[11] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.346032  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f27350, at=15:08:12.346, user=joe, request=POST /api/SysTaskOrderApproval/11/claim)   										 - 2026-12-23 15:08:12,346 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27350, at=15:08:12.346, user=joe, request=POST /api/SysTaskOrderApproval/11/claim)   										 - 2026-12-23 15:08:12,346 - logic_logger - INFO
..SysTaskOrderApproval[11] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.346032  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f27020, at=15:08:12.352, user=joe, request=PATCH /api/SysTaskOrderApproval/11/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,352 - logic_logger - INFO
..SysTaskOrderApproval[11] {Update - client} decision_comment:  [None-->] customer asked for too much  (+15 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f27020, at=15:08:12.353, user=joe, request=PATCH /api/SysTaskOrderApproval/11/)   										 - 2026-12-23 15:08:12,353 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27020, at=15:08:12.353, user=joe, request=PATCH /api/SysTaskOrderApproval/11/)   										 - 2026-12-23 15:08:12,353 - logic_logger - INFO
..SysTaskOrderApproval[11] {AfterFlush Event} decision_comment:  [None-->] customer asked for too much  (+15 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f27350, at=15:08:12.360, user=joe, request=POST /api/SysTaskOrderApproval/11/reject) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,360 - logic_logger - INFO
..SysTaskOrderApproval[11] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[11] {State task_status: Claimed --reject--> Rejected} task_status:  [Claimed-->] Rejected  (+15 not shown)
..SysTaskOrderApproval[11] {Formula decided_by} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[11] {Formula decided_on} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 15:08:12.361478  (+13 not shown)
..SysTaskOrderApproval[11] {Formula decided_amount_total} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 15:08:12.361478, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[29] {Update - rejected on approval task 11} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10aabfc50  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,361 - logic_logger - INFO
....Order[29] {State order_status: Awaiting Approval --reject--> Cancelled} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10aabfc50  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,362 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Test 1798067292319687000, balance:  [1500.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aa5d950  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,362 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27350, at=15:08:12.363, user=joe, request=POST /api/SysTaskOrderApproval/11/reject)   										 - 2026-12-23 15:08:12,363 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27350, at=15:08:12.363, user=joe, request=POST /api/SysTaskOrderApproval/11/reject)   										 - 2026-12-23 15:08:12,363 - logic_logger - INFO
..SysTaskOrderApproval[11] {AfterFlush Event} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 15:08:12.361478, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10aabfc50  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,363 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Approval not decided in time is escalated ✅ (0.07 s)
&emsp;  Scenario: Approval not decided in time is escalated  
&emsp;&emsp;    Given an Order of 10 Gadget awaiting approval  
&emsp;&emsp;    And joe presses claim on the approval task  
&emsp;&emsp;    When the approval's Respond By passes and the escalation timer runs  
&emsp;&emsp;    Then the timer call succeeds  
&emsp;&emsp;    And the approval task is "Queued" for "sales_director"  
&emsp;&emsp;    And the approval task is claimed by nobody  
&emsp;&emsp;    And the approval task was escalated  
&emsp;&emsp;    And the approval task Respond By is 2 days from now  
&emsp;&emsp;    When joe presses claim on the approval task  
&emsp;&emsp;    Then the request is rejected with "is for the sales_director team"  
&emsp;&emsp;    When pat presses claim on the approval task  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    When the escalation timer runs again on the approval task  
&emsp;&emsp;    Then the timer call is refused  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Approval not decided in time is escalated
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    13. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    14. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    16. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    21. Constraint SysTaskOrderApproval.claim_by_team  
```
**Logic Log** in Scenario: Approval not decided in time is escalated (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f26cf0, at=15:08:12.380, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,380 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aabf9d0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,380 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aabf9d0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,381 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aabf9d0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,381 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26cf0, at=15:08:12.381, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,381 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26cf0, at=15:08:12.382, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,382 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aabf9d0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,382 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27f00, at=15:08:12.384, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,385 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 30, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10aa5c1d0  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,385 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 30, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10aa5c1d0  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,385 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 30, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10aa5c1d0  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,385 - logic_logger - INFO
....Order[30] {Update - Adjusting order: item_count, amount_total} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadd8b0  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,385 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: Test 1798067292376296000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aa74d50  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,386 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27f00, at=15:08:12.387, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,387 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27f00, at=15:08:12.387, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,387 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadd8b0  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,387 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26cf0, at=15:08:12.390, user=sam, request=POST /api/Order/30/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,391 - logic_logger - INFO
..Order[30] {Update - client} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10aabcc30  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,391 - logic_logger - INFO
..Order[30] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aabcc30  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,391 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 30 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 30 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 30 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.393014, reason: Order 30 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.393014, reason: Order 30 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.393014, reason: Order 30 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.393204, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f26cf0, at=15:08:12.393, user=sam, request=POST /api/Order/30/submit)   										 - 2026-12-23 15:08:12,393 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26cf0, at=15:08:12.393, user=sam, request=POST /api/Order/30/submit)   										 - 2026-12-23 15:08:12,393 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aabcc30  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,393 - logic_logger - INFO
....SysTaskOrderApproval[12] {AfterFlush Event} id: 12, order_id: 30, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.393014, reason: Order 30 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.393204, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f26690, at=15:08:12.401, user=joe, request=POST /api/SysTaskOrderApproval/12/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,401 - logic_logger - INFO
..SysTaskOrderApproval[12] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[12] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[12] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[12] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.402121  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f26690, at=15:08:12.402, user=joe, request=POST /api/SysTaskOrderApproval/12/claim)   										 - 2026-12-23 15:08:12,402 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26690, at=15:08:12.402, user=joe, request=POST /api/SysTaskOrderApproval/12/claim)   										 - 2026-12-23 15:08:12,402 - logic_logger - INFO
..SysTaskOrderApproval[12] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.402121  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f26470, at=15:08:12.411, user=timer, run=approval_escalation@2026-12-23T15:08:12) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,411 - logic_logger - INFO
..SysTaskOrderApproval[12] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[12] {State task_status: Claimed --escalate--> Queued} task_status:  [Claimed-->] Queued  (+15 not shown)
..SysTaskOrderApproval[12] {Formula assigned_role} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director  (+14 not shown)
..SysTaskOrderApproval[12] {Formula respond_by} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-23 15:07:12.408678-->] 2026-12-25 15:08:12.411724  (+13 not shown)
..SysTaskOrderApproval[12] {Formula escalated_on} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-23 15:07:12.408678-->] 2026-12-25 15:08:12.411724, escalated_on:  [None-->] 2026-12-23 15:08:12.411860  (+12 not shown)
..SysTaskOrderApproval[12] {Formula claimed_by} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, claimed_by:  [joe-->] None, respond_by:  [2026-12-23 15:07:12.408678-->] 2026-12-25 15:08:12.411724, escalated_on:  [None-->] 2026-12-23 15:08:12.411860  (+11 not shown)
..SysTaskOrderApproval[12] {Formula claimed_on} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, claimed_by:  [joe-->] None, claimed_on:  [2026-12-23 15:08:12.402121-->] None, respond_by:  [2026-12-23 15:07:12.408678-->] 2026-12-25 15:08:12.411724, escalated_on:  [None-->] 2026-12-23 15:08:12.411860  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f26470, at=15:08:12.412, user=timer, run=approval_escalation@2026-12-23T15:08:12)   										 - 2026-12-23 15:08:12,412 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26470, at=15:08:12.412, user=timer, run=approval_escalation@2026-12-23T15:08:12)   										 - 2026-12-23 15:08:12,412 - logic_logger - INFO
..SysTaskOrderApproval[12] {AfterFlush Event} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, claimed_by:  [joe-->] None, claimed_on:  [2026-12-23 15:08:12.402121-->] None, respond_by:  [2026-12-23 15:07:12.408678-->] 2026-12-25 15:08:12.411724, escalated_on:  [None-->] 2026-12-23 15:08:12.411860  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f27350, at=15:08:12.429, user=joe, request=POST /api/SysTaskOrderApproval/12/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,429 - logic_logger - INFO
..SysTaskOrderApproval[12] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[12] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[12] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[12] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.430353  (+13 not shown)
..SysTaskOrderApproval[12] {Constraint Failure (SysTaskOrderApproval.claim_by_team): Task 12 is for the sales_director team} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.430353  (+13 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: A user cannot escalate ✅ (0.03 s)
&emsp;  Scenario: A user cannot escalate  
&emsp;&emsp;    Given an Order of 10 Gadget awaiting approval  
&emsp;&emsp;    When joe sets the approval task action to "escalate"  
&emsp;&emsp;    Then the request is rejected with "escalation is done by the timer"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A user cannot escalate
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    13. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    14. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    16. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    21. Constraint SysTaskOrderApproval.escalate_by_timer  
```
**Logic Log** in Scenario: A user cannot escalate (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27350, at=15:08:12.451, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,451 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aadde50  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,451 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aadde50  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,451 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadde50  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,451 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27350, at=15:08:12.452, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,452 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27350, at=15:08:12.452, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,452 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadde50  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,452 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26690, at=15:08:12.455, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,455 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 31, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10a9673d0  session: 0x109f26690  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,455 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 31, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10a9673d0  session: 0x109f26690  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,455 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 31, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10a9673d0  session: 0x109f26690  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,455 - logic_logger - INFO
....Order[31] {Update - Adjusting order: item_count, amount_total} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aabd950  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,455 - logic_logger - INFO
......Customer[25] {Update - Adjusting customer: balance} id: 25, name: Test 1798067292446846000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aa759d0  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,456 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26690, at=15:08:12.457, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,457 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26690, at=15:08:12.457, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,457 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aabd950  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,457 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab085a0, at=15:08:12.461, user=sam, request=POST /api/Order/31/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,461 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10aabc730  session: 0x10ab085a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,461 - logic_logger - INFO
..Order[31] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aabc730  session: 0x10ab085a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,461 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 31 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 31 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 31 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.463264, reason: Order 31 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.463264, reason: Order 31 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.463264, reason: Order 31 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.463454, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ab085a0, at=15:08:12.463, user=sam, request=POST /api/Order/31/submit)   										 - 2026-12-23 15:08:12,463 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab085a0, at=15:08:12.464, user=sam, request=POST /api/Order/31/submit)   										 - 2026-12-23 15:08:12,464 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aabc730  session: 0x10ab085a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,464 - logic_logger - INFO
....SysTaskOrderApproval[13] {AfterFlush Event} id: 13, order_id: 31, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.463264, reason: Order 31 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.463454, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10ab087c0, at=15:08:12.472, user=joe, request=PATCH /api/SysTaskOrderApproval/13/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,472 - logic_logger - INFO
..SysTaskOrderApproval[13] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[13] {State task_status: Queued --escalate--> Queued}   (+16 not shown)
..SysTaskOrderApproval[13] {Formula assigned_role} assigned_role:  [sales_manager-->] sales_director  (+15 not shown)
..SysTaskOrderApproval[13] {Formula respond_by} assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-25 15:08:12.463264-->] 2026-12-25 15:08:12.473255  (+14 not shown)
..SysTaskOrderApproval[13] {Formula escalated_on} assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-25 15:08:12.463264-->] 2026-12-25 15:08:12.473255, escalated_on:  [None-->] 2026-12-23 15:08:12.473457  (+13 not shown)
..SysTaskOrderApproval[13] {Constraint Failure (SysTaskOrderApproval.escalate_by_timer): Task 13: escalation is done by the timer, when Respond By passes} assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-25 15:08:12.463264-->] 2026-12-25 15:08:12.473255, escalated_on:  [None-->] 2026-12-23 15:08:12.473457  (+13 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: A user cannot withdraw an approval task ✅ (0.03 s)
&emsp;  Scenario: A user cannot withdraw an approval task  
&emsp;&emsp;    Given an Order of 10 Gadget awaiting approval  
&emsp;&emsp;    When joe sets the approval task action to "withdraw"  
&emsp;&emsp;    Then the request is rejected with "withdrawn only by cancelling its Order"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A user cannot withdraw an approval task
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    13. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    14. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    16. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    21. Constraint SysTaskOrderApproval.withdraw_on_cancel  
```
**Logic Log** in Scenario: A user cannot withdraw an approval task (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27ce0, at=15:08:12.481, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,481 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aa532f0  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,481 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aa532f0  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,481 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa532f0  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,481 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27ce0, at=15:08:12.482, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,482 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27ce0, at=15:08:12.482, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,482 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa532f0  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,482 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab08490, at=15:08:12.485, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,485 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 32, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10ab33dd0  session: 0x10ab08490  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,485 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 32, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10ab33dd0  session: 0x10ab08490  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,486 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 32, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10ab33dd0  session: 0x10ab08490  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,486 - logic_logger - INFO
....Order[32] {Update - Adjusting order: item_count, amount_total} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadccd0  session: 0x10ab08490  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,486 - logic_logger - INFO
......Customer[26] {Update - Adjusting customer: balance} id: 26, name: Test 1798067292477024000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aa74a50  session: 0x10ab08490  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,486 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab08490, at=15:08:12.487, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,487 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab08490, at=15:08:12.487, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,487 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadccd0  session: 0x10ab08490  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,488 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab08270, at=15:08:12.491, user=sam, request=POST /api/Order/32/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,491 - logic_logger - INFO
..Order[32] {Update - client} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10aadd6d0  session: 0x10ab08270  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,491 - logic_logger - INFO
..Order[32] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aadd6d0  session: 0x10ab08270  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,491 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 32 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 32 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 32 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.493399, reason: Order 32 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.493399, reason: Order 32 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.493399, reason: Order 32 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.493583, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ab08270, at=15:08:12.493, user=sam, request=POST /api/Order/32/submit)   										 - 2026-12-23 15:08:12,493 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab08270, at=15:08:12.494, user=sam, request=POST /api/Order/32/submit)   										 - 2026-12-23 15:08:12,494 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aadd6d0  session: 0x10ab08270  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,494 - logic_logger - INFO
....SysTaskOrderApproval[14] {AfterFlush Event} id: 14, order_id: 32, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.493399, reason: Order 32 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.493583, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10ab086b0, at=15:08:12.501, user=joe, request=PATCH /api/SysTaskOrderApproval/14/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,501 - logic_logger - INFO
..SysTaskOrderApproval[14] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[14] {State task_status: Queued --withdraw--> Withdrawn} task_status:  [Queued-->] Withdrawn  (+15 not shown)
..SysTaskOrderApproval[14] {Constraint Failure (SysTaskOrderApproval.withdraw_on_cancel): Task 14 is withdrawn only by cancelling its Order} task_status:  [Queued-->] Withdrawn  (+15 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Claimed By cannot be set by hand ✅ (0.03 s)
&emsp;  Scenario: Claimed By cannot be set by hand  
&emsp;&emsp;    Given an Order of 10 Gadget awaiting approval  
&emsp;&emsp;    When ann sets the approval task claimed_by to "ann"  
&emsp;&emsp;    Then the request is rejected with "change only by its actions"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Claimed By cannot be set by hand
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    13. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    14. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    16. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Constraint SysTaskOrderApproval.holder_by_action  
```
**Logic Log** in Scenario: Claimed By cannot be set by hand (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27ce0, at=15:08:12.510, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,510 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aa51ef0  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,510 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aa51ef0  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,510 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa51ef0  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,510 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27ce0, at=15:08:12.510, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,510 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27ce0, at=15:08:12.511, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,511 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa51ef0  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,511 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f279b0, at=15:08:12.514, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,514 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 33, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10aa5fdd0  session: 0x109f279b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,514 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 33, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10aa5fdd0  session: 0x109f279b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,514 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 33, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10aa5fdd0  session: 0x109f279b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,514 - logic_logger - INFO
....Order[33] {Update - Adjusting order: item_count, amount_total} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadccd0  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,514 - logic_logger - INFO
......Customer[27] {Update - Adjusting customer: balance} id: 27, name: Test 1798067292505661000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aaa2fd0  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,515 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f279b0, at=15:08:12.515, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,515 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f279b0, at=15:08:12.516, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,516 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadccd0  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,516 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27350, at=15:08:12.519, user=sam, request=POST /api/Order/33/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,519 - logic_logger - INFO
..Order[33] {Update - client} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10aadf6b0  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,520 - logic_logger - INFO
..Order[33] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aadf6b0  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,520 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 33 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 33 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 33 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.521884, reason: Order 33 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.521884, reason: Order 33 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.521884, reason: Order 33 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.522082, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f27350, at=15:08:12.522, user=sam, request=POST /api/Order/33/submit)   										 - 2026-12-23 15:08:12,522 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27350, at=15:08:12.522, user=sam, request=POST /api/Order/33/submit)   										 - 2026-12-23 15:08:12,522 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10aadf6b0  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,522 - logic_logger - INFO
....SysTaskOrderApproval[15] {AfterFlush Event} id: 15, order_id: 33, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.521884, reason: Order 33 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.522082, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10ab08e20, at=15:08:12.530, user=ann, request=PATCH /api/SysTaskOrderApproval/15/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,530 - logic_logger - INFO
..SysTaskOrderApproval[15] {Update - client} claimed_by:  [None-->] ann  (+15 not shown)
..SysTaskOrderApproval[15] {Constraint Failure (SysTaskOrderApproval.holder_by_action): Task 15: who holds it and Respond By change only by its actions} claimed_by:  [None-->] ann  (+15 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: An approval task cannot be created directly ✅ (0.02 s)
&emsp;  Scenario: An approval task cannot be created directly  
&emsp;&emsp;    Given a new Customer with credit limit 5000  
&emsp;&emsp;    And sam creates an Order with 2 Gadget  
&emsp;&emsp;    When joe creates an approval task for the Order  
&emsp;&emsp;    Then the request is rejected with "not directly"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: An approval task cannot be created directly
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    7. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    8. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    9. Constraint SysTaskOrderApproval.created_by_rule  
    10. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    11. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    12. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    15. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    17. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
```
**Logic Log** in Scenario: An approval task cannot be created directly (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ab08160, at=15:08:12.538, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,538 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aabc9b0  session: 0x10ab08160  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,538 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aabc9b0  session: 0x10ab08160  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,538 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aabc9b0  session: 0x10ab08160  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,538 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab08160, at=15:08:12.539, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,539 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab08160, at=15:08:12.539, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,539 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aabc9b0  session: 0x10ab08160  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,539 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27350, at=15:08:12.542, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,542 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 34, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ab31550  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,542 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 34, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ab31550  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,542 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 34, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ab31550  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,542 - logic_logger - INFO
....Order[34] {Update - Adjusting order: item_count, amount_total} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadf890  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,542 - logic_logger - INFO
......Customer[28] {Update - Adjusting customer: balance} id: 28, name: Test 1798067292533937000, balance:  [0E-10-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ab33dd0  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,543 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27350, at=15:08:12.544, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,544 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27350, at=15:08:12.544, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,544 - logic_logger - INFO
....Order[34] {AfterFlush Event} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadf890  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,544 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f279b0, at=15:08:12.547, user=joe, request=POST /api/SysTaskOrderApproval/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,547 - logic_logger - INFO
..SysTaskOrderApproval[None] {Insert - client} order_id: 34  (+15 not shown)
..SysTaskOrderApproval[None] {server_defaults: task_status } order_id: 34, task_status: Queued  (+14 not shown)
..SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} order_id: 34, task_status: Queued, created_amount_total: 300.0000000000  (+13 not shown)
..SysTaskOrderApproval[None] {Formula assigned_role} order_id: 34, task_status: Queued, assigned_role: sales_manager, created_amount_total: 300.0000000000  (+12 not shown)
..SysTaskOrderApproval[None] {Formula respond_by} order_id: 34, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.548355, created_amount_total: 300.0000000000  (+11 not shown)
..SysTaskOrderApproval[None] {Formula created_by} order_id: 34, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.548355, created_by: joe, created_amount_total: 300.0000000000  (+10 not shown)
..SysTaskOrderApproval[None] {Formula created_on} order_id: 34, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.548355, created_by: joe, created_on: 2026-12-23 15:08:12.548532, created_amount_total: 300.0000000000  (+9 not shown)
..SysTaskOrderApproval[None] {Constraint Failure (SysTaskOrderApproval.created_by_rule): An approval task is created when its Order is submitted, not directly} order_id: 34, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.548355, created_by: joe, created_on: 2026-12-23 15:08:12.548532, created_amount_total: 300.0000000000  (+9 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: An Order cannot be approved directly ✅ (0.03 s)
&emsp;  Scenario: An Order cannot be approved directly  
&emsp;&emsp;    Given an Order of 10 Gadget awaiting approval  
&emsp;&emsp;    When joe sets the Order action to "approve"  
&emsp;&emsp;    Then the request is rejected with "done on its approval task"  
&emsp;&emsp;    And the Order status is "Awaiting Approval"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: An Order cannot be approved directly
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
    7. Constraint Order.decided_on_task  
  Item  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    9. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    14. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    15. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    18. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    19. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
```
**Logic Log** in Scenario: An Order cannot be approved directly (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ab089e0, at=15:08:12.555, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,555 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x109e8f6b0  session: 0x10ab089e0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,555 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x109e8f6b0  session: 0x10ab089e0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,555 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x109e8f6b0  session: 0x10ab089e0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,555 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab089e0, at=15:08:12.556, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,556 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab089e0, at=15:08:12.556, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,556 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x109e8f6b0  session: 0x10ab089e0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,556 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab08270, at=15:08:12.559, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,559 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 35, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10ab31350  session: 0x10ab08270  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,559 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 35, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10ab31350  session: 0x10ab08270  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,560 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 35, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10ab31350  session: 0x10ab08270  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,560 - logic_logger - INFO
....Order[35] {Update - Adjusting order: item_count, amount_total} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab38d70  session: 0x10ab08270  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,560 - logic_logger - INFO
......Customer[29] {Update - Adjusting customer: balance} id: 29, name: Test 1798067292551565000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ab32750  session: 0x10ab08270  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,560 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab08270, at=15:08:12.561, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,561 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab08270, at=15:08:12.561, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,561 - logic_logger - INFO
....Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab38d70  session: 0x10ab08270  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,561 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab08d10, at=15:08:12.565, user=sam, request=POST /api/Order/35/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,565 - logic_logger - INFO
..Order[35] {Update - client} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10ab38050  session: 0x10ab08d10  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,565 - logic_logger - INFO
..Order[35] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ab38050  session: 0x10ab08d10  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,565 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 35 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 35 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 35 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.567362, reason: Order 35 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.567362, reason: Order 35 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.567362, reason: Order 35 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.567546, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ab08d10, at=15:08:12.567, user=sam, request=POST /api/Order/35/submit)   										 - 2026-12-23 15:08:12,567 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab08d10, at=15:08:12.568, user=sam, request=POST /api/Order/35/submit)   										 - 2026-12-23 15:08:12,568 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ab38050  session: 0x10ab08d10  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,568 - logic_logger - INFO
....SysTaskOrderApproval[16] {AfterFlush Event} id: 16, order_id: 35, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.567362, reason: Order 35 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.567546, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10ab085a0, at=15:08:12.573, user=joe, request=PATCH /api/Order/35/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,573 - logic_logger - INFO
..Order[35] {Update - client} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10ab38410  session: 0x10ab085a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,573 - logic_logger - INFO
..Order[35] {State order_status: Awaiting Approval --approve--> Ready to Ship} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1  row: 0x10ab38410  session: 0x10ab085a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,573 - logic_logger - INFO
..Order[35] {Constraint Failure (Order.decided_on_task): Order 35: Approve and Reject are done on its approval task, by a sales manager} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1  row: 0x10ab38410  session: 0x10ab085a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,573 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Order Fulfillment  

&nbsp;
&nbsp;

#### Scenario: A new Order is Started ✅ (0.02 s)
&emsp;  Scenario: A new Order is Started  
&emsp;&emsp;    Given a new Customer with credit limit 2000  
&emsp;&emsp;    When sam creates an Order with 2 Gadget  
&emsp;&emsp;    Then the Order status is "Started"  
&emsp;&emsp;    And the Order has no fulfillment task  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A new Order is Started
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: A new Order is Started (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f26e00, at=15:08:12.583, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,583 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aadc190  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,583 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aadc190  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,583 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadc190  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,583 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26e00, at=15:08:12.584, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,584 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26e00, at=15:08:12.584, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,584 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadc190  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,584 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27350, at=15:08:12.587, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,587 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 36, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x109de6b50  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,587 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 36, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x109de6b50  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,587 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 36, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x109de6b50  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,587 - logic_logger - INFO
....Order[36] {Update - Adjusting order: item_count, amount_total} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadda90  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,587 - logic_logger - INFO
......Customer[30] {Update - Adjusting customer: balance} id: 30, name: Test 1798067292579073000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a973ad0  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,588 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27350, at=15:08:12.589, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,589 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27350, at=15:08:12.589, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,589 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadda90  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,589 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submit without an Item is rejected ✅ (0.02 s)
&emsp;  Scenario: Submit without an Item is rejected  
&emsp;&emsp;    Given a new Customer with credit limit 2000  
&emsp;&emsp;    And sam creates an empty Order  
&emsp;&emsp;    When sam presses submit on the Order  
&emsp;&emsp;    Then the request is rejected with "has no Items"  
&emsp;&emsp;    And the Order status is "Started"  
&emsp;&emsp;    And the Order item_count is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submit without an Item is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. State Rule Order.order_status (action: order_action)  
    4. Constraint Order.submit_needs_items  
```
**Logic Log** in Scenario: Submit without an Item is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ab09040, at=15:08:12.600, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,600 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aadde50  session: 0x10ab09040  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,600 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aadde50  session: 0x10ab09040  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,601 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadde50  session: 0x10ab09040  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,601 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab09040, at=15:08:12.601, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,601 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab09040, at=15:08:12.601, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,601 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadde50  session: 0x10ab09040  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,601 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab085a0, at=15:08:12.605, user=sam, request=POST /api/Order/37/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,605 - logic_logger - INFO
..Order[37] {Update - client} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status: Started, item_count: 0  row: 0x10ab3a210  session: 0x10ab085a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,605 - logic_logger - INFO
..Order[37] {State order_status: Started --submit--> Ready to Ship} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status:  [Started-->] Ready to Ship, item_count: 0  row: 0x10ab3a210  session: 0x10ab085a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,605 - logic_logger - INFO
..Order[37] {Constraint Failure (Order.submit_needs_items): Order 37 has no Items: add one before Submit} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status:  [Started-->] Ready to Ship, item_count: 0  row: 0x10ab3a210  session: 0x10ab085a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,605 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submitting an Order of exactly 1,000 needs no approval ✅ (0.03 s)
&emsp;  Scenario: Submitting an Order of exactly 1,000 needs no approval  
&emsp;&emsp;    Given a new Customer with credit limit 2000  
&emsp;&emsp;    And sam creates an Order with 5 Egyptian Cotton Sheets  
&emsp;&emsp;    When sam presses submit on the Order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Order status is "Ready to Ship"  
&emsp;&emsp;    And the Order has no approval task  
&emsp;&emsp;    And the fulfillment task is "Queued" for "warehouse"  
&emsp;&emsp;    And the fulfillment task was created by "sam"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submitting an Order of exactly 1,000 needs no approval
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    9. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    10. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
```
**Logic Log** in Scenario: Submitting an Order of exactly 1,000 needs no approval (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f26690, at=15:08:12.617, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,617 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x109ed9770  session: 0x109f26690  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,617 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x109ed9770  session: 0x109f26690  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,617 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x109ed9770  session: 0x109f26690  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,617 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26690, at=15:08:12.617, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,617 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26690, at=15:08:12.618, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,618 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x109ed9770  session: 0x109f26690  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,618 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26e00, at=15:08:12.620, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,620 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 38, product_id: 6, quantity: 5, amount: None, unit_price: None  row: 0x10a9713d0  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,621 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 38, product_id: 6, quantity: 5, amount: None, unit_price: 200.0000000000  row: 0x10a9713d0  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,621 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 38, product_id: 6, quantity: 5, amount: 1000.0000000000, unit_price: 200.0000000000  row: 0x10a9713d0  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,621 - logic_logger - INFO
....Order[38] {Update - Adjusting order: item_count, amount_total} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadde50  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,621 - logic_logger - INFO
......Customer[32] {Update - Adjusting customer: balance} id: 32, name: Test 1798067292612395000, balance:  [0E-10-->] 1000.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aaa0f50  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,621 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26e00, at=15:08:12.622, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,622 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26e00, at=15:08:12.623, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,623 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aadde50  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,623 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26cf0, at=15:08:12.626, user=sam, request=POST /api/Order/38/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,626 - logic_logger - INFO
..Order[38] {Update - client} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status: Started, item_count: 1  row: 0x10aadead0  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,626 - logic_logger - INFO
..Order[38] {State order_status: Started --submit--> Ready to Ship} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10aadead0  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,626 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,627 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 38 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,627 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 38 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,628 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 38 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,628 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 38 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.628346, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,628 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26cf0, at=15:08:12.628, user=sam, request=POST /api/Order/38/submit)   										 - 2026-12-23 15:08:12,628 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26cf0, at=15:08:12.628, user=sam, request=POST /api/Order/38/submit)   										 - 2026-12-23 15:08:12,628 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10aadead0  session: 0x109f26cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,628 - logic_logger - INFO
....SysTaskOrderFulfillment[4] {AfterFlush Event} id: 4, order_id: 38, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 38 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.628346, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,628 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Warehouse ships an Order ✅ (0.05 s)
&emsp;  Scenario: Warehouse ships an Order  
&emsp;&emsp;    Given an Order of 2 Gadget ready to ship  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    And the fulfillment task is claimed by "wes"  
&emsp;&emsp;    When wes presses ship on the fulfillment task  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the fulfillment task is "Shipped" for "warehouse"  
&emsp;&emsp;    And the fulfillment task was decided by "wes"  
&emsp;&emsp;    And the Order status is "Shipped"  
&emsp;&emsp;    And the Order date_shipped is today  
&emsp;&emsp;    And the Customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Warehouse ships an Order
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    9. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    10. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    17. RowEvent SysTaskOrderFulfillment._request_order_ship() name: ship_order  
```
**Logic Log** in Scenario: Warehouse ships an Order (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27020, at=15:08:12.644, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,644 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aadf9d0  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,644 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aadf9d0  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,644 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadf9d0  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,644 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27020, at=15:08:12.645, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,645 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27020, at=15:08:12.645, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,645 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadf9d0  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,645 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26be0, at=15:08:12.648, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,648 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 39, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x109ef4150  session: 0x109f26be0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,648 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 39, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x109ef4150  session: 0x109f26be0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,648 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 39, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x109ef4150  session: 0x109f26be0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,648 - logic_logger - INFO
....Order[39] {Update - Adjusting order: item_count, amount_total} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab38cd0  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,648 - logic_logger - INFO
......Customer[33] {Update - Adjusting customer: balance} id: 33, name: Test 1798067292640213000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aaf39d0  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,649 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26be0, at=15:08:12.650, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,650 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26be0, at=15:08:12.650, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,650 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab38cd0  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,650 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27130, at=15:08:12.654, user=sam, request=POST /api/Order/39/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,654 - logic_logger - INFO
..Order[39] {Update - client} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10aadf6b0  session: 0x109f27130  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,654 - logic_logger - INFO
..Order[39] {State order_status: Started --submit--> Ready to Ship} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10aadf6b0  session: 0x109f27130  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,654 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a28e0  session: 0x109f27130  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,655 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a28e0  session: 0x109f27130  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,655 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a28e0  session: 0x109f27130  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,656 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a28e0  session: 0x109f27130  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,656 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.656154, decided_by: None, decided_on: None  row: 0x10a9a28e0  session: 0x109f27130  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,656 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27130, at=15:08:12.656, user=sam, request=POST /api/Order/39/submit)   										 - 2026-12-23 15:08:12,656 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27130, at=15:08:12.656, user=sam, request=POST /api/Order/39/submit)   										 - 2026-12-23 15:08:12,656 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10aadf6b0  session: 0x109f27130  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,656 - logic_logger - INFO
....SysTaskOrderFulfillment[5] {AfterFlush Event} id: 5, order_id: 39, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.656154, decided_by: None, decided_on: None  row: 0x10a9a28e0  session: 0x109f27130  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,656 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27240, at=15:08:12.663, user=wes, request=POST /api/SysTaskOrderFulfillment/5/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,663 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Update - client} id: 5, order_id: 39, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.656154, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,663 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {State task_status: Queued --claim--> Claimed} id: 5, order_id: 39, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.656154, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,664 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Formula claimed_by} id: 5, order_id: 39, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.656154, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,664 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Formula claimed_on} id: 5, order_id: 39, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 15:08:12.664343, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.656154, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,664 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27240, at=15:08:12.664, user=wes, request=POST /api/SysTaskOrderFulfillment/5/claim)   										 - 2026-12-23 15:08:12,664 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27240, at=15:08:12.664, user=wes, request=POST /api/SysTaskOrderFulfillment/5/claim)   										 - 2026-12-23 15:08:12,664 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {AfterFlush Event} id: 5, order_id: 39, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 15:08:12.664343, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.656154, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,664 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26be0, at=15:08:12.672, user=wes, request=POST /api/SysTaskOrderFulfillment/5/ship) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,672 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Update - client} id: 5, order_id: 39, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.664343, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.656154, decided_by: None, decided_on: None  row: 0x10a9a2ba0  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,672 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {State task_status: Claimed --ship--> Shipped} id: 5, order_id: 39, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.664343, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.656154, decided_by: None, decided_on: None  row: 0x10a9a2ba0  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,672 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Formula decided_by} id: 5, order_id: 39, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.664343, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.656154, decided_by:  [None-->] wes, decided_on: None  row: 0x10a9a2ba0  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,672 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Formula decided_on} id: 5, order_id: 39, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.664343, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.656154, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-23 15:08:12.672667  row: 0x10a9a2ba0  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,672 - logic_logger - INFO
....Order[39] {Update - shipped on fulfillment task 5} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x109bdbb10  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,673 - logic_logger - INFO
....Order[39] {State order_status: Ready to Ship --ship--> Shipped} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x109bdbb10  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,673 - logic_logger - INFO
....Order[39] {Formula date_shipped} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped:  [None-->] 2026-12-23, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x109bdbb10  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,673 - logic_logger - INFO
......Customer[33] {Update - Adjusting customer: balance} id: 33, name: Test 1798067292640213000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aa5d950  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,673 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26be0, at=15:08:12.674, user=wes, request=POST /api/SysTaskOrderFulfillment/5/ship)   										 - 2026-12-23 15:08:12,674 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26be0, at=15:08:12.675, user=wes, request=POST /api/SysTaskOrderFulfillment/5/ship)   										 - 2026-12-23 15:08:12,675 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {AfterFlush Event} id: 5, order_id: 39, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.664343, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.656154, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-23 15:08:12.672667  row: 0x10a9a2ba0  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,675 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped:  [None-->] 2026-12-23, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x109bdbb10  session: 0x109f26be0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,675 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Warehouse releases a claimed task ✅ (0.04 s)
&emsp;  Scenario: Warehouse releases a claimed task  
&emsp;&emsp;    Given an Order of 2 Gadget ready to ship  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    When wes presses release on the fulfillment task  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the fulfillment task is "Queued" for "warehouse"  
&emsp;&emsp;    And the fulfillment task is claimed by nobody  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Warehouse releases a claimed task
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    9. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    10. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
```
**Logic Log** in Scenario: Warehouse releases a claimed task (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f26cf0, at=15:08:12.694, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,694 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aadfd90  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,694 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aadfd90  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,694 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadfd90  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,694 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26cf0, at=15:08:12.695, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,695 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26cf0, at=15:08:12.695, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,695 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadfd90  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,695 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26470, at=15:08:12.698, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,698 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 40, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10aa75250  session: 0x109f26470  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,698 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 40, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10aa75250  session: 0x109f26470  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,699 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 40, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10aa75250  session: 0x109f26470  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,699 - logic_logger - INFO
....Order[40] {Update - Adjusting order: item_count, amount_total} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab25270  session: 0x109f26470  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,699 - logic_logger - INFO
......Customer[34] {Update - Adjusting customer: balance} id: 34, name: Test 1798067292690343000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aa75a50  session: 0x109f26470  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,699 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26470, at=15:08:12.700, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,700 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26470, at=15:08:12.700, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,700 - logic_logger - INFO
....Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab25270  session: 0x109f26470  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,700 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26e00, at=15:08:12.704, user=sam, request=POST /api/Order/40/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,704 - logic_logger - INFO
..Order[40] {Update - client} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10ab258b0  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,704 - logic_logger - INFO
..Order[40] {State order_status: Started --submit--> Ready to Ship} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ab258b0  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,704 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2990  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,705 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2990  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,705 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2990  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,705 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2990  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,705 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.705923, decided_by: None, decided_on: None  row: 0x10a9a2990  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,705 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26e00, at=15:08:12.706, user=sam, request=POST /api/Order/40/submit)   										 - 2026-12-23 15:08:12,706 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26e00, at=15:08:12.706, user=sam, request=POST /api/Order/40/submit)   										 - 2026-12-23 15:08:12,706 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ab258b0  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,706 - logic_logger - INFO
....SysTaskOrderFulfillment[6] {AfterFlush Event} id: 6, order_id: 40, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.705923, decided_by: None, decided_on: None  row: 0x10a9a2990  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,706 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26690, at=15:08:12.713, user=wes, request=POST /api/SysTaskOrderFulfillment/6/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,713 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Update - client} id: 6, order_id: 40, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.705923, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,713 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {State task_status: Queued --claim--> Claimed} id: 6, order_id: 40, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.705923, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,714 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Formula claimed_by} id: 6, order_id: 40, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.705923, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,714 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Formula claimed_on} id: 6, order_id: 40, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 15:08:12.714164, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.705923, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,714 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26690, at=15:08:12.714, user=wes, request=POST /api/SysTaskOrderFulfillment/6/claim)   										 - 2026-12-23 15:08:12,714 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26690, at=15:08:12.714, user=wes, request=POST /api/SysTaskOrderFulfillment/6/claim)   										 - 2026-12-23 15:08:12,714 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {AfterFlush Event} id: 6, order_id: 40, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 15:08:12.714164, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.705923, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x109f26690  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,714 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27ce0, at=15:08:12.719, user=wes, request=POST /api/SysTaskOrderFulfillment/6/release) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,719 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Update - client} id: 6, order_id: 40, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.714164, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.705923, decided_by: None, decided_on: None  row: 0x10a9a2990  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,719 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {State task_status: Claimed --release--> Queued} id: 6, order_id: 40, task_status:  [Claimed-->] Queued, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.714164, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.705923, decided_by: None, decided_on: None  row: 0x10a9a2990  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,719 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Formula claimed_by} id: 6, order_id: 40, task_status:  [Claimed-->] Queued, assigned_role: warehouse, claimed_by:  [wes-->] None, claimed_on: 2026-12-23 15:08:12.714164, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.705923, decided_by: None, decided_on: None  row: 0x10a9a2990  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,719 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Formula claimed_on} id: 6, order_id: 40, task_status:  [Claimed-->] Queued, assigned_role: warehouse, claimed_by:  [wes-->] None, claimed_on:  [2026-12-23 15:08:12.714164-->] None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.705923, decided_by: None, decided_on: None  row: 0x10a9a2990  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,719 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27ce0, at=15:08:12.720, user=wes, request=POST /api/SysTaskOrderFulfillment/6/release)   										 - 2026-12-23 15:08:12,720 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27ce0, at=15:08:12.720, user=wes, request=POST /api/SysTaskOrderFulfillment/6/release)   										 - 2026-12-23 15:08:12,720 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {AfterFlush Event} id: 6, order_id: 40, task_status:  [Claimed-->] Queued, assigned_role: warehouse, claimed_by:  [wes-->] None, claimed_on:  [2026-12-23 15:08:12.714164-->] None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.705923, decided_by: None, decided_on: None  row: 0x10a9a2990  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,720 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales cannot claim a warehouse task ✅ (0.03 s)
&emsp;  Scenario: Sales cannot claim a warehouse task  
&emsp;&emsp;    Given an Order of 2 Gadget ready to ship  
&emsp;&emsp;    When sam presses claim on the fulfillment task  
&emsp;&emsp;    Then the request is rejected with "is for the warehouse team"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Sales cannot claim a warehouse task
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    9. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    10. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    12. Constraint SysTaskOrderFulfillment.claim_by_team  
  [...]  
    13. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    15. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
```
**Logic Log** in Scenario: Sales cannot claim a warehouse task (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27020, at=15:08:12.731, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,731 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aadf890  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,731 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aadf890  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,731 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadf890  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,732 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27020, at=15:08:12.732, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,732 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27020, at=15:08:12.732, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,732 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadf890  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,732 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27240, at=15:08:12.735, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,735 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 41, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10aa5f150  session: 0x109f27240  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,735 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 41, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10aa5f150  session: 0x109f27240  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,736 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 41, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10aa5f150  session: 0x109f27240  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,736 - logic_logger - INFO
....Order[41] {Update - Adjusting order: item_count, amount_total} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab24af0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,736 - logic_logger - INFO
......Customer[35] {Update - Adjusting customer: balance} id: 35, name: Test 1798067292727680000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ab30dd0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,736 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27240, at=15:08:12.737, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,737 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27240, at=15:08:12.737, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,737 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab24af0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,737 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab085a0, at=15:08:12.741, user=sam, request=POST /api/Order/41/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,741 - logic_logger - INFO
..Order[41] {Update - client} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10aabf6b0  session: 0x10ab085a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,741 - logic_logger - INFO
..Order[41] {State order_status: Started --submit--> Ready to Ship} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10aabf6b0  session: 0x10ab085a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,741 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x10ab085a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,742 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x10ab085a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,742 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x10ab085a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,743 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x10ab085a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,743 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.743246, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x10ab085a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,743 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab085a0, at=15:08:12.743, user=sam, request=POST /api/Order/41/submit)   										 - 2026-12-23 15:08:12,743 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab085a0, at=15:08:12.743, user=sam, request=POST /api/Order/41/submit)   										 - 2026-12-23 15:08:12,743 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10aabf6b0  session: 0x10ab085a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,743 - logic_logger - INFO
....SysTaskOrderFulfillment[7] {AfterFlush Event} id: 7, order_id: 41, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.743246, decided_by: None, decided_on: None  row: 0x10a9a2af0  session: 0x10ab085a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,743 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27240, at=15:08:12.750, user=sam, request=POST /api/SysTaskOrderFulfillment/7/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,750 - logic_logger - INFO
..SysTaskOrderFulfillment[7] {Update - client} id: 7, order_id: 41, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.743246, decided_by: None, decided_on: None  row: 0x10a9a26d0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,750 - logic_logger - INFO
..SysTaskOrderFulfillment[7] {State task_status: Queued --claim--> Claimed} id: 7, order_id: 41, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.743246, decided_by: None, decided_on: None  row: 0x10a9a26d0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,750 - logic_logger - INFO
..SysTaskOrderFulfillment[7] {Formula claimed_by} id: 7, order_id: 41, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] sam, claimed_on: None, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.743246, decided_by: None, decided_on: None  row: 0x10a9a26d0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,751 - logic_logger - INFO
..SysTaskOrderFulfillment[7] {Formula claimed_on} id: 7, order_id: 41, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] sam, claimed_on:  [None-->] 2026-12-23 15:08:12.751089, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.743246, decided_by: None, decided_on: None  row: 0x10a9a26d0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,751 - logic_logger - INFO
..SysTaskOrderFulfillment[7] {Constraint Failure (SysTaskOrderFulfillment.claim_by_team): Task 7 is for the warehouse team} id: 7, order_id: 41, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] sam, claimed_on:  [None-->] 2026-12-23 15:08:12.751089, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.743246, decided_by: None, decided_on: None  row: 0x10a9a26d0  session: 0x109f27240  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,751 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only the holder can ship ✅ (0.04 s)
&emsp;  Scenario: Only the holder can ship  
&emsp;&emsp;    Given an Order of 2 Gadget ready to ship  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    When kim presses ship on the fulfillment task  
&emsp;&emsp;    Then the request is rejected with "only the person who claimed it"  
&emsp;&emsp;    And the Order status is "Ready to Ship"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Only the holder can ship
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    9. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    10. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    17. Constraint SysTaskOrderFulfillment.act_by_holder  
```
**Logic Log** in Scenario: Only the holder can ship (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f279b0, at=15:08:12.758, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,758 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aa519f0  session: 0x109f279b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,758 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aa519f0  session: 0x109f279b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,758 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa519f0  session: 0x109f279b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,758 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f279b0, at=15:08:12.759, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,759 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f279b0, at=15:08:12.759, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,759 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aa519f0  session: 0x109f279b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,759 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26e00, at=15:08:12.762, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,762 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 42, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x109de6350  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,762 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 42, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x109de6350  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,762 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 42, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x109de6350  session: 0x109f26e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,762 - logic_logger - INFO
....Order[42] {Update - Adjusting order: item_count, amount_total} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab25450  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,762 - logic_logger - INFO
......Customer[36] {Update - Adjusting customer: balance} id: 36, name: Test 1798067292754255000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aa77cd0  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,763 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26e00, at=15:08:12.764, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,764 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26e00, at=15:08:12.764, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,764 - logic_logger - INFO
....Order[42] {AfterFlush Event} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab25450  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,764 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab08f30, at=15:08:12.767, user=sam, request=POST /api/Order/42/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,767 - logic_logger - INFO
..Order[42] {Update - client} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10ab25770  session: 0x10ab08f30  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,767 - logic_logger - INFO
..Order[42] {State order_status: Started --submit--> Ready to Ship} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ab25770  session: 0x10ab08f30  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,768 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2db0  session: 0x10ab08f30  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,769 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2db0  session: 0x10ab08f30  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,769 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2db0  session: 0x10ab08f30  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,769 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2db0  session: 0x10ab08f30  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,769 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.769665, decided_by: None, decided_on: None  row: 0x10a9a2db0  session: 0x10ab08f30  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,769 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab08f30, at=15:08:12.769, user=sam, request=POST /api/Order/42/submit)   										 - 2026-12-23 15:08:12,769 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab08f30, at=15:08:12.770, user=sam, request=POST /api/Order/42/submit)   										 - 2026-12-23 15:08:12,770 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ab25770  session: 0x10ab08f30  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,770 - logic_logger - INFO
....SysTaskOrderFulfillment[8] {AfterFlush Event} id: 8, order_id: 42, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.769665, decided_by: None, decided_on: None  row: 0x10a9a2db0  session: 0x10ab08f30  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,770 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26e00, at=15:08:12.777, user=wes, request=POST /api/SysTaskOrderFulfillment/8/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,777 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Update - client} id: 8, order_id: 42, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.769665, decided_by: None, decided_on: None  row: 0x10a9a2780  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,777 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {State task_status: Queued --claim--> Claimed} id: 8, order_id: 42, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.769665, decided_by: None, decided_on: None  row: 0x10a9a2780  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,777 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Formula claimed_by} id: 8, order_id: 42, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.769665, decided_by: None, decided_on: None  row: 0x10a9a2780  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,777 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Formula claimed_on} id: 8, order_id: 42, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 15:08:12.777864, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.769665, decided_by: None, decided_on: None  row: 0x10a9a2780  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,777 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26e00, at=15:08:12.778, user=wes, request=POST /api/SysTaskOrderFulfillment/8/claim)   										 - 2026-12-23 15:08:12,778 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26e00, at=15:08:12.778, user=wes, request=POST /api/SysTaskOrderFulfillment/8/claim)   										 - 2026-12-23 15:08:12,778 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {AfterFlush Event} id: 8, order_id: 42, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 15:08:12.777864, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.769665, decided_by: None, decided_on: None  row: 0x10a9a2780  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,778 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f279b0, at=15:08:12.784, user=kim, request=POST /api/SysTaskOrderFulfillment/8/ship) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,784 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Update - client} id: 8, order_id: 42, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.777864, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.769665, decided_by: None, decided_on: None  row: 0x10a9a2d00  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,784 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {State task_status: Claimed --ship--> Shipped} id: 8, order_id: 42, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.777864, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.769665, decided_by: None, decided_on: None  row: 0x10a9a2d00  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,784 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Formula decided_by} id: 8, order_id: 42, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.777864, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.769665, decided_by:  [None-->] kim, decided_on: None  row: 0x10a9a2d00  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,784 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Formula decided_on} id: 8, order_id: 42, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.777864, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.769665, decided_by:  [None-->] kim, decided_on:  [None-->] 2026-12-23 15:08:12.784954  row: 0x10a9a2d00  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,784 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Constraint Failure (SysTaskOrderFulfillment.act_by_holder): Task 8: only the person who claimed it can act on it} id: 8, order_id: 42, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.777864, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.769665, decided_by:  [None-->] kim, decided_on:  [None-->] 2026-12-23 15:08:12.784954  row: 0x10a9a2d00  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,785 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: An Order cannot be shipped directly ✅ (0.03 s)
&emsp;  Scenario: An Order cannot be shipped directly  
&emsp;&emsp;    Given an Order of 2 Gadget ready to ship  
&emsp;&emsp;    When sam sets the Order action to "ship"  
&emsp;&emsp;    Then the request is rejected with "done on its fulfillment task"  
&emsp;&emsp;    And the Order status is "Ready to Ship"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: An Order cannot be shipped directly
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    6. State Rule Order.order_status (action: order_action)  
    7. Constraint Order.ship_on_task  
  Item  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    9. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    10. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    11. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    13. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    15. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
```
**Logic Log** in Scenario: An Order cannot be shipped directly (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27020, at=15:08:12.794, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,794 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aabd090  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,794 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aabd090  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,794 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aabd090  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,794 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27020, at=15:08:12.795, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,795 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27020, at=15:08:12.795, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,795 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aabd090  session: 0x109f27020  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,795 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab08f30, at=15:08:12.798, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,798 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 43, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10aaa1d50  session: 0x10ab08f30  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,798 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 43, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10aaa1d50  session: 0x10ab08f30  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,799 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 43, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10aaa1d50  session: 0x10ab08f30  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,799 - logic_logger - INFO
....Order[43] {Update - Adjusting order: item_count, amount_total} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab25950  session: 0x10ab08f30  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,799 - logic_logger - INFO
......Customer[37] {Update - Adjusting customer: balance} id: 37, name: Test 1798067292790097000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aa76950  session: 0x10ab08f30  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,799 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab08f30, at=15:08:12.800, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,800 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab08f30, at=15:08:12.801, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,801 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab25950  session: 0x10ab08f30  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,801 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab099d0, at=15:08:12.804, user=sam, request=POST /api/Order/43/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,804 - logic_logger - INFO
..Order[43] {Update - client} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10ab25590  session: 0x10ab099d0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,804 - logic_logger - INFO
..Order[43] {State order_status: Started --submit--> Ready to Ship} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ab25590  session: 0x10ab099d0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,804 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x10ab099d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,805 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x10ab099d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,805 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x10ab099d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,806 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x10ab099d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,806 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.806414, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x10ab099d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,806 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab099d0, at=15:08:12.806, user=sam, request=POST /api/Order/43/submit)   										 - 2026-12-23 15:08:12,806 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab099d0, at=15:08:12.806, user=sam, request=POST /api/Order/43/submit)   										 - 2026-12-23 15:08:12,807 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ab25590  session: 0x10ab099d0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,807 - logic_logger - INFO
....SysTaskOrderFulfillment[9] {AfterFlush Event} id: 9, order_id: 43, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.806414, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x10ab099d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,807 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab09260, at=15:08:12.812, user=sam, request=PATCH /api/Order/43/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,812 - logic_logger - INFO
..Order[43] {Update - client} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10ab26990  session: 0x10ab09260  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,812 - logic_logger - INFO
..Order[43] {State order_status: Ready to Ship --ship--> Shipped} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10ab26990  session: 0x10ab09260  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,812 - logic_logger - INFO
..Order[43] {Formula date_shipped} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped:  [None-->] 2026-12-23, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10ab26990  session: 0x10ab09260  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,812 - logic_logger - INFO
....Customer[37] {Update - Adjusting customer: balance} id: 37, name: Test 1798067292790097000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aa5db50  session: 0x10ab09260  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,813 - logic_logger - INFO
..Order[43] {Constraint Failure (Order.ship_on_task): Order 43: Ship is done on its fulfillment task, by the warehouse} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped:  [None-->] 2026-12-23, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10ab26990  session: 0x10ab09260  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,813 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: date_shipped cannot be set by hand ✅ (0.02 s)
&emsp;  Scenario: date_shipped cannot be set by hand  
&emsp;&emsp;    Given a new Customer with credit limit 2000  
&emsp;&emsp;    And sam creates an Order with 2 Gadget  
&emsp;&emsp;    When sam sets the Order date_shipped to "2026-12-01"  
&emsp;&emsp;    Then the request is rejected with "date_shipped is set only by Ship"  
&emsp;&emsp;    And the Customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: date_shipped cannot be set by hand
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. Constraint Order.date_shipped_by_ship  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: date_shipped cannot be set by hand (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f26cf0, at=15:08:12.822, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,822 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aadd450  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,822 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aadd450  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,823 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadd450  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,823 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f26cf0, at=15:08:12.823, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,823 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f26cf0, at=15:08:12.824, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,824 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadd450  session: 0x109f26cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,824 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f279b0, at=15:08:12.826, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,826 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 44, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10aa5d0d0  session: 0x109f279b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,827 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 44, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10aa5d0d0  session: 0x109f279b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,827 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 44, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10aa5d0d0  session: 0x109f279b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,827 - logic_logger - INFO
....Order[44] {Update - Adjusting order: item_count, amount_total} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab263f0  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,827 - logic_logger - INFO
......Customer[38] {Update - Adjusting customer: balance} id: 38, name: Test 1798067292818470000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ab301d0  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,828 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f279b0, at=15:08:12.828, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,828 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f279b0, at=15:08:12.829, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,829 - logic_logger - INFO
....Order[44] {AfterFlush Event} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab263f0  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,829 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f26e00, at=15:08:12.833, user=sam, request=PATCH /api/Order/44/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,833 - logic_logger - INFO
..Order[44] {Update - client} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10ab26e90  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,833 - logic_logger - INFO
....Customer[38] {Update - Adjusting customer: balance} id: 38, name: Test 1798067292818470000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a967ed0  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,833 - logic_logger - INFO
..Order[44] {Constraint Failure (Order.date_shipped_by_ship): Order 44: date_shipped is set only by Ship} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10ab26e90  session: 0x109f26e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,834 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: The status cannot be set directly ✅ (0.03 s)
&emsp;  Scenario: The status cannot be set directly  
&emsp;&emsp;    Given a new Customer with credit limit 2000  
&emsp;&emsp;    And sam creates an Order with 2 Gadget  
&emsp;&emsp;    When sam sets the Order status to "Shipped"  
&emsp;&emsp;    Then the request is rejected with "cannot change from Started to Shipped"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: The status cannot be set directly
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: The status cannot be set directly (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ab08e20, at=15:08:12.843, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,843 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ab27ed0  session: 0x10ab08e20  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,843 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ab27ed0  session: 0x10ab08e20  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,843 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ab27ed0  session: 0x10ab08e20  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,843 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab08e20, at=15:08:12.844, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,844 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab08e20, at=15:08:12.844, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,844 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ab27ed0  session: 0x10ab08e20  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,844 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab08270, at=15:08:12.850, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,850 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 45, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a9724d0  session: 0x10ab08270  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,850 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 45, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a9724d0  session: 0x10ab08270  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,852 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 45, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a9724d0  session: 0x10ab08270  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,852 - logic_logger - INFO
....Order[45] {Update - Adjusting order: item_count, amount_total} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x109fa4370  session: 0x10ab08270  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,852 - logic_logger - INFO
......Customer[39] {Update - Adjusting customer: balance} id: 39, name: Test 1798067292839029000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ab33f50  session: 0x10ab08270  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,853 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab08270, at=15:08:12.854, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,854 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab08270, at=15:08:12.855, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,855 - logic_logger - INFO
....Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x109fa4370  session: 0x10ab08270  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,855 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancelling a Started Order ✅ (0.03 s)
&emsp;  Scenario: Cancelling a Started Order  
&emsp;&emsp;    Given a new Customer with credit limit 2000  
&emsp;&emsp;    And sam creates an Order with 2 Gadget  
&emsp;&emsp;    When sam presses cancel on the Order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Order status is "Cancelled"  
&emsp;&emsp;    And the Customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Cancelling a Started Order
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Cancelling a Started Order (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27ce0, at=15:08:12.872, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,872 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aadf250  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,872 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aadf250  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,872 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadf250  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,872 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27ce0, at=15:08:12.873, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,873 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27ce0, at=15:08:12.873, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,873 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aadf250  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,873 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27f00, at=15:08:12.876, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,876 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 46, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a9708d0  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,876 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 46, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a9708d0  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,877 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 46, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a9708d0  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,877 - logic_logger - INFO
....Order[46] {Update - Adjusting order: item_count, amount_total} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab27bb0  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,877 - logic_logger - INFO
......Customer[40] {Update - Adjusting customer: balance} id: 40, name: Test 1798067292867262000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aa77e50  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,877 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27f00, at=15:08:12.878, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,878 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27f00, at=15:08:12.879, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,879 - logic_logger - INFO
....Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab27bb0  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,879 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab08e20, at=15:08:12.882, user=sam, request=POST /api/Order/46/cancel) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,882 - logic_logger - INFO
..Order[46] {Update - client} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10ab27110  session: 0x10ab08e20  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,882 - logic_logger - INFO
..Order[46] {State order_status: Started --cancel--> Cancelled} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Cancelled, item_count: 1  row: 0x10ab27110  session: 0x10ab08e20  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,883 - logic_logger - INFO
....Customer[40] {Update - Adjusting customer: balance} id: 40, name: Test 1798067292867262000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aa5e150  session: 0x10ab08e20  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,883 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab08e20, at=15:08:12.884, user=sam, request=POST /api/Order/46/cancel)   										 - 2026-12-23 15:08:12,884 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab08e20, at=15:08:12.884, user=sam, request=POST /api/Order/46/cancel)   										 - 2026-12-23 15:08:12,884 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Cancelled, item_count: 1  row: 0x10ab27110  session: 0x10ab08e20  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,884 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancelling an Order awaiting approval ✅ (0.04 s)
&emsp;  Scenario: Cancelling an Order awaiting approval  
&emsp;&emsp;    Given an Order of 10 Gadget awaiting approval  
&emsp;&emsp;    And joe presses claim on the approval task  
&emsp;&emsp;    When sam presses cancel on the Order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Order status is "Cancelled"  
&emsp;&emsp;    And the approval task is "Withdrawn" for "sales_manager"  
&emsp;&emsp;    And the Customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Cancelling an Order awaiting approval
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    9. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    14. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    15. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    18. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    19. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    21. State Rule SysTaskOrderApproval.task_status (action: task_action)  
```
**Logic Log** in Scenario: Cancelling an Order awaiting approval (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ab09480, at=15:08:12.895, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,895 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ab25e50  session: 0x10ab09480  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,895 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ab25e50  session: 0x10ab09480  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,895 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ab25e50  session: 0x10ab09480  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,896 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab09480, at=15:08:12.896, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,896 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab09480, at=15:08:12.896, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,896 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ab25e50  session: 0x10ab09480  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,896 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab08f30, at=15:08:12.899, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,899 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 47, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10ab30dd0  session: 0x10ab08f30  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,899 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 47, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10ab30dd0  session: 0x10ab08f30  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,900 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 47, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10ab30dd0  session: 0x10ab08f30  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,900 - logic_logger - INFO
....Order[47] {Update - Adjusting order: item_count, amount_total} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab70230  session: 0x10ab08f30  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,900 - logic_logger - INFO
......Customer[41] {Update - Adjusting customer: balance} id: 41, name: Test 1798067292891654000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aaa0fd0  session: 0x10ab08f30  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,900 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab08f30, at=15:08:12.901, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,901 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab08f30, at=15:08:12.902, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,902 - logic_logger - INFO
....Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab70230  session: 0x10ab08f30  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,902 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27f00, at=15:08:12.905, user=sam, request=POST /api/Order/47/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,905 - logic_logger - INFO
..Order[47] {Update - client} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10ab24e10  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,905 - logic_logger - INFO
..Order[47] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ab24e10  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,906 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 47 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 47 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 47 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.907772, reason: Order 47 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.907772, reason: Order 47 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.907772, reason: Order 47 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.907973, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f27f00, at=15:08:12.908, user=sam, request=POST /api/Order/47/submit)   										 - 2026-12-23 15:08:12,908 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27f00, at=15:08:12.908, user=sam, request=POST /api/Order/47/submit)   										 - 2026-12-23 15:08:12,908 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ab24e10  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,908 - logic_logger - INFO
....SysTaskOrderApproval[17] {AfterFlush Event} id: 17, order_id: 47, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 15:08:12.907772, reason: Order 47 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 15:08:12.907973, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f27ce0, at=15:08:12.916, user=joe, request=POST /api/SysTaskOrderApproval/17/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,916 - logic_logger - INFO
..SysTaskOrderApproval[17] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[17] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[17] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[17] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.917179  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f27ce0, at=15:08:12.917, user=joe, request=POST /api/SysTaskOrderApproval/17/claim)   										 - 2026-12-23 15:08:12,917 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27ce0, at=15:08:12.917, user=joe, request=POST /api/SysTaskOrderApproval/17/claim)   										 - 2026-12-23 15:08:12,917 - logic_logger - INFO
..SysTaskOrderApproval[17] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 15:08:12.917179  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x109f27350, at=15:08:12.920, user=sam, request=POST /api/Order/47/cancel) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,920 - logic_logger - INFO
..Order[47] {Update - client} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10ab24d70  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,920 - logic_logger - INFO
..Order[47] {State order_status: Awaiting Approval --cancel--> Cancelled} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10ab24d70  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,920 - logic_logger - INFO
....Customer[41] {Update - Adjusting customer: balance} id: 41, name: Test 1798067292891654000, balance:  [1500.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ab32c50  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,920 - logic_logger - INFO
....SysTaskOrderApproval[17] {Update - Order 47 cancelled}   (+16 not shown)
....SysTaskOrderApproval[17] {State task_status: Claimed --withdraw--> Withdrawn} task_status:  [Claimed-->] Withdrawn  (+15 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109f27350, at=15:08:12.922, user=sam, request=POST /api/Order/47/cancel)   										 - 2026-12-23 15:08:12,922 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27350, at=15:08:12.922, user=sam, request=POST /api/Order/47/cancel)   										 - 2026-12-23 15:08:12,922 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10ab24d70  session: 0x109f27350  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,922 - logic_logger - INFO
....SysTaskOrderApproval[17] {AfterFlush Event} task_status:  [Claimed-->] Withdrawn  (+15 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancelling an Order ready to ship ✅ (0.03 s)
&emsp;  Scenario: Cancelling an Order ready to ship  
&emsp;&emsp;    Given an Order of 2 Gadget ready to ship  
&emsp;&emsp;    When sam presses cancel on the Order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Order status is "Cancelled"  
&emsp;&emsp;    And the fulfillment task is "Withdrawn" for "warehouse"  
&emsp;&emsp;    And the Customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Cancelling an Order ready to ship
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    9. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    10. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    11. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    13. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    15. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
```
**Logic Log** in Scenario: Cancelling an Order ready to ship (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109f27350, at=15:08:12.937, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,937 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ab27930  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,937 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ab27930  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,937 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ab27930  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,937 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27350, at=15:08:12.938, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,938 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27350, at=15:08:12.938, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,938 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ab27930  session: 0x109f27350  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,938 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27ce0, at=15:08:12.941, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,941 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 48, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10aaf0a50  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,941 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 48, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10aaf0a50  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,942 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 48, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10aaf0a50  session: 0x109f27ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,942 - logic_logger - INFO
....Order[48] {Update - Adjusting order: item_count, amount_total} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab27bb0  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,942 - logic_logger - INFO
......Customer[42] {Update - Adjusting customer: balance} id: 42, name: Test 1798067292933008000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a964cd0  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,942 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27ce0, at=15:08:12.943, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,943 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27ce0, at=15:08:12.943, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,943 - logic_logger - INFO
....Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab27bb0  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,943 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27f00, at=15:08:12.947, user=sam, request=POST /api/Order/48/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,947 - logic_logger - INFO
..Order[48] {Update - client} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10ab27070  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,947 - logic_logger - INFO
..Order[48] {State order_status: Started --submit--> Ready to Ship} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ab27070  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,947 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,948 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,948 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,949 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,949 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.949106, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,949 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27f00, at=15:08:12.949, user=sam, request=POST /api/Order/48/submit)   										 - 2026-12-23 15:08:12,949 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27f00, at=15:08:12.949, user=sam, request=POST /api/Order/48/submit)   										 - 2026-12-23 15:08:12,949 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ab27070  session: 0x109f27f00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,949 - logic_logger - INFO
....SysTaskOrderFulfillment[10] {AfterFlush Event} id: 10, order_id: 48, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.949106, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x109f27f00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,949 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f279b0, at=15:08:12.954, user=sam, request=POST /api/Order/48/cancel) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,954 - logic_logger - INFO
..Order[48] {Update - client} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10aabfcf0  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,954 - logic_logger - INFO
..Order[48] {State order_status: Ready to Ship --cancel--> Cancelled} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Cancelled, item_count: 1  row: 0x10aabfcf0  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,954 - logic_logger - INFO
....Customer[42] {Update - Adjusting customer: balance} id: 42, name: Test 1798067292933008000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ab330d0  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,955 - logic_logger - INFO
....SysTaskOrderFulfillment[10] {Update - Order 48 cancelled} id: 10, order_id: 48, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.949106, decided_by: None, decided_on: None  row: 0x10a9a3120  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,956 - logic_logger - INFO
....SysTaskOrderFulfillment[10] {State task_status: Queued --withdraw--> Withdrawn} id: 10, order_id: 48, task_status:  [Queued-->] Withdrawn, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.949106, decided_by: None, decided_on: None  row: 0x10a9a3120  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,956 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f279b0, at=15:08:12.956, user=sam, request=POST /api/Order/48/cancel)   										 - 2026-12-23 15:08:12,956 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f279b0, at=15:08:12.956, user=sam, request=POST /api/Order/48/cancel)   										 - 2026-12-23 15:08:12,956 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Cancelled, item_count: 1  row: 0x10aabfcf0  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,957 - logic_logger - INFO
....SysTaskOrderFulfillment[10] {AfterFlush Event} id: 10, order_id: 48, task_status:  [Queued-->] Withdrawn, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.949106, decided_by: None, decided_on: None  row: 0x10a9a3120  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,957 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A Shipped Order cannot be cancelled ✅ (0.04 s)
&emsp;  Scenario: A Shipped Order cannot be cancelled  
&emsp;&emsp;    Given an Order of 2 Gadget ready to ship  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    And wes presses ship on the fulfillment task  
&emsp;&emsp;    When sam presses cancel on the Order  
&emsp;&emsp;    Then the request is rejected with "not allowed in order_status Shipped"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A Shipped Order cannot be cancelled
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    9. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    10. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    17. RowEvent SysTaskOrderFulfillment._request_order_ship() name: ship_order  
```
**Logic Log** in Scenario: A Shipped Order cannot be cancelled (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ab08050, at=15:08:12.970, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,970 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ab26b70  session: 0x10ab08050  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,970 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ab26b70  session: 0x10ab08050  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,970 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ab26b70  session: 0x10ab08050  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,970 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab08050, at=15:08:12.971, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,971 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab08050, at=15:08:12.971, user=sam, request=POST /api/Order/)   										 - 2026-12-23 15:08:12,971 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ab26b70  session: 0x10ab08050  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,971 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab08c00, at=15:08:12.974, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,974 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 49, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10aa5e150  session: 0x10ab08c00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,974 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 49, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10aa5e150  session: 0x10ab08c00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,975 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 49, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10aa5e150  session: 0x10ab08c00  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,975 - logic_logger - INFO
....Order[49] {Update - Adjusting order: item_count, amount_total} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab70190  session: 0x10ab08c00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,975 - logic_logger - INFO
......Customer[43] {Update - Adjusting customer: balance} id: 43, name: Test 1798067292966223000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10aaa2bd0  session: 0x10ab08c00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,975 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab08c00, at=15:08:12.976, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,976 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab08c00, at=15:08:12.976, user=sam, request=POST /api/Item/)   										 - 2026-12-23 15:08:12,976 - logic_logger - INFO
....Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ab70190  session: 0x10ab08c00  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,976 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab09260, at=15:08:12.980, user=sam, request=POST /api/Order/49/submit) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,980 - logic_logger - INFO
..Order[49] {Update - client} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10aadd310  session: 0x10ab09260  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,980 - logic_logger - INFO
..Order[49] {State order_status: Started --submit--> Ready to Ship} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10aadd310  session: 0x10ab09260  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,980 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x10ab09260  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,981 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x10ab09260  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,981 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x10ab09260  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,982 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x10ab09260  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,982 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.982276, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x10ab09260  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,982 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab09260, at=15:08:12.982, user=sam, request=POST /api/Order/49/submit)   										 - 2026-12-23 15:08:12,982 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab09260, at=15:08:12.982, user=sam, request=POST /api/Order/49/submit)   										 - 2026-12-23 15:08:12,982 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10aadd310  session: 0x10ab09260  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,982 - logic_logger - INFO
....SysTaskOrderFulfillment[11] {AfterFlush Event} id: 11, order_id: 49, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.982276, decided_by: None, decided_on: None  row: 0x10a9a2e60  session: 0x10ab09260  ins_upd_dlt: ins, initial: ins - 2026-12-23 15:08:12,982 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f279b0, at=15:08:12.990, user=wes, request=POST /api/SysTaskOrderFulfillment/11/claim) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,990 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Update - client} id: 11, order_id: 49, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.982276, decided_by: None, decided_on: None  row: 0x10a9a3120  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,990 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {State task_status: Queued --claim--> Claimed} id: 11, order_id: 49, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.982276, decided_by: None, decided_on: None  row: 0x10a9a3120  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,990 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Formula claimed_by} id: 11, order_id: 49, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.982276, decided_by: None, decided_on: None  row: 0x10a9a3120  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,990 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Formula claimed_on} id: 11, order_id: 49, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 15:08:12.990593, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.982276, decided_by: None, decided_on: None  row: 0x10a9a3120  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,990 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f279b0, at=15:08:12.990, user=wes, request=POST /api/SysTaskOrderFulfillment/11/claim)   										 - 2026-12-23 15:08:12,990 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f279b0, at=15:08:12.990, user=wes, request=POST /api/SysTaskOrderFulfillment/11/claim)   										 - 2026-12-23 15:08:12,990 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {AfterFlush Event} id: 11, order_id: 49, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 15:08:12.990593, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.982276, decided_by: None, decided_on: None  row: 0x10a9a3120  session: 0x109f279b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,991 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109f27ce0, at=15:08:12.996, user=wes, request=POST /api/SysTaskOrderFulfillment/11/ship) (sqlalchemy before_flush)			 - 2026-12-23 15:08:12,996 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Update - client} id: 11, order_id: 49, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.990593, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.982276, decided_by: None, decided_on: None  row: 0x10a9a3280  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,996 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {State task_status: Claimed --ship--> Shipped} id: 11, order_id: 49, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.990593, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.982276, decided_by: None, decided_on: None  row: 0x10a9a3280  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,996 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Formula decided_by} id: 11, order_id: 49, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.990593, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.982276, decided_by:  [None-->] wes, decided_on: None  row: 0x10a9a3280  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,996 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Formula decided_on} id: 11, order_id: 49, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.990593, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.982276, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-23 15:08:12.996534  row: 0x10a9a3280  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,996 - logic_logger - INFO
....Order[49] {Update - shipped on fulfillment task 11} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10ab27750  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,996 - logic_logger - INFO
....Order[49] {State order_status: Ready to Ship --ship--> Shipped} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10ab27750  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,997 - logic_logger - INFO
....Order[49] {Formula date_shipped} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped:  [None-->] 2026-12-23, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10ab27750  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,997 - logic_logger - INFO
......Customer[43] {Update - Adjusting customer: balance} id: 43, name: Test 1798067292966223000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ab33bd0  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,997 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109f27ce0, at=15:08:12.998, user=wes, request=POST /api/SysTaskOrderFulfillment/11/ship)   										 - 2026-12-23 15:08:12,998 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109f27ce0, at=15:08:12.998, user=wes, request=POST /api/SysTaskOrderFulfillment/11/ship)   										 - 2026-12-23 15:08:12,998 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {AfterFlush Event} id: 11, order_id: 49, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 15:08:12.990593, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 15:08:12.982276, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-23 15:08:12.996534  row: 0x10a9a3280  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,998 - logic_logger - INFO
....Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped:  [None-->] 2026-12-23, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10ab27750  session: 0x109f27ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 15:08:12,998 - logic_logger - INFO

```
</details>

&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/basic_demo_process/test/api_logic_server_behave/behave_run.py completed at December 23, 2026 15:08:13  
Behave run time: 1.369 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | December 23, 2026 15:09 |
| Generator | `requirements_traceability_report.py` 2.44 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 9cb7ea3d8f0e) |
| Tests last ran | December 23, 2026 15:08 |
| Project | basic_demo_process |
| Project created | December 23, 2026 14:54:04 |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

