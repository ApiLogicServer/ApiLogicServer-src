# Requirements Traceability Report (RTR)

*Unlike most requirements documents, this one is derived from the running system, so it cannot drift from what the system does. That is possible because the logic is rules, not code: declarations you can read, enforced on every update. Each requirement is shown with the rules that implement it and the tests that prove it.*

<blockquote>

**About this system** _(from [readme.md](../../readme.md))_

<div style="float: right; width: 400px; margin: 0 0 0.5em 1.5em;" markdown>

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

<div style="clear: both;"></div>

</blockquote>

&nbsp;


**Project:** basic_demo_process &nbsp;|&nbsp; **Generated:** December 23, 2026 18:33 &nbsp;|&nbsp; **Rules:** 50 &nbsp;|&nbsp; **Test scenarios:** 38 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.45

**Last test run:** December 23, 2026 18:33, took 1.4 s (0m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 4 requirements implemented; all tested; all 43 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 43 passed, 0 failed (December 23, 2026 18:33, 0m ago); took 1.4 s |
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
| Requirements | 4 |
| Implemented (at least one file) | 4 of 4 |
| Tested (at least one scenario) | 4 of 4 |
| Processes | 1: Order To Cash |
| Use cases | 1: Place Order |
| Implementation not traced to a requirement | none |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 43 passed, 0 failed; took 1.4 s |
| Scenarios with a logic log | 36 of 43 |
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
<summary>Show the matrix: 4 requirements, the files that implement them, and their tests</summary>

| Process | Use case | Requirement | Implemented by | Rules | Tests |
|---|---|---|---|---|---|
| Order To Cash | Place Order | Check Credit | [logic/logic_discovery/order_to_cash/place_order/check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) | 5 | ✅ 9 scenarios: 9 passed |
| Order To Cash | - | Order Approval | [logic/logic_discovery/order_to_cash/order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) | 22 | ✅ 14 scenarios: 14 passed |
| Order To Cash | - | Order Fulfillment | [logic/logic_discovery/order_to_cash/order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) | 22 | ✅ 14 scenarios: 14 passed |
| - | - | Users | [security/declare_security.py](../../security/declare_security.py) | 0 | ✅ 1 scenario: 6 passed |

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
1. The Customer's balance does not exceed the credit limit.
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

#### Users

Tests: ✅ 1 scenario: 6 passed

```
**Process: Order to Cash**

Feature: Users

**Users** (password p): sam (sales, places Orders); joe and ann (sales managers);
pat (sales director); wes and kim (warehouse).

**Sample data:** Orders waiting in each queue, and one approval past its deadline.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Grant on Item to role sales: ` | grant | declarative |  | [declare_security.py](../../security/declare_security.py) |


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

**✅ 38 scenarios: 43 passed, 0 failed; took 1.4 s** (from the last run, `logs/behave.log`).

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
- Users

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
<summary>Show the 38 scenarios, each with the rules it ran and its logic log</summary>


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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.unit_price as Copy(product.unit_price)  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order within the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c25f360, at=18:33:19.384, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,384 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10c3aff70  session: 0x10c25f360  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,384 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10c3aff70  session: 0x10c25f360  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,384 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c3aff70  session: 0x10c25f360  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,384 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c25f360, at=18:33:19.386, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,386 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c25f360, at=18:33:19.386, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,386 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c3aff70  session: 0x10c25f360  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,386 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c25e780, at=18:33:19.390, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,390 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 12, product_id: 1, quantity: 4, amount: None, unit_price: None  row: 0x10c3e6950  session: 0x10c25e780  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,390 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 12, product_id: 1, quantity: 4, amount: None, unit_price: 150.0000000000  row: 0x10c3e6950  session: 0x10c25e780  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,391 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 12, product_id: 1, quantity: 4, amount: 600.0000000000, unit_price: 150.0000000000  row: 0x10c3e6950  session: 0x10c25e780  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,391 - logic_logger - INFO
....Order[12] {Update - Adjusting order: item_count, amount_total} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 600.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10c420eb0  session: 0x10c25e780  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,391 - logic_logger - INFO
......Customer[6] {Update - Adjusting customer: balance} id: 6, name: Test 1798079599375282000, balance:  [0E-10-->] 600.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10c410f50  session: 0x10c25e780  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,392 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c25e780, at=18:33:19.392, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,392 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c25e780, at=18:33:19.393, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,393 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 600.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10c420eb0  session: 0x10c25e780  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,393 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.unit_price as Copy(product.unit_price)  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order exactly at the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3350, at=18:33:19.412, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,412 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10c4204b0  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,412 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10c4204b0  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,412 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c4204b0  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,412 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3350, at=18:33:19.413, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,413 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3350, at=18:33:19.413, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,413 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c4204b0  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,413 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a38a0, at=18:33:19.416, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,416 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 13, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10c37c7d0  session: 0x10c3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,416 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 13, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10c37c7d0  session: 0x10c3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,417 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 13, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10c37c7d0  session: 0x10c3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,417 - logic_logger - INFO
....Order[13] {Update - Adjusting order: item_count, amount_total} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cdc6210  session: 0x10c3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,417 - logic_logger - INFO
......Customer[7] {Update - Adjusting customer: balance} id: 7, name: Test 1798079599408257000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 1500.0000000000, email: None, email_opt_out: None  row: 0x10cddd950  session: 0x10c3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,417 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a38a0, at=18:33:19.418, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,418 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a38a0, at=18:33:19.418, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,419 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cdc6210  session: 0x10c3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,419 - logic_logger - INFO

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
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order over the credit limit is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3240, at=18:33:19.428, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,428 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10c360410  session: 0x10c3a3240  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,428 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10c360410  session: 0x10c3a3240  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,428 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c360410  session: 0x10c3a3240  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,428 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3240, at=18:33:19.429, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,429 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3240, at=18:33:19.429, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,429 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c360410  session: 0x10c3a3240  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,429 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3ce0, at=18:33:19.432, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,432 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 14, product_id: 1, quantity: 7, amount: None, unit_price: None  row: 0x10cdcf3d0  session: 0x10c3a3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,432 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 14, product_id: 1, quantity: 7, amount: None, unit_price: 150.0000000000  row: 0x10cdcf3d0  session: 0x10c3a3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,432 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 14, product_id: 1, quantity: 7, amount: 1050.0000000000, unit_price: 150.0000000000  row: 0x10cdcf3d0  session: 0x10c3a3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,432 - logic_logger - INFO
....Order[14] {Update - Adjusting order: item_count, amount_total} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1050.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cdc7b10  session: 0x10c3a3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,433 - logic_logger - INFO
......Customer[8] {Update - Adjusting customer: balance} id: 8, name: Test 1798079599424113000, balance:  [0E-10-->] 1050.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cddfe50  session: 0x10c3a3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,434 - logic_logger - INFO
......Customer[8] {Constraint Failure (Customer.credit_limit_check): Customer Test 1798079599424113000: balance (1050.0000000000) exceeds credit limit (1000.0000000000)} id: 8, name: Test 1798079599424113000, balance:  [0E-10-->] 1050.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cddfe50  session: 0x10c3a3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,434 - logic_logger - INFO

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
    4. Derive Order.item_count as Count(Item Where  - None)  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Raising a quantity over the credit limit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a28b0, at=18:33:19.448, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,448 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ced2990  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,448 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ced2990  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,448 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced2990  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,448 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a28b0, at=18:33:19.448, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,448 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a28b0, at=18:33:19.449, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,449 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced2990  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,449 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2e00, at=18:33:19.452, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,452 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 15, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cddfad0  session: 0x10c3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,452 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 15, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cddfad0  session: 0x10c3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,452 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 15, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cddfad0  session: 0x10c3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,452 - logic_logger - INFO
....Order[15] {Update - Adjusting order: item_count, amount_total} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced32f0  session: 0x10c3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,452 - logic_logger - INFO
......Customer[9] {Update - Adjusting customer: balance} id: 9, name: Test 1798079599443945000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cee4c50  session: 0x10c3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,453 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2e00, at=18:33:19.453, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,453 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2e00, at=18:33:19.454, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,454 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced32f0  session: 0x10c3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,454 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3460, at=18:33:19.457, user=sam, request=PATCH /api/Item/14/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,457 - logic_logger - INFO
..Item[14] {Update - client} id: 14, order_id: 15, product_id: 1, quantity:  [2-->] 7, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cedbad0  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,457 - logic_logger - INFO
..Item[14] {Formula amount} id: 14, order_id: 15, product_id: 1, quantity:  [2-->] 7, amount:  [300.0000000000-->] 1050.0000000000, unit_price: 150.0000000000  row: 0x10cedbad0  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,458 - logic_logger - INFO
....Order[15] {Update - Adjusting order: amount_total} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 1050.0000000000, order_status: Started, item_count: 1  row: 0x10ced3f70  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,458 - logic_logger - INFO
......Customer[9] {Update - Adjusting customer: balance} id: 9, name: Test 1798079599443945000, balance:  [300.0000000000-->] 1050.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cee7550  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,458 - logic_logger - INFO
......Customer[9] {Constraint Failure (Customer.credit_limit_check): Customer Test 1798079599443945000: balance (1050.0000000000) exceeds credit limit (1000.0000000000)} id: 9, name: Test 1798079599443945000, balance:  [300.0000000000-->] 1050.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cee7550  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,458 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.unit_price as Copy(product.unit_price)  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Changing a quantity adjusts the balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ce009e0, at=18:33:19.467, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,467 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ced2e90  session: 0x10ce009e0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,468 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ced2e90  session: 0x10ce009e0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,468 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced2e90  session: 0x10ce009e0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,468 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ce009e0, at=18:33:19.469, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,469 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ce009e0, at=18:33:19.469, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,469 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced2e90  session: 0x10ce009e0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,469 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3460, at=18:33:19.472, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,472 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 16, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cee6cd0  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,472 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 16, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cee6cd0  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,473 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 16, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cee6cd0  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,473 - logic_logger - INFO
....Order[16] {Update - Adjusting order: item_count, amount_total} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced27b0  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,473 - logic_logger - INFO
......Customer[10] {Update - Adjusting customer: balance} id: 10, name: Test 1798079599463724000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cee60d0  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,473 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3460, at=18:33:19.474, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,474 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3460, at=18:33:19.474, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,474 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced27b0  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,474 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2e00, at=18:33:19.478, user=sam, request=PATCH /api/Item/15/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,478 - logic_logger - INFO
..Item[15] {Update - client} id: 15, order_id: 16, product_id: 1, quantity:  [2-->] 5, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cee5e50  session: 0x10c3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,478 - logic_logger - INFO
..Item[15] {Formula amount} id: 15, order_id: 16, product_id: 1, quantity:  [2-->] 5, amount:  [300.0000000000-->] 750.0000000000, unit_price: 150.0000000000  row: 0x10cee5e50  session: 0x10c3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,478 - logic_logger - INFO
....Order[16] {Update - Adjusting order: amount_total} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 750.0000000000, order_status: Started, item_count: 1  row: 0x10ced2210  session: 0x10c3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,478 - logic_logger - INFO
......Customer[10] {Update - Adjusting customer: balance} id: 10, name: Test 1798079599463724000, balance:  [300.0000000000-->] 750.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cddf650  session: 0x10c3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,478 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2e00, at=18:33:19.479, user=sam, request=PATCH /api/Item/15/)   										 - 2026-12-23 18:33:19,479 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2e00, at=18:33:19.480, user=sam, request=PATCH /api/Item/15/)   										 - 2026-12-23 18:33:19,480 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 750.0000000000, order_status: Started, item_count: 1  row: 0x10ced2210  session: 0x10c3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,480 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.unit_price as Copy(product.unit_price)  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Deleting an Item reduces the balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3130, at=18:33:19.493, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,493 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10cdc6f30  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,493 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10cdc6f30  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,493 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cdc6f30  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,493 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3130, at=18:33:19.494, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,494 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3130, at=18:33:19.494, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,494 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cdc6f30  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,494 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3ce0, at=18:33:19.497, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,497 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 17, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cee55d0  session: 0x10c3a3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,497 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 17, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cee55d0  session: 0x10c3a3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,498 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 17, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cee55d0  session: 0x10c3a3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,498 - logic_logger - INFO
....Order[17] {Update - Adjusting order: item_count, amount_total} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cf04e10  session: 0x10c3a3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,498 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Test 1798079599489374000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cf02cd0  session: 0x10c3a3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,498 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3ce0, at=18:33:19.499, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,499 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3ce0, at=18:33:19.499, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,499 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cf04e10  session: 0x10c3a3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,499 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3ac0, at=18:33:19.502, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,502 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 17, product_id: 2, quantity: 3, amount: None, unit_price: None  row: 0x10ceda8d0  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,502 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 17, product_id: 2, quantity: 3, amount: None, unit_price: 90.0000000000  row: 0x10ceda8d0  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,503 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 17, product_id: 2, quantity: 3, amount: 270.0000000000, unit_price: 90.0000000000  row: 0x10ceda8d0  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,503 - logic_logger - INFO
....Order[17] {Update - Adjusting order: item_count, amount_total} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 570.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10cf04910  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,503 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Test 1798079599489374000, balance:  [300.0000000000-->] 570.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cf0c9d0  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,503 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3ac0, at=18:33:19.504, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,504 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3ac0, at=18:33:19.504, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,504 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 570.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10cf04910  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,504 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3df0, at=18:33:19.508, user=sam, request=DELETE /api/Item/16/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,508 - logic_logger - INFO
..Item[16] {Delete - client} id: 16, order_id: 17, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cf03c50  session: 0x10c3a3df0  ins_upd_dlt: dlt, initial: dlt - 2026-12-23 18:33:19,508 - logic_logger - INFO
....Order[17] {Update - Adjusting order: item_count, amount_total} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [570.0000000000-->] 270.0000000000, order_status: Started, item_count:  [2-->] 1  row: 0x10cf05f90  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,508 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Test 1798079599489374000, balance:  [570.0000000000-->] 270.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cf038d0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,509 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3df0, at=18:33:19.509, user=sam, request=DELETE /api/Item/16/)   										 - 2026-12-23 18:33:19,509 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3df0, at=18:33:19.510, user=sam, request=DELETE /api/Item/16/)   										 - 2026-12-23 18:33:19,510 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [570.0000000000-->] 270.0000000000, order_status: Started, item_count:  [2-->] 1  row: 0x10cf05f90  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,510 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.unit_price as Copy(product.unit_price)  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Moving an Order to another Customer adjusts both balances (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3130, at=18:33:19.522, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,522 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10cdc7a70  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,522 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10cdc7a70  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,522 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cdc7a70  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,522 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3130, at=18:33:19.523, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,523 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3130, at=18:33:19.523, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,523 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cdc7a70  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,523 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2cf0, at=18:33:19.526, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,526 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 18, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cf008d0  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,526 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 18, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cf008d0  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,527 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 18, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cf008d0  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,527 - logic_logger - INFO
....Order[18] {Update - Adjusting order: item_count, amount_total} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced37f0  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,527 - logic_logger - INFO
......Customer[12] {Update - Adjusting customer: balance} id: 12, name: Test 1798079599518441000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cedaed0  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,527 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2cf0, at=18:33:19.528, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,528 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2cf0, at=18:33:19.528, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,528 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced37f0  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,528 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a28b0, at=18:33:19.535, user=sam, request=PATCH /api/Order/18/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,535 - logic_logger - INFO
..Order[18] {Update - client} id: 18, notes: behave test, customer_id:  [12-->] 13, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10cf05810  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,535 - logic_logger - INFO
....Customer[13] {Update - Adjusting customer: balance, balance} id: 13, name: Test 1798079599530676000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cee6dd0  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,535 - logic_logger - INFO
....Customer[12] {Update - Adjusting Old customer} id: 12, name: Test 1798079599518441000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cee5ed0  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,536 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a28b0, at=18:33:19.536, user=sam, request=PATCH /api/Order/18/)   										 - 2026-12-23 18:33:19,536 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a28b0, at=18:33:19.537, user=sam, request=PATCH /api/Order/18/)   										 - 2026-12-23 18:33:19,537 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: behave test, customer_id:  [12-->] 13, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10cf05810  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,537 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.unit_price as Copy(product.unit_price)  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Moving an Item to another Order adjusts both Orders (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ce008d0, at=18:33:19.548, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,548 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ced3750  session: 0x10ce008d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,548 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ced3750  session: 0x10ce008d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,548 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced3750  session: 0x10ce008d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,548 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ce008d0, at=18:33:19.549, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,549 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ce008d0, at=18:33:19.549, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,549 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced3750  session: 0x10ce008d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,549 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2690, at=18:33:19.552, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,552 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 19, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cee6f50  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,552 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 19, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cee6f50  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,553 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 19, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cee6f50  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,553 - logic_logger - INFO
....Order[19] {Update - Adjusting order: item_count, amount_total} id: 19, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced2cb0  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,553 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1798079599544260000, balance:  [0E-10-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cee6dd0  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,553 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2690, at=18:33:19.554, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,554 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2690, at=18:33:19.554, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,554 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced2cb0  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,555 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3020, at=18:33:19.557, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,557 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ced2c10  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,557 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ced2c10  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,558 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced2c10  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,558 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3020, at=18:33:19.558, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,558 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3020, at=18:33:19.558, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,558 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced2c10  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,558 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3460, at=18:33:19.561, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,561 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 20, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10cee5650  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,561 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 20, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10cee5650  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,562 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 20, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10cee5650  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,562 - logic_logger - INFO
....Order[20] {Update - Adjusting order: item_count, amount_total} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced3570  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,562 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1798079599544260000, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ced9ad0  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,562 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3460, at=18:33:19.563, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,563 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3460, at=18:33:19.563, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,563 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced3570  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,563 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2cf0, at=18:33:19.567, user=sam, request=PATCH /api/Item/19/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,567 - logic_logger - INFO
..Item[19] {Update - client} id: 19, order_id:  [19-->] 20, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cee7d50  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,567 - logic_logger - INFO
..Item[19] {Prune Formula: amount [['quantity', 'unit_price']]} id: 19, order_id:  [19-->] 20, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cee7d50  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,567 - logic_logger - INFO
....Order[20] {Update - Adjusting order: item_count, item_count, amount_total, amount_total} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10cdc79d0  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,567 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1798079599544260000, balance:  [390.0000000000-->] 690.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cdcefd0  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,568 - logic_logger - INFO
....Order[19] {Update - Adjusting Old order} id: 19, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, order_status: Started, item_count:  [1-->] 0  row: 0x10cdc7890  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,568 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1798079599544260000, balance:  [690.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cdcefd0  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,569 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2cf0, at=18:33:19.569, user=sam, request=PATCH /api/Item/19/)   										 - 2026-12-23 18:33:19,569 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2cf0, at=18:33:19.570, user=sam, request=PATCH /api/Item/19/)   										 - 2026-12-23 18:33:19,570 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10cdc79d0  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,570 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, order_status: Started, item_count:  [1-->] 0  row: 0x10cdc7890  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,570 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.unit_price as Copy(product.unit_price)  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Changing the Product re-copies the price (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a2cf0, at=18:33:19.589, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,589 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10c3631b0  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,589 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10c3631b0  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,589 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c3631b0  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,589 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2cf0, at=18:33:19.590, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,590 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2cf0, at=18:33:19.590, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,590 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c3631b0  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,590 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3460, at=18:33:19.593, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,593 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 21, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cf01150  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,593 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 21, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cf01150  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,594 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 21, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cf01150  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,594 - logic_logger - INFO
....Order[21] {Update - Adjusting order: item_count, amount_total} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced3b10  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,594 - logic_logger - INFO
......Customer[15] {Update - Adjusting customer: balance} id: 15, name: Test 1798079599584593000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cf013d0  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,594 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3460, at=18:33:19.595, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,595 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3460, at=18:33:19.595, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,595 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced3b10  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,596 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a28b0, at=18:33:19.599, user=sam, request=PATCH /api/Item/21/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,599 - logic_logger - INFO
..Item[21] {Update - client} id: 21, order_id: 21, product_id:  [1-->] 2, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cf02150  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,599 - logic_logger - INFO
..Item[21] {copy_rules for role: product - unit_price} id: 21, order_id: 21, product_id:  [1-->] 2, quantity: 2, amount: 300.0000000000, unit_price:  [150.0000000000-->] 90.0000000000  row: 0x10cf02150  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,599 - logic_logger - INFO
..Item[21] {Formula amount} id: 21, order_id: 21, product_id:  [1-->] 2, quantity: 2, amount:  [300.0000000000-->] 180.0000000000, unit_price:  [150.0000000000-->] 90.0000000000  row: 0x10cf02150  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,599 - logic_logger - INFO
....Order[21] {Update - Adjusting order: amount_total} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 180.0000000000, order_status: Started, item_count: 1  row: 0x10ced1770  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,600 - logic_logger - INFO
......Customer[15] {Update - Adjusting customer: balance} id: 15, name: Test 1798079599584593000, balance:  [300.0000000000-->] 180.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cedba50  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,600 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a28b0, at=18:33:19.601, user=sam, request=PATCH /api/Item/21/)   										 - 2026-12-23 18:33:19,601 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a28b0, at=18:33:19.601, user=sam, request=PATCH /api/Item/21/)   										 - 2026-12-23 18:33:19,601 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 180.0000000000, order_status: Started, item_count: 1  row: 0x10ced1770  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,601 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Order Approval  

&nbsp;
&nbsp;

#### Scenario: Submitting an Order over 1,000 sends it for approval ✅ (0.04 s)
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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    19. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: Submitting an Order over 1,000 sends it for approval (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a2e00, at=18:33:19.616, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,616 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10cf06350  session: 0x10c3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,616 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10cf06350  session: 0x10c3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,616 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf06350  session: 0x10c3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,616 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2e00, at=18:33:19.617, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,617 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2e00, at=18:33:19.617, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,617 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf06350  session: 0x10c3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,617 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3240, at=18:33:19.620, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,620 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 22, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10ced93d0  session: 0x10c3a3240  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,620 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 22, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10ced93d0  session: 0x10c3a3240  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,621 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 22, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10ced93d0  session: 0x10c3a3240  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,621 - logic_logger - INFO
....Order[22] {Update - Adjusting order: item_count, amount_total} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cf074d0  session: 0x10c3a3240  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,621 - logic_logger - INFO
......Customer[16] {Update - Adjusting customer: balance} id: 16, name: Test 1798079599611541000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ced8ed0  session: 0x10c3a3240  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,622 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3240, at=18:33:19.622, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,623 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3240, at=18:33:19.623, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,623 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cf074d0  session: 0x10c3a3240  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,623 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2e00, at=18:33:19.627, user=sam, request=POST /api/Order/22/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,627 - logic_logger - INFO
..Order[22] {Update - client} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10ced3d90  session: 0x10c3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,627 - logic_logger - INFO
..Order[22] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ced3d90  session: 0x10c3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,627 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 22 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 22 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 22 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.629474, reason: Order 22 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.629474, reason: Order 22 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.629474, reason: Order 22 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.629684, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2e00, at=18:33:19.629, user=sam, request=POST /api/Order/22/submit)   										 - 2026-12-23 18:33:19,629 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2e00, at=18:33:19.630, user=sam, request=POST /api/Order/22/submit)   										 - 2026-12-23 18:33:19,630 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ced3d90  session: 0x10c3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,630 - logic_logger - INFO
....SysTaskOrderApproval[4] {AfterFlush Event} id: 4, order_id: 22, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.629474, reason: Order 22 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.629684, created_amount_total: 1500.0000000000  (+7 not shown)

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    19. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    20. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    21. Constraint SysTaskOrderApproval.claim_by_team  
```
**Logic Log** in Scenario: Warehouse cannot claim an approval (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a28b0, at=18:33:19.693, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,693 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ced3d90  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,693 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ced3d90  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,693 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced3d90  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,693 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a28b0, at=18:33:19.694, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,694 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a28b0, at=18:33:19.694, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,694 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced3d90  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,694 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3ac0, at=18:33:19.697, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,697 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 24, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10cee79d0  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,697 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 24, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10cee79d0  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,698 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 24, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10cee79d0  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,698 - logic_logger - INFO
....Order[24] {Update - Adjusting order: item_count, amount_total} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cf32530  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,698 - logic_logger - INFO
......Customer[18] {Update - Adjusting customer: balance} id: 18, name: Test 1798079599689301000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ceda4d0  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,698 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3ac0, at=18:33:19.699, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,699 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3ac0, at=18:33:19.699, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,699 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cf32530  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,700 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ce00270, at=18:33:19.703, user=sam, request=POST /api/Order/24/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,703 - logic_logger - INFO
..Order[24] {Update - client} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10cf32850  session: 0x10ce00270  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,703 - logic_logger - INFO
..Order[24] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cf32850  session: 0x10ce00270  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,703 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 24 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 24 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 24 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.705129, reason: Order 24 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.705129, reason: Order 24 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.705129, reason: Order 24 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.705310, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ce00270, at=18:33:19.705, user=sam, request=POST /api/Order/24/submit)   										 - 2026-12-23 18:33:19,705 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ce00270, at=18:33:19.705, user=sam, request=POST /api/Order/24/submit)   										 - 2026-12-23 18:33:19,705 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cf32850  session: 0x10ce00270  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,705 - logic_logger - INFO
....SysTaskOrderApproval[6] {AfterFlush Event} id: 6, order_id: 24, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.705129, reason: Order 24 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.705310, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10ce00c00, at=18:33:19.714, user=wes, request=POST /api/SysTaskOrderApproval/6/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,714 - logic_logger - INFO
..SysTaskOrderApproval[6] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[6] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[6] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+14 not shown)
..SysTaskOrderApproval[6] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 18:33:19.714963  (+13 not shown)
..SysTaskOrderApproval[6] {Constraint Failure (SysTaskOrderApproval.claim_by_team): Task 6 is for the sales_manager team} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 18:33:19.714963  (+13 not shown)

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    19. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    20. State Rule SysTaskOrderApproval.task_status (action: task_action)  
```
**Logic Log** in Scenario: Holder releases the task (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ce01040, at=18:33:19.722, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,722 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10cf33bb0  session: 0x10ce01040  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,722 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10cf33bb0  session: 0x10ce01040  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,722 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf33bb0  session: 0x10ce01040  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,722 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ce01040, at=18:33:19.723, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,723 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ce01040, at=18:33:19.723, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,723 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf33bb0  session: 0x10ce01040  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,723 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3ac0, at=18:33:19.726, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,726 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 25, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10cedb250  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,726 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 25, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10cedb250  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,727 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 25, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10cedb250  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,727 - logic_logger - INFO
....Order[25] {Update - Adjusting order: item_count, amount_total} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cf31310  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,727 - logic_logger - INFO
......Customer[19] {Update - Adjusting customer: balance} id: 19, name: Test 1798079599718083000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cf03950  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,727 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3ac0, at=18:33:19.728, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,728 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3ac0, at=18:33:19.728, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,728 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cf31310  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,728 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a28b0, at=18:33:19.732, user=sam, request=POST /api/Order/25/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,732 - logic_logger - INFO
..Order[25] {Update - client} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10cf33070  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,732 - logic_logger - INFO
..Order[25] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cf33070  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,732 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 25 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 25 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 25 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.734241, reason: Order 25 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.734241, reason: Order 25 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.734241, reason: Order 25 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.734424, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a28b0, at=18:33:19.734, user=sam, request=POST /api/Order/25/submit)   										 - 2026-12-23 18:33:19,734 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a28b0, at=18:33:19.735, user=sam, request=POST /api/Order/25/submit)   										 - 2026-12-23 18:33:19,735 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cf33070  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,735 - logic_logger - INFO
....SysTaskOrderApproval[7] {AfterFlush Event} id: 7, order_id: 25, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.734241, reason: Order 25 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.734424, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a2f10, at=18:33:19.742, user=joe, request=POST /api/SysTaskOrderApproval/7/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,742 - logic_logger - INFO
..SysTaskOrderApproval[7] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[7] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[7] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[7] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.742819  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2f10, at=18:33:19.743, user=joe, request=POST /api/SysTaskOrderApproval/7/claim)   										 - 2026-12-23 18:33:19,743 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2f10, at=18:33:19.743, user=joe, request=POST /api/SysTaskOrderApproval/7/claim)   										 - 2026-12-23 18:33:19,743 - logic_logger - INFO
..SysTaskOrderApproval[7] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.742819  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a3460, at=18:33:19.748, user=joe, request=POST /api/SysTaskOrderApproval/7/release) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,748 - logic_logger - INFO
..SysTaskOrderApproval[7] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[7] {State task_status: Claimed --release--> Queued} task_status:  [Claimed-->] Queued  (+15 not shown)
..SysTaskOrderApproval[7] {Formula claimed_by} task_status:  [Claimed-->] Queued, claimed_by:  [joe-->] None  (+14 not shown)
..SysTaskOrderApproval[7] {Formula claimed_on} task_status:  [Claimed-->] Queued, claimed_by:  [joe-->] None, claimed_on:  [2026-12-23 18:33:19.742819-->] None  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3460, at=18:33:19.749, user=joe, request=POST /api/SysTaskOrderApproval/7/release)   										 - 2026-12-23 18:33:19,749 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3460, at=18:33:19.749, user=joe, request=POST /api/SysTaskOrderApproval/7/release)   										 - 2026-12-23 18:33:19,749 - logic_logger - INFO
..SysTaskOrderApproval[7] {AfterFlush Event} task_status:  [Claimed-->] Queued, claimed_by:  [joe-->] None, claimed_on:  [2026-12-23 18:33:19.742819-->] None  (+13 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only the holder can approve ✅ (0.04 s)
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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    19. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    20. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    21. Constraint SysTaskOrderApproval.act_by_holder  
```
**Logic Log** in Scenario: Only the holder can approve (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a2f10, at=18:33:19.761, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,761 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ced34d0  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,762 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ced34d0  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,762 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced34d0  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,762 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2f10, at=18:33:19.762, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,762 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2f10, at=18:33:19.763, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,763 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced34d0  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,763 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3350, at=18:33:19.766, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,766 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 26, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10cf55950  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,766 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 26, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10cf55950  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,766 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 26, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10cf55950  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,766 - logic_logger - INFO
....Order[26] {Update - Adjusting order: item_count, amount_total} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cf33570  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,766 - logic_logger - INFO
......Customer[20] {Update - Adjusting customer: balance} id: 20, name: Test 1798079599757845000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cf00450  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,766 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3350, at=18:33:19.767, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,767 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3350, at=18:33:19.768, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,768 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cf33570  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,768 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3020, at=18:33:19.771, user=sam, request=POST /api/Order/26/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,771 - logic_logger - INFO
..Order[26] {Update - client} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10cf33110  session: 0x10c3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,771 - logic_logger - INFO
..Order[26] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cf33110  session: 0x10c3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,772 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 26 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 26 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 26 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.773667, reason: Order 26 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.773667, reason: Order 26 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.773667, reason: Order 26 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.773849, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3020, at=18:33:19.774, user=sam, request=POST /api/Order/26/submit)   										 - 2026-12-23 18:33:19,774 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3020, at=18:33:19.774, user=sam, request=POST /api/Order/26/submit)   										 - 2026-12-23 18:33:19,774 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cf33110  session: 0x10c3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,774 - logic_logger - INFO
....SysTaskOrderApproval[8] {AfterFlush Event} id: 8, order_id: 26, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.773667, reason: Order 26 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.773849, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a2e00, at=18:33:19.781, user=joe, request=POST /api/SysTaskOrderApproval/8/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,781 - logic_logger - INFO
..SysTaskOrderApproval[8] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[8] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[8] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[8] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.782399  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2e00, at=18:33:19.782, user=joe, request=POST /api/SysTaskOrderApproval/8/claim)   										 - 2026-12-23 18:33:19,782 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2e00, at=18:33:19.782, user=joe, request=POST /api/SysTaskOrderApproval/8/claim)   										 - 2026-12-23 18:33:19,782 - logic_logger - INFO
..SysTaskOrderApproval[8] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.782399  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a2e00, at=18:33:19.788, user=ann, request=POST /api/SysTaskOrderApproval/8/approve) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,788 - logic_logger - INFO
..SysTaskOrderApproval[8] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[8] {State task_status: Claimed --approve--> Approved} task_status:  [Claimed-->] Approved  (+15 not shown)
..SysTaskOrderApproval[8] {Formula decided_by} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann  (+14 not shown)
..SysTaskOrderApproval[8] {Formula decided_on} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann, decided_on:  [None-->] 2026-12-23 18:33:19.788995  (+13 not shown)
..SysTaskOrderApproval[8] {Formula decided_amount_total} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann, decided_on:  [None-->] 2026-12-23 18:33:19.788995, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
..SysTaskOrderApproval[8] {Constraint Failure (SysTaskOrderApproval.act_by_holder): Task 8: only the person who claimed it can act on it} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann, decided_on:  [None-->] 2026-12-23 18:33:19.788995, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    16. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    17. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    20. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    21. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    22. RowEvent SysTaskOrderApproval._request_order_decision() name: decide_order  
  SysTaskOrderFulfillment  
    23. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    24. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    25. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    26. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    27. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    28. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    29. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: Sales manager approves (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3460, at=18:33:19.796, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,796 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10cf331b0  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,797 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10cf331b0  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,797 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf331b0  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,797 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3460, at=18:33:19.797, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,797 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3460, at=18:33:19.798, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,798 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf331b0  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,798 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2cf0, at=18:33:19.800, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,800 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 27, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10cf017d0  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,800 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 27, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10cf017d0  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,801 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 27, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10cf017d0  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,801 - logic_logger - INFO
....Order[27] {Update - Adjusting order: item_count, amount_total} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cdc63f0  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,801 - logic_logger - INFO
......Customer[21] {Update - Adjusting customer: balance} id: 21, name: Test 1798079599792594000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cf0eed0  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,801 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2cf0, at=18:33:19.802, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,802 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2cf0, at=18:33:19.802, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,802 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cdc63f0  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,803 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ce00d10, at=18:33:19.806, user=sam, request=POST /api/Order/27/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,806 - logic_logger - INFO
..Order[27] {Update - client} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10ced28f0  session: 0x10ce00d10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,806 - logic_logger - INFO
..Order[27] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ced28f0  session: 0x10ce00d10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,806 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 27 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 27 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 27 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.808137, reason: Order 27 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.808137, reason: Order 27 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.808137, reason: Order 27 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.808320, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ce00d10, at=18:33:19.808, user=sam, request=POST /api/Order/27/submit)   										 - 2026-12-23 18:33:19,808 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ce00d10, at=18:33:19.808, user=sam, request=POST /api/Order/27/submit)   										 - 2026-12-23 18:33:19,808 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ced28f0  session: 0x10ce00d10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,808 - logic_logger - INFO
....SysTaskOrderApproval[9] {AfterFlush Event} id: 9, order_id: 27, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.808137, reason: Order 27 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.808320, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a2cf0, at=18:33:19.816, user=joe, request=POST /api/SysTaskOrderApproval/9/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,816 - logic_logger - INFO
..SysTaskOrderApproval[9] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[9] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[9] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[9] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.817389  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2cf0, at=18:33:19.817, user=joe, request=POST /api/SysTaskOrderApproval/9/claim)   										 - 2026-12-23 18:33:19,817 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2cf0, at=18:33:19.817, user=joe, request=POST /api/SysTaskOrderApproval/9/claim)   										 - 2026-12-23 18:33:19,817 - logic_logger - INFO
..SysTaskOrderApproval[9] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.817389  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a2f10, at=18:33:19.823, user=joe, request=POST /api/SysTaskOrderApproval/9/approve) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,823 - logic_logger - INFO
..SysTaskOrderApproval[9] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[9] {State task_status: Claimed --approve--> Approved} task_status:  [Claimed-->] Approved  (+15 not shown)
..SysTaskOrderApproval[9] {Formula decided_by} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[9] {Formula decided_on} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 18:33:19.823464  (+13 not shown)
..SysTaskOrderApproval[9] {Formula decided_amount_total} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 18:33:19.823464, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[27] {Update - approved on approval task 9} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10cf32c10  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,823 - logic_logger - INFO
....Order[27] {State order_status: Awaiting Approval --approve--> Ready to Ship} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1  row: 0x10cf32c10  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,824 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1a360  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,824 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 27 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1a360  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,824 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 27 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1a360  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,825 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 27 is ready to ship, created_by: joe, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1a360  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,825 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 27 is ready to ship, created_by: joe, created_on: 2026-12-23 18:33:19.825746, decided_by: None, decided_on: None  row: 0x10ce1a360  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,825 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2f10, at=18:33:19.825, user=joe, request=POST /api/SysTaskOrderApproval/9/approve)   										 - 2026-12-23 18:33:19,825 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2f10, at=18:33:19.826, user=joe, request=POST /api/SysTaskOrderApproval/9/approve)   										 - 2026-12-23 18:33:19,826 - logic_logger - INFO
..SysTaskOrderApproval[9] {AfterFlush Event} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 18:33:19.823464, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1  row: 0x10cf32c10  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,826 - logic_logger - INFO
......SysTaskOrderFulfillment[3] {AfterFlush Event} id: 3, order_id: 27, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 27 is ready to ship, created_by: joe, created_on: 2026-12-23 18:33:19.825746, decided_by: None, decided_on: None  row: 0x10ce1a360  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,826 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    16. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    17. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    20. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    21. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    22. Required SysTaskOrderApproval.reject_needs_reason decision_comment  
    23. RowEvent SysTaskOrderApproval._request_order_decision() name: decide_order  
```
**Logic Log** in Scenario: Reject without a reason is refused (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3350, at=18:33:19.859, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,859 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10cf06b70  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,860 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10cf06b70  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,860 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf06b70  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,860 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3350, at=18:33:19.860, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,860 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3350, at=18:33:19.861, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,861 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf06b70  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,861 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2cf0, at=18:33:19.863, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,863 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 28, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10ced9350  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,863 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 28, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10ced9350  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,864 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 28, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10ced9350  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,864 - logic_logger - INFO
....Order[28] {Update - Adjusting order: item_count, amount_total} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced2030  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,864 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test 1798079599855683000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cf0f250  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,864 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2cf0, at=18:33:19.865, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,865 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2cf0, at=18:33:19.866, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,866 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ced2030  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,866 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2690, at=18:33:19.869, user=sam, request=POST /api/Order/28/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,869 - logic_logger - INFO
..Order[28] {Update - client} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10ced2f30  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,869 - logic_logger - INFO
..Order[28] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ced2f30  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,869 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 28 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 28 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 28 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.871437, reason: Order 28 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.871437, reason: Order 28 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.871437, reason: Order 28 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.871621, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2690, at=18:33:19.871, user=sam, request=POST /api/Order/28/submit)   										 - 2026-12-23 18:33:19,871 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2690, at=18:33:19.872, user=sam, request=POST /api/Order/28/submit)   										 - 2026-12-23 18:33:19,872 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ced2f30  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,872 - logic_logger - INFO
....SysTaskOrderApproval[10] {AfterFlush Event} id: 10, order_id: 28, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.871437, reason: Order 28 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.871621, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a3f00, at=18:33:19.879, user=joe, request=POST /api/SysTaskOrderApproval/10/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,879 - logic_logger - INFO
..SysTaskOrderApproval[10] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[10] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[10] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[10] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.880170  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3f00, at=18:33:19.880, user=joe, request=POST /api/SysTaskOrderApproval/10/claim)   										 - 2026-12-23 18:33:19,880 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3f00, at=18:33:19.880, user=joe, request=POST /api/SysTaskOrderApproval/10/claim)   										 - 2026-12-23 18:33:19,880 - logic_logger - INFO
..SysTaskOrderApproval[10] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.880170  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a3020, at=18:33:19.885, user=joe, request=POST /api/SysTaskOrderApproval/10/reject) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,885 - logic_logger - INFO
..SysTaskOrderApproval[10] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[10] {State task_status: Claimed --reject--> Rejected} task_status:  [Claimed-->] Rejected  (+15 not shown)
..SysTaskOrderApproval[10] {Formula decided_by} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[10] {Formula decided_on} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 18:33:19.886309  (+13 not shown)
..SysTaskOrderApproval[10] {Formula decided_amount_total} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 18:33:19.886309, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
..SysTaskOrderApproval[10] {Required Failure (collected) (SysTaskOrderApproval.reject_needs_reason): Reject requires a reason: enter the Decision Comment first} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 18:33:19.886309, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[28] {Update - rejected on approval task 10} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10cf31090  session: 0x10c3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,886 - logic_logger - INFO
....Order[28] {State order_status: Awaiting Approval --reject--> Cancelled} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10cf31090  session: 0x10c3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,886 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test 1798079599855683000, balance:  [1500.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cf0f650  session: 0x10c3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,887 - logic_logger - INFO
..SysTaskOrderApproval[10] {Constraint Failures (collected): 1} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 18:33:19.886309, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales manager rejects with a reason ✅ (0.05 s)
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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    16. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    17. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    20. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    21. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    22. RowEvent SysTaskOrderApproval._request_order_decision() name: decide_order  
```
**Logic Log** in Scenario: Sales manager rejects with a reason (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a2f10, at=18:33:19.897, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,897 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10cf32030  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,897 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10cf32030  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,897 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf32030  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,897 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2f10, at=18:33:19.898, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,898 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2f10, at=18:33:19.898, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,898 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf32030  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,898 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a28b0, at=18:33:19.901, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,901 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 29, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10c0845d0  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,901 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 29, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10c0845d0  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,902 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 29, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10c0845d0  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,902 - logic_logger - INFO
....Order[29] {Update - Adjusting order: item_count, amount_total} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce009b0  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,902 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Test 1798079599893309000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cf84750  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,902 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a28b0, at=18:33:19.903, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,903 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a28b0, at=18:33:19.903, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,903 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce009b0  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,903 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5c050, at=18:33:19.907, user=sam, request=POST /api/Order/29/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,907 - logic_logger - INFO
..Order[29] {Update - client} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10ce011d0  session: 0x10cf5c050  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,907 - logic_logger - INFO
..Order[29] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ce011d0  session: 0x10cf5c050  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,907 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 29 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 29 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 29 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.909588, reason: Order 29 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.909588, reason: Order 29 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.909588, reason: Order 29 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.909784, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10cf5c050, at=18:33:19.909, user=sam, request=POST /api/Order/29/submit)   										 - 2026-12-23 18:33:19,909 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5c050, at=18:33:19.910, user=sam, request=POST /api/Order/29/submit)   										 - 2026-12-23 18:33:19,910 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ce011d0  session: 0x10cf5c050  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,910 - logic_logger - INFO
....SysTaskOrderApproval[11] {AfterFlush Event} id: 11, order_id: 29, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.909588, reason: Order 29 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.909784, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a3df0, at=18:33:19.917, user=joe, request=POST /api/SysTaskOrderApproval/11/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,917 - logic_logger - INFO
..SysTaskOrderApproval[11] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[11] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[11] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[11] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.918105  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3df0, at=18:33:19.918, user=joe, request=POST /api/SysTaskOrderApproval/11/claim)   										 - 2026-12-23 18:33:19,918 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3df0, at=18:33:19.918, user=joe, request=POST /api/SysTaskOrderApproval/11/claim)   										 - 2026-12-23 18:33:19,918 - logic_logger - INFO
..SysTaskOrderApproval[11] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.918105  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a3130, at=18:33:19.923, user=joe, request=PATCH /api/SysTaskOrderApproval/11/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,923 - logic_logger - INFO
..SysTaskOrderApproval[11] {Update - client} decision_comment:  [None-->] customer asked for too much  (+15 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3130, at=18:33:19.924, user=joe, request=PATCH /api/SysTaskOrderApproval/11/)   										 - 2026-12-23 18:33:19,924 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3130, at=18:33:19.924, user=joe, request=PATCH /api/SysTaskOrderApproval/11/)   										 - 2026-12-23 18:33:19,924 - logic_logger - INFO
..SysTaskOrderApproval[11] {AfterFlush Event} decision_comment:  [None-->] customer asked for too much  (+15 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a3df0, at=18:33:19.931, user=joe, request=POST /api/SysTaskOrderApproval/11/reject) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,931 - logic_logger - INFO
..SysTaskOrderApproval[11] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[11] {State task_status: Claimed --reject--> Rejected} task_status:  [Claimed-->] Rejected  (+15 not shown)
..SysTaskOrderApproval[11] {Formula decided_by} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[11] {Formula decided_on} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 18:33:19.932124  (+13 not shown)
..SysTaskOrderApproval[11] {Formula decided_amount_total} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 18:33:19.932124, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[29] {Update - rejected on approval task 11} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10cf31090  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,932 - logic_logger - INFO
....Order[29] {State order_status: Awaiting Approval --reject--> Cancelled} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10cf31090  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,932 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Test 1798079599893309000, balance:  [1500.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cee4950  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,932 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3df0, at=18:33:19.933, user=joe, request=POST /api/SysTaskOrderApproval/11/reject)   										 - 2026-12-23 18:33:19,933 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3df0, at=18:33:19.934, user=joe, request=POST /api/SysTaskOrderApproval/11/reject)   										 - 2026-12-23 18:33:19,934 - logic_logger - INFO
..SysTaskOrderApproval[11] {AfterFlush Event} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-23 18:33:19.932124, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10cf31090  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,934 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    19. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    20. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    21. Constraint SysTaskOrderApproval.claim_by_team  
```
**Logic Log** in Scenario: Approval not decided in time is escalated (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3020, at=18:33:19.950, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,950 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10cf31310  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,950 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10cf31310  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,950 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf31310  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,950 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3020, at=18:33:19.950, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,950 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3020, at=18:33:19.951, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:19,951 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf31310  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,951 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3350, at=18:33:19.954, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,954 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 30, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10c0866d0  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,954 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 30, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10c0866d0  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,954 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 30, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10c0866d0  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:19,954 - logic_logger - INFO
....Order[30] {Update - Adjusting order: item_count, amount_total} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce018b0  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,954 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: Test 1798079599945684000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cf02c50  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,955 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3350, at=18:33:19.956, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,956 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3350, at=18:33:19.956, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:19,956 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce018b0  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,956 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3020, at=18:33:19.959, user=sam, request=POST /api/Order/30/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,959 - logic_logger - INFO
..Order[30] {Update - client} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10cf332f0  session: 0x10c3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,959 - logic_logger - INFO
..Order[30] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cf332f0  session: 0x10c3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,960 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 30 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 30 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 30 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.961607, reason: Order 30 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.961607, reason: Order 30 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.961607, reason: Order 30 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.961789, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3020, at=18:33:19.961, user=sam, request=POST /api/Order/30/submit)   										 - 2026-12-23 18:33:19,961 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3020, at=18:33:19.962, user=sam, request=POST /api/Order/30/submit)   										 - 2026-12-23 18:33:19,962 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cf332f0  session: 0x10c3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:19,962 - logic_logger - INFO
....SysTaskOrderApproval[12] {AfterFlush Event} id: 12, order_id: 30, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:19.961607, reason: Order 30 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:19.961789, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a28b0, at=18:33:19.969, user=joe, request=POST /api/SysTaskOrderApproval/12/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,969 - logic_logger - INFO
..SysTaskOrderApproval[12] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[12] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[12] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[12] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.970278  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a28b0, at=18:33:19.970, user=joe, request=POST /api/SysTaskOrderApproval/12/claim)   										 - 2026-12-23 18:33:19,970 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a28b0, at=18:33:19.970, user=joe, request=POST /api/SysTaskOrderApproval/12/claim)   										 - 2026-12-23 18:33:19,970 - logic_logger - INFO
..SysTaskOrderApproval[12] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.970278  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a2f10, at=18:33:19.978, user=timer, run=approval_escalation@2026-12-23T18:33:19) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,978 - logic_logger - INFO
..SysTaskOrderApproval[12] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[12] {State task_status: Claimed --escalate--> Queued} task_status:  [Claimed-->] Queued  (+15 not shown)
..SysTaskOrderApproval[12] {Formula assigned_role} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director  (+14 not shown)
..SysTaskOrderApproval[12] {Formula respond_by} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-23 18:32:19.976461-->] 2026-12-25 18:33:19.979473  (+13 not shown)
..SysTaskOrderApproval[12] {Formula escalated_on} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-23 18:32:19.976461-->] 2026-12-25 18:33:19.979473, escalated_on:  [None-->] 2026-12-23 18:33:19.979602  (+12 not shown)
..SysTaskOrderApproval[12] {Formula claimed_by} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, claimed_by:  [joe-->] None, respond_by:  [2026-12-23 18:32:19.976461-->] 2026-12-25 18:33:19.979473, escalated_on:  [None-->] 2026-12-23 18:33:19.979602  (+11 not shown)
..SysTaskOrderApproval[12] {Formula claimed_on} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, claimed_by:  [joe-->] None, claimed_on:  [2026-12-23 18:33:19.970278-->] None, respond_by:  [2026-12-23 18:32:19.976461-->] 2026-12-25 18:33:19.979473, escalated_on:  [None-->] 2026-12-23 18:33:19.979602  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2f10, at=18:33:19.979, user=timer, run=approval_escalation@2026-12-23T18:33:19)   										 - 2026-12-23 18:33:19,979 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2f10, at=18:33:19.980, user=timer, run=approval_escalation@2026-12-23T18:33:19)   										 - 2026-12-23 18:33:19,980 - logic_logger - INFO
..SysTaskOrderApproval[12] {AfterFlush Event} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, claimed_by:  [joe-->] None, claimed_on:  [2026-12-23 18:33:19.970278-->] None, respond_by:  [2026-12-23 18:32:19.976461-->] 2026-12-25 18:33:19.979473, escalated_on:  [None-->] 2026-12-23 18:33:19.979602  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a3df0, at=18:33:19.996, user=joe, request=POST /api/SysTaskOrderApproval/12/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:19,996 - logic_logger - INFO
..SysTaskOrderApproval[12] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[12] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[12] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[12] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.997301  (+13 not shown)
..SysTaskOrderApproval[12] {Constraint Failure (SysTaskOrderApproval.claim_by_team): Task 12 is for the sales_director team} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:19.997301  (+13 not shown)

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    19. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    20. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    21. Constraint SysTaskOrderApproval.escalate_by_timer  
```
**Logic Log** in Scenario: A user cannot escalate (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3df0, at=18:33:20.017, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,017 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ce02c10  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,017 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ce02c10  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,017 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce02c10  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,018 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3df0, at=18:33:20.018, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,018 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3df0, at=18:33:20.019, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,019 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce02c10  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,019 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a28b0, at=18:33:20.021, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,021 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 31, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10cfa43d0  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,021 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 31, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10cfa43d0  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,022 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 31, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10cfa43d0  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,022 - logic_logger - INFO
....Order[31] {Update - Adjusting order: item_count, amount_total} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cf32d50  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,022 - logic_logger - INFO
......Customer[25] {Update - Adjusting customer: balance} id: 25, name: Test 1798079600013628000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cdcefd0  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,022 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a28b0, at=18:33:20.023, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,023 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a28b0, at=18:33:20.024, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,024 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cf32d50  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,024 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5c270, at=18:33:20.027, user=sam, request=POST /api/Order/31/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,027 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10cf31450  session: 0x10cf5c270  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,027 - logic_logger - INFO
..Order[31] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cf31450  session: 0x10cf5c270  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,028 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 31 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 31 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 31 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.029578, reason: Order 31 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.029578, reason: Order 31 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.029578, reason: Order 31 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:20.029757, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10cf5c270, at=18:33:20.029, user=sam, request=POST /api/Order/31/submit)   										 - 2026-12-23 18:33:20,029 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5c270, at=18:33:20.030, user=sam, request=POST /api/Order/31/submit)   										 - 2026-12-23 18:33:20,030 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cf31450  session: 0x10cf5c270  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,030 - logic_logger - INFO
....SysTaskOrderApproval[13] {AfterFlush Event} id: 13, order_id: 31, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.029578, reason: Order 31 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:20.029757, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10cf5c380, at=18:33:20.038, user=joe, request=PATCH /api/SysTaskOrderApproval/13/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,038 - logic_logger - INFO
..SysTaskOrderApproval[13] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[13] {State task_status: Queued --escalate--> Queued}   (+16 not shown)
..SysTaskOrderApproval[13] {Formula assigned_role} assigned_role:  [sales_manager-->] sales_director  (+15 not shown)
..SysTaskOrderApproval[13] {Formula respond_by} assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-25 18:33:20.029578-->] 2026-12-25 18:33:20.038625  (+14 not shown)
..SysTaskOrderApproval[13] {Formula escalated_on} assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-25 18:33:20.029578-->] 2026-12-25 18:33:20.038625, escalated_on:  [None-->] 2026-12-23 18:33:20.038768  (+13 not shown)
..SysTaskOrderApproval[13] {Constraint Failure (SysTaskOrderApproval.escalate_by_timer): Task 13: escalation is done by the timer, when Respond By passes} assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-25 18:33:20.029578-->] 2026-12-25 18:33:20.038625, escalated_on:  [None-->] 2026-12-23 18:33:20.038768  (+13 not shown)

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    19. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    20. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    21. Constraint SysTaskOrderApproval.withdraw_on_cancel  
```
**Logic Log** in Scenario: A user cannot withdraw an approval task (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a2690, at=18:33:20.047, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,047 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10cf32670  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,047 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10cf32670  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,047 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf32670  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,047 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2690, at=18:33:20.048, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,048 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2690, at=18:33:20.048, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,048 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf32670  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,048 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5c490, at=18:33:20.051, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,051 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 32, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10cf0d450  session: 0x10cf5c490  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,051 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 32, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10cf0d450  session: 0x10cf5c490  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,051 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 32, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10cf0d450  session: 0x10cf5c490  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,051 - logic_logger - INFO
....Order[32] {Update - Adjusting order: item_count, amount_total} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce03c50  session: 0x10cf5c490  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,052 - logic_logger - INFO
......Customer[26] {Update - Adjusting customer: balance} id: 26, name: Test 1798079600042408000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cdcf3d0  session: 0x10cf5c490  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,052 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5c490, at=18:33:20.053, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,053 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5c490, at=18:33:20.053, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,053 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce03c50  session: 0x10cf5c490  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,053 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5c8d0, at=18:33:20.056, user=sam, request=POST /api/Order/32/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,057 - logic_logger - INFO
..Order[32] {Update - client} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10ce02f30  session: 0x10cf5c8d0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,057 - logic_logger - INFO
..Order[32] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ce02f30  session: 0x10cf5c8d0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,057 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 32 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 32 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 32 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.058950, reason: Order 32 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.058950, reason: Order 32 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.058950, reason: Order 32 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:20.059133, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10cf5c8d0, at=18:33:20.059, user=sam, request=POST /api/Order/32/submit)   										 - 2026-12-23 18:33:20,059 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5c8d0, at=18:33:20.059, user=sam, request=POST /api/Order/32/submit)   										 - 2026-12-23 18:33:20,059 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ce02f30  session: 0x10cf5c8d0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,059 - logic_logger - INFO
....SysTaskOrderApproval[14] {AfterFlush Event} id: 14, order_id: 32, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.058950, reason: Order 32 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:20.059133, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10cf5c9e0, at=18:33:20.067, user=joe, request=PATCH /api/SysTaskOrderApproval/14/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,067 - logic_logger - INFO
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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    9. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    19. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    20. Constraint SysTaskOrderApproval.holder_by_action  
```
**Logic Log** in Scenario: Claimed By cannot be set by hand (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a2690, at=18:33:20.075, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,075 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10befe990  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,075 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10befe990  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,075 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10befe990  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,075 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2690, at=18:33:20.075, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,076 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2690, at=18:33:20.076, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,076 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10befe990  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,076 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3460, at=18:33:20.079, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,079 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 33, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10cf01e50  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,079 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 33, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10cf01e50  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,079 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 33, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10cf01e50  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,079 - logic_logger - INFO
....Order[33] {Update - Adjusting order: item_count, amount_total} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce03390  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,079 - logic_logger - INFO
......Customer[27] {Update - Adjusting customer: balance} id: 27, name: Test 1798079600070899000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cf0fd50  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,080 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3460, at=18:33:20.080, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,080 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3460, at=18:33:20.081, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,081 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce03390  session: 0x10c3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,081 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3df0, at=18:33:20.084, user=sam, request=POST /api/Order/33/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,084 - logic_logger - INFO
..Order[33] {Update - client} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10ce039d0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,084 - logic_logger - INFO
..Order[33] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ce039d0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,085 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 33 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 33 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 33 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.086574, reason: Order 33 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.086574, reason: Order 33 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.086574, reason: Order 33 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:20.086751, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3df0, at=18:33:20.086, user=sam, request=POST /api/Order/33/submit)   										 - 2026-12-23 18:33:20,086 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3df0, at=18:33:20.087, user=sam, request=POST /api/Order/33/submit)   										 - 2026-12-23 18:33:20,087 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10ce039d0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,087 - logic_logger - INFO
....SysTaskOrderApproval[15] {AfterFlush Event} id: 15, order_id: 33, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.086574, reason: Order 33 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:20.086751, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10cf5cf30, at=18:33:20.094, user=ann, request=PATCH /api/SysTaskOrderApproval/15/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,094 - logic_logger - INFO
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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.unit_price as Copy(product.unit_price)  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    7. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    8. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    9. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    10. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    11. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    12. Constraint SysTaskOrderApproval.created_by_rule  
    13. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    16. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    18. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: An approval task cannot be created directly (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cf5c7c0, at=18:33:20.102, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,102 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ced3750  session: 0x10cf5c7c0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,102 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ced3750  session: 0x10cf5c7c0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,102 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced3750  session: 0x10cf5c7c0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,102 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5c7c0, at=18:33:20.103, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,103 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5c7c0, at=18:33:20.103, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,103 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ced3750  session: 0x10cf5c7c0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,103 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3df0, at=18:33:20.106, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,106 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 34, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cf867d0  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,106 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 34, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cf867d0  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,107 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 34, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cf867d0  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,107 - logic_logger - INFO
....Order[34] {Update - Adjusting order: item_count, amount_total} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce01950  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,107 - logic_logger - INFO
......Customer[28] {Update - Adjusting customer: balance} id: 28, name: Test 1798079600098194000, balance:  [0E-10-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ceda6d0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,107 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3df0, at=18:33:20.108, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,108 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3df0, at=18:33:20.109, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,109 - logic_logger - INFO
....Order[34] {AfterFlush Event} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce01950  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,109 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3460, at=18:33:20.111, user=joe, request=POST /api/SysTaskOrderApproval/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,111 - logic_logger - INFO
..SysTaskOrderApproval[None] {Insert - client} order_id: 34  (+15 not shown)
..SysTaskOrderApproval[None] {server_defaults: task_status } order_id: 34, task_status: Queued  (+14 not shown)
..SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} order_id: 34, task_status: Queued, created_amount_total: 300.0000000000  (+13 not shown)
..SysTaskOrderApproval[None] {Formula assigned_role} order_id: 34, task_status: Queued, assigned_role: sales_manager, created_amount_total: 300.0000000000  (+12 not shown)
..SysTaskOrderApproval[None] {Formula respond_by} order_id: 34, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.112695, created_amount_total: 300.0000000000  (+11 not shown)
..SysTaskOrderApproval[None] {Formula created_by} order_id: 34, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.112695, created_by: joe, created_amount_total: 300.0000000000  (+10 not shown)
..SysTaskOrderApproval[None] {Formula created_on} order_id: 34, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.112695, created_by: joe, created_on: 2026-12-23 18:33:20.112869, created_amount_total: 300.0000000000  (+9 not shown)
..SysTaskOrderApproval[None] {Constraint Failure (SysTaskOrderApproval.created_by_rule): An approval task is created when its Order is submitted, not directly} order_id: 34, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.112695, created_by: joe, created_on: 2026-12-23 18:33:20.112869, created_amount_total: 300.0000000000  (+9 not shown)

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
    7. Constraint Order.decided_on_task  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    16. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    17. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    20. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: An Order cannot be approved directly (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cf5cc00, at=18:33:20.120, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,120 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ce02d50  session: 0x10cf5cc00  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,120 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ce02d50  session: 0x10cf5cc00  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,120 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce02d50  session: 0x10cf5cc00  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,120 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5cc00, at=18:33:20.120, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,120 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5cc00, at=18:33:20.121, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,121 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce02d50  session: 0x10cf5cc00  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,121 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5ce20, at=18:33:20.123, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,123 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 35, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10cf0e7d0  session: 0x10cf5ce20  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,123 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 35, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10cf0e7d0  session: 0x10cf5ce20  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,124 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 35, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10cf0e7d0  session: 0x10cf5ce20  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,124 - logic_logger - INFO
....Order[35] {Update - Adjusting order: item_count, amount_total} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb0d70  session: 0x10cf5ce20  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,124 - logic_logger - INFO
......Customer[29] {Update - Adjusting customer: balance} id: 29, name: Test 1798079600115982000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cee6ed0  session: 0x10cf5ce20  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,124 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5ce20, at=18:33:20.125, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,125 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5ce20, at=18:33:20.126, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,126 - logic_logger - INFO
....Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb0d70  session: 0x10cf5ce20  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,126 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5c9e0, at=18:33:20.129, user=sam, request=POST /api/Order/35/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,129 - logic_logger - INFO
..Order[35] {Update - client} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10cfb0190  session: 0x10cf5c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,129 - logic_logger - INFO
..Order[35] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cfb0190  session: 0x10cf5c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,129 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 35 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 35 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 35 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.131308, reason: Order 35 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.131308, reason: Order 35 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.131308, reason: Order 35 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:20.131491, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10cf5c9e0, at=18:33:20.131, user=sam, request=POST /api/Order/35/submit)   										 - 2026-12-23 18:33:20,131 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5c9e0, at=18:33:20.132, user=sam, request=POST /api/Order/35/submit)   										 - 2026-12-23 18:33:20,132 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cfb0190  session: 0x10cf5c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,132 - logic_logger - INFO
....SysTaskOrderApproval[16] {AfterFlush Event} id: 16, order_id: 35, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.131308, reason: Order 35 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:20.131491, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10cf5c270, at=18:33:20.137, user=joe, request=PATCH /api/Order/35/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,137 - logic_logger - INFO
..Order[35] {Update - client} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10cfb19f0  session: 0x10cf5c270  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,137 - logic_logger - INFO
..Order[35] {State order_status: Awaiting Approval --approve--> Ready to Ship} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1  row: 0x10cfb19f0  session: 0x10cf5c270  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,137 - logic_logger - INFO
..Order[35] {Constraint Failure (Order.decided_on_task): Order 35: Approve and Reject are done on its approval task, by a sales manager} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1  row: 0x10cfb19f0  session: 0x10cf5c270  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,137 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.unit_price as Copy(product.unit_price)  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: A new Order is Started (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3ac0, at=18:33:20.146, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,146 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ce00190  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,146 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ce00190  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,146 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce00190  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,146 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3ac0, at=18:33:20.147, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,147 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3ac0, at=18:33:20.147, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,147 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce00190  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,147 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3df0, at=18:33:20.150, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,150 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 36, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cf0d1d0  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,150 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 36, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cf0d1d0  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,150 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 36, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cf0d1d0  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,150 - logic_logger - INFO
....Order[36] {Update - Adjusting order: item_count, amount_total} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce004b0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,151 - logic_logger - INFO
......Customer[30] {Update - Adjusting customer: balance} id: 30, name: Test 1798079600142381000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cf029d0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,151 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3df0, at=18:33:20.152, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,152 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3df0, at=18:33:20.152, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,152 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce004b0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,152 - logic_logger - INFO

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
Logic Phase:		ROW LOGIC		(session=0x10cf5d480, at=18:33:20.164, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,164 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10cf32df0  session: 0x10cf5d480  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,164 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10cf32df0  session: 0x10cf5d480  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,164 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf32df0  session: 0x10cf5d480  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,164 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5d480, at=18:33:20.165, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,165 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5d480, at=18:33:20.165, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,165 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf32df0  session: 0x10cf5d480  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,165 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5c270, at=18:33:20.168, user=sam, request=POST /api/Order/37/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,168 - logic_logger - INFO
..Order[37] {Update - client} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status: Started, item_count: 0  row: 0x10cfb2210  session: 0x10cf5c270  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,168 - logic_logger - INFO
..Order[37] {State order_status: Started --submit--> Ready to Ship} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status:  [Started-->] Ready to Ship, item_count: 0  row: 0x10cfb2210  session: 0x10cf5c270  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,169 - logic_logger - INFO
..Order[37] {Constraint Failure (Order.submit_needs_items): Order 37 has no Items: add one before Submit} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status:  [Started-->] Ready to Ship, item_count: 0  row: 0x10cfb2210  session: 0x10cf5c270  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,169 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. State Rule Order.order_status (action: order_action)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    9. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    10. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    11. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    14. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: Submitting an Order of exactly 1,000 needs no approval (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a28b0, at=18:33:20.180, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,180 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10c30b890  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,180 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10c30b890  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,180 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c30b890  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,180 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a28b0, at=18:33:20.181, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,181 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a28b0, at=18:33:20.181, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,181 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c30b890  session: 0x10c3a28b0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,181 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3ac0, at=18:33:20.184, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,184 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 38, product_id: 6, quantity: 5, amount: None, unit_price: None  row: 0x10ced9350  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,184 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 38, product_id: 6, quantity: 5, amount: None, unit_price: 200.0000000000  row: 0x10ced9350  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,184 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 38, product_id: 6, quantity: 5, amount: 1000.0000000000, unit_price: 200.0000000000  row: 0x10ced9350  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,184 - logic_logger - INFO
....Order[38] {Update - Adjusting order: item_count, amount_total} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce03ed0  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,184 - logic_logger - INFO
......Customer[32] {Update - Adjusting customer: balance} id: 32, name: Test 1798079600175551000, balance:  [0E-10-->] 1000.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cf019d0  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,185 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3ac0, at=18:33:20.185, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,185 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3ac0, at=18:33:20.186, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,186 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ce03ed0  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,186 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3020, at=18:33:20.189, user=sam, request=POST /api/Order/38/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,189 - logic_logger - INFO
..Order[38] {Update - client} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status: Started, item_count: 1  row: 0x10ce02df0  session: 0x10c3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,189 - logic_logger - INFO
..Order[38] {State order_status: Started --submit--> Ready to Ship} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ce02df0  session: 0x10c3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,190 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,190 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 38 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,191 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 38 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,191 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 38 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,191 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 38 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.191596, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,191 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3020, at=18:33:20.191, user=sam, request=POST /api/Order/38/submit)   										 - 2026-12-23 18:33:20,191 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3020, at=18:33:20.192, user=sam, request=POST /api/Order/38/submit)   										 - 2026-12-23 18:33:20,192 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ce02df0  session: 0x10c3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,192 - logic_logger - INFO
....SysTaskOrderFulfillment[4] {AfterFlush Event} id: 4, order_id: 38, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 38 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.191596, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,192 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. State Rule Order.order_status (action: order_action)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    9. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    10. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    11. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    12. RowEvent SysTaskOrderFulfillment._request_order_ship() name: ship_order  
  [...]  
    13. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    16. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    17. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: Warehouse ships an Order (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3130, at=18:33:20.208, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,208 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ce01770  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,208 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ce01770  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,208 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce01770  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,208 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3130, at=18:33:20.209, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,209 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3130, at=18:33:20.209, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,209 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce01770  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,209 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2cf0, at=18:33:20.212, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,212 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 39, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cee5ed0  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,212 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 39, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cee5ed0  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,212 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 39, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cee5ed0  session: 0x10c3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,212 - logic_logger - INFO
....Order[39] {Update - Adjusting order: item_count, amount_total} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb8cd0  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,213 - logic_logger - INFO
......Customer[33] {Update - Adjusting customer: balance} id: 33, name: Test 1798079600204304000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cfa65d0  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,213 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2cf0, at=18:33:20.214, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,214 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2cf0, at=18:33:20.214, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,214 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb8cd0  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,214 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5c380, at=18:33:20.218, user=sam, request=POST /api/Order/39/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,218 - logic_logger - INFO
..Order[39] {Update - client} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10ce019f0  session: 0x10cf5c380  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,218 - logic_logger - INFO
..Order[39] {State order_status: Started --submit--> Ready to Ship} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ce019f0  session: 0x10cf5c380  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,218 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b280  session: 0x10cf5c380  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,219 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b280  session: 0x10cf5c380  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,219 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b280  session: 0x10cf5c380  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,219 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b280  session: 0x10cf5c380  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,219 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.219876, decided_by: None, decided_on: None  row: 0x10ce1b280  session: 0x10cf5c380  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,219 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5c380, at=18:33:20.220, user=sam, request=POST /api/Order/39/submit)   										 - 2026-12-23 18:33:20,220 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5c380, at=18:33:20.220, user=sam, request=POST /api/Order/39/submit)   										 - 2026-12-23 18:33:20,220 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ce019f0  session: 0x10cf5c380  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,220 - logic_logger - INFO
....SysTaskOrderFulfillment[5] {AfterFlush Event} id: 5, order_id: 39, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.219876, decided_by: None, decided_on: None  row: 0x10ce1b280  session: 0x10cf5c380  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,220 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3240, at=18:33:20.227, user=wes, request=POST /api/SysTaskOrderFulfillment/5/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,227 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Update - client} id: 5, order_id: 39, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.219876, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a3240  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,227 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {State task_status: Queued --claim--> Claimed} id: 5, order_id: 39, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.219876, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a3240  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,227 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Formula claimed_by} id: 5, order_id: 39, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.219876, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a3240  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,227 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Formula claimed_on} id: 5, order_id: 39, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 18:33:20.227749, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.219876, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a3240  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,227 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3240, at=18:33:20.227, user=wes, request=POST /api/SysTaskOrderFulfillment/5/claim)   										 - 2026-12-23 18:33:20,227 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3240, at=18:33:20.228, user=wes, request=POST /api/SysTaskOrderFulfillment/5/claim)   										 - 2026-12-23 18:33:20,228 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {AfterFlush Event} id: 5, order_id: 39, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 18:33:20.227749, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.219876, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a3240  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,228 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2cf0, at=18:33:20.235, user=wes, request=POST /api/SysTaskOrderFulfillment/5/ship) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,235 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Update - client} id: 5, order_id: 39, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.227749, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.219876, decided_by: None, decided_on: None  row: 0x10ce1b330  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,235 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {State task_status: Claimed --ship--> Shipped} id: 5, order_id: 39, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.227749, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.219876, decided_by: None, decided_on: None  row: 0x10ce1b330  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,235 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Formula decided_by} id: 5, order_id: 39, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.227749, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.219876, decided_by:  [None-->] wes, decided_on: None  row: 0x10ce1b330  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,235 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Formula decided_on} id: 5, order_id: 39, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.227749, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.219876, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-23 18:33:20.235994  row: 0x10ce1b330  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,236 - logic_logger - INFO
....Order[39] {Update - shipped on fulfillment task 5} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10cf33110  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,236 - logic_logger - INFO
....Order[39] {State order_status: Ready to Ship --ship--> Shipped} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10cf33110  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,236 - logic_logger - INFO
....Order[39] {Formula date_shipped} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped:  [None-->] 2026-12-23, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10cf33110  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,236 - logic_logger - INFO
......Customer[33] {Update - Adjusting customer: balance} id: 33, name: Test 1798079600204304000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ceda250  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,236 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2cf0, at=18:33:20.237, user=wes, request=POST /api/SysTaskOrderFulfillment/5/ship)   										 - 2026-12-23 18:33:20,237 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2cf0, at=18:33:20.238, user=wes, request=POST /api/SysTaskOrderFulfillment/5/ship)   										 - 2026-12-23 18:33:20,238 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {AfterFlush Event} id: 5, order_id: 39, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.227749, reason: Order 39 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.219876, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-23 18:33:20.235994  row: 0x10ce1b330  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,238 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped:  [None-->] 2026-12-23, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10cf33110  session: 0x10c3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,238 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. State Rule Order.order_status (action: order_action)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    9. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    10. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    11. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
  [...]  
    12. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    15. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: Warehouse releases a claimed task (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3240, at=18:33:20.255, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,255 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ce03b10  session: 0x10c3a3240  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,255 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ce03b10  session: 0x10c3a3240  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,255 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce03b10  session: 0x10c3a3240  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,255 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3240, at=18:33:20.256, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,256 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3240, at=18:33:20.256, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,256 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce03b10  session: 0x10c3a3240  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,256 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2f10, at=18:33:20.259, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,259 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 40, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10c1f2f50  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,259 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 40, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10c1f2f50  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,260 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 40, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10c1f2f50  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,260 - logic_logger - INFO
....Order[40] {Update - Adjusting order: item_count, amount_total} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb9270  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,260 - logic_logger - INFO
......Customer[34] {Update - Adjusting customer: balance} id: 34, name: Test 1798079600251633000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cf87c50  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,260 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2f10, at=18:33:20.261, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,261 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2f10, at=18:33:20.261, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,261 - logic_logger - INFO
....Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb9270  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,262 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3ac0, at=18:33:20.265, user=sam, request=POST /api/Order/40/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,265 - logic_logger - INFO
..Order[40] {Update - client} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10cfb98b0  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,265 - logic_logger - INFO
..Order[40] {State order_status: Started --submit--> Ready to Ship} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10cfb98b0  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,265 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,266 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,266 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,266 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,266 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.266899, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,266 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3ac0, at=18:33:20.267, user=sam, request=POST /api/Order/40/submit)   										 - 2026-12-23 18:33:20,267 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3ac0, at=18:33:20.267, user=sam, request=POST /api/Order/40/submit)   										 - 2026-12-23 18:33:20,267 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10cfb98b0  session: 0x10c3a3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,267 - logic_logger - INFO
....SysTaskOrderFulfillment[6] {AfterFlush Event} id: 6, order_id: 40, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.266899, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,267 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a28b0, at=18:33:20.274, user=wes, request=POST /api/SysTaskOrderFulfillment/6/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,274 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Update - client} id: 6, order_id: 40, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.266899, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,274 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {State task_status: Queued --claim--> Claimed} id: 6, order_id: 40, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.266899, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,274 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Formula claimed_by} id: 6, order_id: 40, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.266899, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,274 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Formula claimed_on} id: 6, order_id: 40, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 18:33:20.274759, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.266899, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,274 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a28b0, at=18:33:20.274, user=wes, request=POST /api/SysTaskOrderFulfillment/6/claim)   										 - 2026-12-23 18:33:20,274 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a28b0, at=18:33:20.275, user=wes, request=POST /api/SysTaskOrderFulfillment/6/claim)   										 - 2026-12-23 18:33:20,275 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {AfterFlush Event} id: 6, order_id: 40, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 18:33:20.274759, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.266899, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,275 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2690, at=18:33:20.280, user=wes, request=POST /api/SysTaskOrderFulfillment/6/release) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,280 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Update - client} id: 6, order_id: 40, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.274759, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.266899, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,280 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {State task_status: Claimed --release--> Queued} id: 6, order_id: 40, task_status:  [Claimed-->] Queued, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.274759, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.266899, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,280 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Formula claimed_by} id: 6, order_id: 40, task_status:  [Claimed-->] Queued, assigned_role: warehouse, claimed_by:  [wes-->] None, claimed_on: 2026-12-23 18:33:20.274759, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.266899, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,280 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Formula claimed_on} id: 6, order_id: 40, task_status:  [Claimed-->] Queued, assigned_role: warehouse, claimed_by:  [wes-->] None, claimed_on:  [2026-12-23 18:33:20.274759-->] None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.266899, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,280 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2690, at=18:33:20.280, user=wes, request=POST /api/SysTaskOrderFulfillment/6/release)   										 - 2026-12-23 18:33:20,280 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2690, at=18:33:20.280, user=wes, request=POST /api/SysTaskOrderFulfillment/6/release)   										 - 2026-12-23 18:33:20,280 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {AfterFlush Event} id: 6, order_id: 40, task_status:  [Claimed-->] Queued, assigned_role: warehouse, claimed_by:  [wes-->] None, claimed_on:  [2026-12-23 18:33:20.274759-->] None, reason: Order 40 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.266899, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,280 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. State Rule Order.order_status (action: order_action)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    9. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    10. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    11. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    12. Constraint SysTaskOrderFulfillment.claim_by_team  
  [...]  
    13. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    16. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    17. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: Sales cannot claim a warehouse task (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3130, at=18:33:20.291, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,292 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ce034d0  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,292 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ce034d0  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,292 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce034d0  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,292 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3130, at=18:33:20.292, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,292 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3130, at=18:33:20.293, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,293 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce034d0  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,293 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3350, at=18:33:20.295, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,295 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 41, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cfa6d50  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,295 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 41, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cfa6d50  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,296 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 41, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cfa6d50  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,296 - logic_logger - INFO
....Order[41] {Update - Adjusting order: item_count, amount_total} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb89b0  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,296 - logic_logger - INFO
......Customer[35] {Update - Adjusting customer: balance} id: 35, name: Test 1798079600287790000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cf0f6d0  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,296 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3350, at=18:33:20.297, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,297 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3350, at=18:33:20.298, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,298 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb89b0  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,298 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5d260, at=18:33:20.301, user=sam, request=POST /api/Order/41/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,301 - logic_logger - INFO
..Order[41] {Update - client} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10ced1630  session: 0x10cf5d260  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,301 - logic_logger - INFO
..Order[41] {State order_status: Started --submit--> Ready to Ship} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ced1630  session: 0x10cf5d260  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,302 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10cf5d260  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,302 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10cf5d260  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,302 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10cf5d260  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,303 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10cf5d260  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,303 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.303429, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10cf5d260  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,303 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5d260, at=18:33:20.303, user=sam, request=POST /api/Order/41/submit)   										 - 2026-12-23 18:33:20,303 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5d260, at=18:33:20.304, user=sam, request=POST /api/Order/41/submit)   										 - 2026-12-23 18:33:20,304 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ced1630  session: 0x10cf5d260  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,304 - logic_logger - INFO
....SysTaskOrderFulfillment[7] {AfterFlush Event} id: 7, order_id: 41, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.303429, decided_by: None, decided_on: None  row: 0x10ce1b1d0  session: 0x10cf5d260  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,304 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3350, at=18:33:20.311, user=sam, request=POST /api/SysTaskOrderFulfillment/7/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,311 - logic_logger - INFO
..SysTaskOrderFulfillment[7] {Update - client} id: 7, order_id: 41, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.303429, decided_by: None, decided_on: None  row: 0x10ce1bcd0  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,311 - logic_logger - INFO
..SysTaskOrderFulfillment[7] {State task_status: Queued --claim--> Claimed} id: 7, order_id: 41, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.303429, decided_by: None, decided_on: None  row: 0x10ce1bcd0  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,311 - logic_logger - INFO
..SysTaskOrderFulfillment[7] {Formula claimed_by} id: 7, order_id: 41, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] sam, claimed_on: None, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.303429, decided_by: None, decided_on: None  row: 0x10ce1bcd0  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,311 - logic_logger - INFO
..SysTaskOrderFulfillment[7] {Formula claimed_on} id: 7, order_id: 41, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] sam, claimed_on:  [None-->] 2026-12-23 18:33:20.311575, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.303429, decided_by: None, decided_on: None  row: 0x10ce1bcd0  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,311 - logic_logger - INFO
..SysTaskOrderFulfillment[7] {Constraint Failure (SysTaskOrderFulfillment.claim_by_team): Task 7 is for the warehouse team} id: 7, order_id: 41, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] sam, claimed_on:  [None-->] 2026-12-23 18:33:20.311575, reason: Order 41 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.303429, decided_by: None, decided_on: None  row: 0x10ce1bcd0  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,311 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. State Rule Order.order_status (action: order_action)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    9. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    10. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    11. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
  [...]  
    12. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    15. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    17. Constraint SysTaskOrderFulfillment.act_by_holder  
```
**Logic Log** in Scenario: Only the holder can ship (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a2690, at=18:33:20.319, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,319 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ce01d10  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,319 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ce01d10  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,319 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce01d10  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,319 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2690, at=18:33:20.319, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,319 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2690, at=18:33:20.320, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,320 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce01d10  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,320 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3df0, at=18:33:20.323, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,323 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 42, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ced91d0  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,323 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 42, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ced91d0  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,323 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 42, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ced91d0  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,323 - logic_logger - INFO
....Order[42] {Update - Adjusting order: item_count, amount_total} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb8c30  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,323 - logic_logger - INFO
......Customer[36] {Update - Adjusting customer: balance} id: 36, name: Test 1798079600315052000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cfa42d0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,324 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3df0, at=18:33:20.324, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,324 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3df0, at=18:33:20.325, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,325 - logic_logger - INFO
....Order[42] {AfterFlush Event} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb8c30  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,325 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5c5a0, at=18:33:20.328, user=sam, request=POST /api/Order/42/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,328 - logic_logger - INFO
..Order[42] {Update - client} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10cfb9090  session: 0x10cf5c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,328 - logic_logger - INFO
..Order[42] {State order_status: Started --submit--> Ready to Ship} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10cfb9090  session: 0x10cf5c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,329 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10cfd4260  session: 0x10cf5c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,329 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10cfd4260  session: 0x10cf5c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,329 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10cfd4260  session: 0x10cf5c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,330 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10cfd4260  session: 0x10cf5c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,330 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.330426, decided_by: None, decided_on: None  row: 0x10cfd4260  session: 0x10cf5c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,330 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5c5a0, at=18:33:20.330, user=sam, request=POST /api/Order/42/submit)   										 - 2026-12-23 18:33:20,330 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5c5a0, at=18:33:20.331, user=sam, request=POST /api/Order/42/submit)   										 - 2026-12-23 18:33:20,331 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10cfb9090  session: 0x10cf5c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,331 - logic_logger - INFO
....SysTaskOrderFulfillment[8] {AfterFlush Event} id: 8, order_id: 42, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.330426, decided_by: None, decided_on: None  row: 0x10cfd4260  session: 0x10cf5c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,331 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3df0, at=18:33:20.338, user=wes, request=POST /api/SysTaskOrderFulfillment/8/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,338 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Update - client} id: 8, order_id: 42, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.330426, decided_by: None, decided_on: None  row: 0x10ce1b800  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,338 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {State task_status: Queued --claim--> Claimed} id: 8, order_id: 42, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.330426, decided_by: None, decided_on: None  row: 0x10ce1b800  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,338 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Formula claimed_by} id: 8, order_id: 42, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.330426, decided_by: None, decided_on: None  row: 0x10ce1b800  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,339 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Formula claimed_on} id: 8, order_id: 42, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 18:33:20.339059, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.330426, decided_by: None, decided_on: None  row: 0x10ce1b800  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,339 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3df0, at=18:33:20.339, user=wes, request=POST /api/SysTaskOrderFulfillment/8/claim)   										 - 2026-12-23 18:33:20,339 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3df0, at=18:33:20.339, user=wes, request=POST /api/SysTaskOrderFulfillment/8/claim)   										 - 2026-12-23 18:33:20,339 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {AfterFlush Event} id: 8, order_id: 42, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 18:33:20.339059, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.330426, decided_by: None, decided_on: None  row: 0x10ce1b800  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,339 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2690, at=18:33:20.345, user=kim, request=POST /api/SysTaskOrderFulfillment/8/ship) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,345 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Update - client} id: 8, order_id: 42, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.339059, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.330426, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,345 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {State task_status: Claimed --ship--> Shipped} id: 8, order_id: 42, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.339059, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.330426, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,346 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Formula decided_by} id: 8, order_id: 42, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.339059, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.330426, decided_by:  [None-->] kim, decided_on: None  row: 0x10ce1b540  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,346 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Formula decided_on} id: 8, order_id: 42, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.339059, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.330426, decided_by:  [None-->] kim, decided_on:  [None-->] 2026-12-23 18:33:20.346141  row: 0x10ce1b540  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,346 - logic_logger - INFO
..SysTaskOrderFulfillment[8] {Constraint Failure (SysTaskOrderFulfillment.act_by_holder): Task 8: only the person who claimed it can act on it} id: 8, order_id: 42, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.339059, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.330426, decided_by:  [None-->] kim, decided_on:  [None-->] 2026-12-23 18:33:20.346141  row: 0x10ce1b540  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,346 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. State Rule Order.order_status (action: order_action)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. Constraint Order.ship_on_task  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    10. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    15. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: An Order cannot be shipped directly (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3130, at=18:33:20.355, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,355 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10cf32b70  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,355 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10cf32b70  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,355 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf32b70  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,356 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3130, at=18:33:20.356, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,356 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3130, at=18:33:20.356, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,356 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cf32b70  session: 0x10c3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,356 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5d040, at=18:33:20.359, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,359 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 43, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cee7b50  session: 0x10cf5d040  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,359 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 43, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cee7b50  session: 0x10cf5d040  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,360 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 43, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cee7b50  session: 0x10cf5d040  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,360 - logic_logger - INFO
....Order[43] {Update - Adjusting order: item_count, amount_total} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb9950  session: 0x10cf5d040  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,360 - logic_logger - INFO
......Customer[37] {Update - Adjusting customer: balance} id: 37, name: Test 1798079600351769000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cf03a50  session: 0x10cf5d040  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,360 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5d040, at=18:33:20.361, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,361 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5d040, at=18:33:20.361, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,361 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb9950  session: 0x10cf5d040  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,361 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5c5a0, at=18:33:20.365, user=sam, request=POST /api/Order/43/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,365 - logic_logger - INFO
..Order[43] {Update - client} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10cfb8eb0  session: 0x10cf5c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,365 - logic_logger - INFO
..Order[43] {State order_status: Started --submit--> Ready to Ship} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10cfb8eb0  session: 0x10cf5c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,365 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10cfd4310  session: 0x10cf5c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,366 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10cfd4310  session: 0x10cf5c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,366 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10cfd4310  session: 0x10cf5c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,366 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10cfd4310  session: 0x10cf5c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,366 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.366821, decided_by: None, decided_on: None  row: 0x10cfd4310  session: 0x10cf5c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,366 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5c5a0, at=18:33:20.366, user=sam, request=POST /api/Order/43/submit)   										 - 2026-12-23 18:33:20,366 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5c5a0, at=18:33:20.367, user=sam, request=POST /api/Order/43/submit)   										 - 2026-12-23 18:33:20,367 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10cfb8eb0  session: 0x10cf5c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,367 - logic_logger - INFO
....SysTaskOrderFulfillment[9] {AfterFlush Event} id: 9, order_id: 43, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.366821, decided_by: None, decided_on: None  row: 0x10cfd4310  session: 0x10cf5c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,367 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5c7c0, at=18:33:20.372, user=sam, request=PATCH /api/Order/43/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,372 - logic_logger - INFO
..Order[43] {Update - client} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10cfba990  session: 0x10cf5c7c0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,372 - logic_logger - INFO
..Order[43] {State order_status: Ready to Ship --ship--> Shipped} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10cfba990  session: 0x10cf5c7c0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,372 - logic_logger - INFO
..Order[43] {Formula date_shipped} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped:  [None-->] 2026-12-23, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10cfba990  session: 0x10cf5c7c0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,372 - logic_logger - INFO
....Customer[37] {Update - Adjusting customer: balance} id: 37, name: Test 1798079600351769000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cf000d0  session: 0x10cf5c7c0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,372 - logic_logger - INFO
..Order[43] {Constraint Failure (Order.ship_on_task): Order 43: Ship is done on its fulfillment task, by the warehouse} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped:  [None-->] 2026-12-23, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10cfba990  session: 0x10cf5c7c0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,373 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Constraint Order.date_shipped_by_ship  
  Item  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: date_shipped cannot be set by hand (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a3460, at=18:33:20.381, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,381 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ce03d90  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,381 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ce03d90  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,381 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce03d90  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,382 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3460, at=18:33:20.382, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,382 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3460, at=18:33:20.383, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,383 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce03d90  session: 0x10c3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,383 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3df0, at=18:33:20.385, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,385 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 44, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cf00a50  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,385 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 44, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cf00a50  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,386 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 44, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cf00a50  session: 0x10c3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,386 - logic_logger - INFO
....Order[44] {Update - Adjusting order: item_count, amount_total} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb9a90  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,386 - logic_logger - INFO
......Customer[38] {Update - Adjusting customer: balance} id: 38, name: Test 1798079600377636000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cfa5250  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,386 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3df0, at=18:33:20.387, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,387 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3df0, at=18:33:20.388, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,388 - logic_logger - INFO
....Order[44] {AfterFlush Event} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb9a90  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,388 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a28b0, at=18:33:20.392, user=sam, request=PATCH /api/Order/44/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,392 - logic_logger - INFO
..Order[44] {Update - client} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10cfbae90  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,392 - logic_logger - INFO
....Customer[38] {Update - Adjusting customer: balance} id: 38, name: Test 1798079600377636000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cee5ed0  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,392 - logic_logger - INFO
..Order[44] {Constraint Failure (Order.date_shipped_by_ship): Order 44: date_shipped is set only by Ship} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10cfbae90  session: 0x10c3a28b0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,393 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: The status cannot be set directly ✅ (0.02 s)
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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.unit_price as Copy(product.unit_price)  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: The status cannot be set directly (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cf5caf0, at=18:33:20.401, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,401 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10cfbbed0  session: 0x10cf5caf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,401 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10cfbbed0  session: 0x10cf5caf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,401 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cfbbed0  session: 0x10cf5caf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,402 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5caf0, at=18:33:20.402, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,402 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5caf0, at=18:33:20.402, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,402 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10cfbbed0  session: 0x10cf5caf0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,402 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5c8d0, at=18:33:20.405, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,405 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 45, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cee57d0  session: 0x10cf5c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,405 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 45, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cee57d0  session: 0x10cf5c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,406 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 45, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cee57d0  session: 0x10cf5c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,406 - logic_logger - INFO
....Order[45] {Update - Adjusting order: item_count, amount_total} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10c3aead0  session: 0x10cf5c8d0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,406 - logic_logger - INFO
......Customer[39] {Update - Adjusting customer: balance} id: 39, name: Test 1798079600397557000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cee72d0  session: 0x10cf5c8d0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,406 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5c8d0, at=18:33:20.407, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,407 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5c8d0, at=18:33:20.408, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,408 - logic_logger - INFO
....Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10c3aead0  session: 0x10cf5c8d0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,408 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancelling a Started Order ✅ (0.02 s)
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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. State Rule Order.order_status (action: order_action)  
    6. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Cancelling a Started Order (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a2f10, at=18:33:20.418, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,418 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ce03e30  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,418 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ce03e30  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,418 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce03e30  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,418 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2f10, at=18:33:20.419, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,419 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2f10, at=18:33:20.419, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,419 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ce03e30  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,419 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3350, at=18:33:20.422, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,422 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 46, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cfa5750  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,422 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 46, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cfa5750  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,422 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 46, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cfa5750  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,422 - logic_logger - INFO
....Order[46] {Update - Adjusting order: item_count, amount_total} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfbb930  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,423 - logic_logger - INFO
......Customer[40] {Update - Adjusting customer: balance} id: 40, name: Test 1798079600414448000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cedb1d0  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,423 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3350, at=18:33:20.424, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,424 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3350, at=18:33:20.424, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,424 - logic_logger - INFO
....Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfbb930  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,424 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5caf0, at=18:33:20.427, user=sam, request=POST /api/Order/46/cancel) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,427 - logic_logger - INFO
..Order[46] {Update - client} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10cfbb4d0  session: 0x10cf5caf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,427 - logic_logger - INFO
..Order[46] {State order_status: Started --cancel--> Cancelled} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Cancelled, item_count: 1  row: 0x10cfbb4d0  session: 0x10cf5caf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,428 - logic_logger - INFO
....Customer[40] {Update - Adjusting customer: balance} id: 40, name: Test 1798079600414448000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cf87350  session: 0x10cf5caf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,428 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5caf0, at=18:33:20.429, user=sam, request=POST /api/Order/46/cancel)   										 - 2026-12-23 18:33:20,429 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5caf0, at=18:33:20.429, user=sam, request=POST /api/Order/46/cancel)   										 - 2026-12-23 18:33:20,429 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Cancelled, item_count: 1  row: 0x10cfbb4d0  session: 0x10cf5caf0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,429 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._create_approval_task() name: to_approval_queue  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    16. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    17. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    20. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    21. State Rule SysTaskOrderApproval.task_status (action: task_action)  
```
**Logic Log** in Scenario: Cancelling an Order awaiting approval (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cf5d150, at=18:33:20.439, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,439 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10c05b610  session: 0x10cf5d150  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,439 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10c05b610  session: 0x10cf5d150  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,439 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c05b610  session: 0x10cf5d150  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,439 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5d150, at=18:33:20.440, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,440 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5d150, at=18:33:20.440, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,440 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c05b610  session: 0x10cf5d150  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,440 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5d040, at=18:33:20.443, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,443 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 47, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10c411750  session: 0x10cf5d040  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,443 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 47, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10c411750  session: 0x10cf5d040  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,444 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 47, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10c411750  session: 0x10cf5d040  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,444 - logic_logger - INFO
....Order[47] {Update - Adjusting order: item_count, amount_total} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cff0190  session: 0x10cf5d040  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,444 - logic_logger - INFO
......Customer[41] {Update - Adjusting customer: balance} id: 41, name: Test 1798079600435496000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cf01ed0  session: 0x10cf5d040  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,444 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5d040, at=18:33:20.445, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,445 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5d040, at=18:33:20.446, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,446 - logic_logger - INFO
....Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cff0190  session: 0x10cf5d040  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,446 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3350, at=18:33:20.449, user=sam, request=POST /api/Order/47/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,449 - logic_logger - INFO
..Order[47] {Update - client} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10cfbae90  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,449 - logic_logger - INFO
..Order[47] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cfbae90  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,449 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 47 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 47 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 47 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.451202, reason: Order 47 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.451202, reason: Order 47 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.451202, reason: Order 47 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:20.451389, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3350, at=18:33:20.451, user=sam, request=POST /api/Order/47/submit)   										 - 2026-12-23 18:33:20,451 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3350, at=18:33:20.451, user=sam, request=POST /api/Order/47/submit)   										 - 2026-12-23 18:33:20,451 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10cfbae90  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,452 - logic_logger - INFO
....SysTaskOrderApproval[17] {AfterFlush Event} id: 17, order_id: 47, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-25 18:33:20.451202, reason: Order 47 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-23 18:33:20.451389, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a2f10, at=18:33:20.459, user=joe, request=POST /api/SysTaskOrderApproval/17/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,459 - logic_logger - INFO
..SysTaskOrderApproval[17] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[17] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[17] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[17] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:20.459631  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2f10, at=18:33:20.459, user=joe, request=POST /api/SysTaskOrderApproval/17/claim)   										 - 2026-12-23 18:33:20,459 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2f10, at=18:33:20.460, user=joe, request=POST /api/SysTaskOrderApproval/17/claim)   										 - 2026-12-23 18:33:20,460 - logic_logger - INFO
..SysTaskOrderApproval[17] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-23 18:33:20.459631  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10c3a2690, at=18:33:20.462, user=sam, request=POST /api/Order/47/cancel) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,462 - logic_logger - INFO
..Order[47] {Update - client} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10cfb9db0  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,462 - logic_logger - INFO
..Order[47] {State order_status: Awaiting Approval --cancel--> Cancelled} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10cfb9db0  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,463 - logic_logger - INFO
....Customer[41] {Update - Adjusting customer: balance} id: 41, name: Test 1798079600435496000, balance:  [1500.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10cf873d0  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,463 - logic_logger - INFO
....SysTaskOrderApproval[17] {Update - Order 47 cancelled}   (+16 not shown)
....SysTaskOrderApproval[17] {State task_status: Claimed --withdraw--> Withdrawn} task_status:  [Claimed-->] Withdrawn  (+15 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2690, at=18:33:20.464, user=sam, request=POST /api/Order/47/cancel)   										 - 2026-12-23 18:33:20,464 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2690, at=18:33:20.465, user=sam, request=POST /api/Order/47/cancel)   										 - 2026-12-23 18:33:20,465 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10cfb9db0  session: 0x10c3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,465 - logic_logger - INFO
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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. State Rule Order.order_status (action: order_action)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    10. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    12. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
  [...]  
    13. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    16. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    17. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: Cancelling an Order ready to ship (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c3a2690, at=18:33:20.478, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,478 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10c098050  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,478 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10c098050  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,478 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c098050  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,479 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2690, at=18:33:20.479, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,479 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2690, at=18:33:20.480, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,480 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10c098050  session: 0x10c3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,480 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2f10, at=18:33:20.483, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,483 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 48, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cf0ddd0  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,483 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 48, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cf0ddd0  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,483 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 48, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cf0ddd0  session: 0x10c3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,483 - logic_logger - INFO
....Order[48] {Update - Adjusting order: item_count, amount_total} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb8d70  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,483 - logic_logger - INFO
......Customer[42] {Update - Adjusting customer: balance} id: 42, name: Test 1798079600474300000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cee4b50  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,484 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2f10, at=18:33:20.484, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,484 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2f10, at=18:33:20.485, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,485 - logic_logger - INFO
....Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cfb8d70  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,485 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3350, at=18:33:20.489, user=sam, request=POST /api/Order/48/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,489 - logic_logger - INFO
..Order[48] {Update - client} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10cfbb890  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,489 - logic_logger - INFO
..Order[48] {State order_status: Started --submit--> Ready to Ship} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10cfbb890  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,489 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,490 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,490 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,490 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,490 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.490850, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,490 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3350, at=18:33:20.490, user=sam, request=POST /api/Order/48/submit)   										 - 2026-12-23 18:33:20,491 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3350, at=18:33:20.491, user=sam, request=POST /api/Order/48/submit)   										 - 2026-12-23 18:33:20,491 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10cfbb890  session: 0x10c3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,491 - logic_logger - INFO
....SysTaskOrderFulfillment[10] {AfterFlush Event} id: 10, order_id: 48, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.490850, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10c3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,491 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3df0, at=18:33:20.495, user=sam, request=POST /api/Order/48/cancel) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,495 - logic_logger - INFO
..Order[48] {Update - client} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10cfbbe30  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,495 - logic_logger - INFO
..Order[48] {State order_status: Ready to Ship --cancel--> Cancelled} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Cancelled, item_count: 1  row: 0x10cfbbe30  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,496 - logic_logger - INFO
....Customer[42] {Update - Adjusting customer: balance} id: 42, name: Test 1798079600474300000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cfa6ad0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,496 - logic_logger - INFO
....SysTaskOrderFulfillment[10] {Update - Order 48 cancelled} id: 10, order_id: 48, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.490850, decided_by: None, decided_on: None  row: 0x10ce1bcd0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,497 - logic_logger - INFO
....SysTaskOrderFulfillment[10] {State task_status: Queued --withdraw--> Withdrawn} id: 10, order_id: 48, task_status:  [Queued-->] Withdrawn, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.490850, decided_by: None, decided_on: None  row: 0x10ce1bcd0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,497 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3df0, at=18:33:20.497, user=sam, request=POST /api/Order/48/cancel)   										 - 2026-12-23 18:33:20,497 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3df0, at=18:33:20.498, user=sam, request=POST /api/Order/48/cancel)   										 - 2026-12-23 18:33:20,498 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Cancelled, item_count: 1  row: 0x10cfbbe30  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,498 - logic_logger - INFO
....SysTaskOrderFulfillment[10] {AfterFlush Event} id: 10, order_id: 48, task_status:  [Queued-->] Withdrawn, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 48 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.490850, decided_by: None, decided_on: None  row: 0x10ce1bcd0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,498 - logic_logger - INFO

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
    3. Derive Order.item_count as Count(Item Where  - None)  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. State Rule Order.order_status (action: order_action)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    9. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    10. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    11. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    12. RowEvent SysTaskOrderFulfillment._request_order_ship() name: ship_order  
  [...]  
    13. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    16. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    17. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: A Shipped Order cannot be cancelled (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cf5c160, at=18:33:20.511, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,511 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10afc5b30  session: 0x10cf5c160  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,511 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10afc5b30  session: 0x10cf5c160  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,511 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10afc5b30  session: 0x10cf5c160  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,511 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5c160, at=18:33:20.511, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,511 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5c160, at=18:33:20.512, user=sam, request=POST /api/Order/)   										 - 2026-12-23 18:33:20,512 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10afc5b30  session: 0x10cf5c160  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,512 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5c050, at=18:33:20.514, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,514 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 49, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cdf5650  session: 0x10cf5c050  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,514 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 49, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cdf5650  session: 0x10cf5c050  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,515 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 49, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cdf5650  session: 0x10cf5c050  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,515 - logic_logger - INFO
....Order[49] {Update - Adjusting order: item_count, amount_total} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cff00f0  session: 0x10cf5c050  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,515 - logic_logger - INFO
......Customer[43] {Update - Adjusting customer: balance} id: 43, name: Test 1798079600507047000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cfe9b50  session: 0x10cf5c050  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,515 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5c050, at=18:33:20.516, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,516 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5c050, at=18:33:20.517, user=sam, request=POST /api/Item/)   										 - 2026-12-23 18:33:20,517 - logic_logger - INFO
....Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10cff00f0  session: 0x10cf5c050  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,517 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cf5c7c0, at=18:33:20.520, user=sam, request=POST /api/Order/49/submit) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,520 - logic_logger - INFO
..Order[49] {Update - client} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10ce03a70  session: 0x10cf5c7c0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,520 - logic_logger - INFO
..Order[49] {State order_status: Started --submit--> Ready to Ship} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ce03a70  session: 0x10cf5c7c0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,520 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10cf5c7c0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,521 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10cf5c7c0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,521 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10cf5c7c0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,522 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10cf5c7c0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,522 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.522341, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10cf5c7c0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,522 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cf5c7c0, at=18:33:20.522, user=sam, request=POST /api/Order/49/submit)   										 - 2026-12-23 18:33:20,522 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cf5c7c0, at=18:33:20.522, user=sam, request=POST /api/Order/49/submit)   										 - 2026-12-23 18:33:20,522 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ce03a70  session: 0x10cf5c7c0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,522 - logic_logger - INFO
....SysTaskOrderFulfillment[11] {AfterFlush Event} id: 11, order_id: 49, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.522341, decided_by: None, decided_on: None  row: 0x10ce1b540  session: 0x10cf5c7c0  ins_upd_dlt: ins, initial: ins - 2026-12-23 18:33:20,522 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a3df0, at=18:33:20.531, user=wes, request=POST /api/SysTaskOrderFulfillment/11/claim) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,531 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Update - client} id: 11, order_id: 49, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.522341, decided_by: None, decided_on: None  row: 0x10ce1bcd0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,531 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {State task_status: Queued --claim--> Claimed} id: 11, order_id: 49, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.522341, decided_by: None, decided_on: None  row: 0x10ce1bcd0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,531 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Formula claimed_by} id: 11, order_id: 49, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.522341, decided_by: None, decided_on: None  row: 0x10ce1bcd0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,531 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Formula claimed_on} id: 11, order_id: 49, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 18:33:20.531436, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.522341, decided_by: None, decided_on: None  row: 0x10ce1bcd0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,531 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a3df0, at=18:33:20.531, user=wes, request=POST /api/SysTaskOrderFulfillment/11/claim)   										 - 2026-12-23 18:33:20,531 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a3df0, at=18:33:20.531, user=wes, request=POST /api/SysTaskOrderFulfillment/11/claim)   										 - 2026-12-23 18:33:20,531 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {AfterFlush Event} id: 11, order_id: 49, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-23 18:33:20.531436, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.522341, decided_by: None, decided_on: None  row: 0x10ce1bcd0  session: 0x10c3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,531 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c3a2f10, at=18:33:20.536, user=wes, request=POST /api/SysTaskOrderFulfillment/11/ship) (sqlalchemy before_flush)			 - 2026-12-23 18:33:20,536 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Update - client} id: 11, order_id: 49, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.531436, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.522341, decided_by: None, decided_on: None  row: 0x10cfd4940  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,536 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {State task_status: Claimed --ship--> Shipped} id: 11, order_id: 49, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.531436, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.522341, decided_by: None, decided_on: None  row: 0x10cfd4940  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,537 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Formula decided_by} id: 11, order_id: 49, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.531436, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.522341, decided_by:  [None-->] wes, decided_on: None  row: 0x10cfd4940  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,537 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Formula decided_on} id: 11, order_id: 49, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.531436, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.522341, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-23 18:33:20.537179  row: 0x10cfd4940  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,537 - logic_logger - INFO
....Order[49] {Update - shipped on fulfillment task 11} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10cfba8f0  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,537 - logic_logger - INFO
....Order[49] {State order_status: Ready to Ship --ship--> Shipped} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10cfba8f0  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,537 - logic_logger - INFO
....Order[49] {Formula date_shipped} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped:  [None-->] 2026-12-23, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10cfba8f0  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,537 - logic_logger - INFO
......Customer[43] {Update - Adjusting customer: balance} id: 43, name: Test 1798079600507047000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cf87e50  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,537 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c3a2f10, at=18:33:20.538, user=wes, request=POST /api/SysTaskOrderFulfillment/11/ship)   										 - 2026-12-23 18:33:20,538 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c3a2f10, at=18:33:20.539, user=wes, request=POST /api/SysTaskOrderFulfillment/11/ship)   										 - 2026-12-23 18:33:20,539 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {AfterFlush Event} id: 11, order_id: 49, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-23 18:33:20.531436, reason: Order 49 is ready to ship, created_by: sam, created_on: 2026-12-23 18:33:20.522341, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-23 18:33:20.537179  row: 0x10cfd4940  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,539 - logic_logger - INFO
....Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped:  [None-->] 2026-12-23, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10cfba8f0  session: 0x10c3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-23 18:33:20,539 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Users  

&nbsp;
&nbsp;

#### Scenario: Each person in the process logs in -- @1.1 ✅
&emsp;  Scenario: Each person in the process logs in -- @1.1  
&emsp;&emsp;    When sam logs in with password p  
&emsp;&emsp;    Then the login succeeds  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: Each person in the process logs in -- @1.2 ✅
&emsp;  Scenario: Each person in the process logs in -- @1.2  
&emsp;&emsp;    When joe logs in with password p  
&emsp;&emsp;    Then the login succeeds  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: Each person in the process logs in -- @1.3 ✅
&emsp;  Scenario: Each person in the process logs in -- @1.3  
&emsp;&emsp;    When ann logs in with password p  
&emsp;&emsp;    Then the login succeeds  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: Each person in the process logs in -- @1.4 ✅
&emsp;  Scenario: Each person in the process logs in -- @1.4  
&emsp;&emsp;    When pat logs in with password p  
&emsp;&emsp;    Then the login succeeds  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: Each person in the process logs in -- @1.5 ✅
&emsp;  Scenario: Each person in the process logs in -- @1.5  
&emsp;&emsp;    When wes logs in with password p  
&emsp;&emsp;    Then the login succeeds  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: Each person in the process logs in -- @1.6 ✅
&emsp;  Scenario: Each person in the process logs in -- @1.6  
&emsp;&emsp;    When kim logs in with password p  
&emsp;&emsp;    Then the login succeeds  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._
&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/basic_demo_process/test/api_logic_server_behave/behave_run.py completed at December 23, 2026 18:33:20  
Behave run time: 1.357 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | December 23, 2026 18:33 |
| Generator | `requirements_traceability_report.py` 2.45 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 9cb7ea3d8f0e) |
| Tests last ran | December 23, 2026 18:33 |
| Project | basic_demo_process |
| Project created | December 23, 2026 14:54:04 |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

