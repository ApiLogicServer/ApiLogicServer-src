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

**How it's created:** you paste one file into your AI assistant: `samples/requirements/basic_demo_process/create_script.md`. It starts from the basic demo database, adds SQL security, and builds the requirements, tests, a walkthrough and the Requirements Traceability Report. The process part of the requirements is seven short lines; the AI supplies the task pattern (queue, claim, deadline, escalation) from its training.

<div style="clear: both;"></div>

</blockquote>

&nbsp;


**Project:** basic_demo_process &nbsp;|&nbsp; **Generated:** December 26, 2026 19:04 &nbsp;|&nbsp; **Rules:** 51 &nbsp;|&nbsp; **Test scenarios:** 42 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.45

**Last test run:** December 26, 2026 19:04, took 3.7 s (0m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 5 requirements implemented; all tested; all 47 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 47 passed, 0 failed (December 26, 2026 19:04, 0m ago); took 3.7 s |
| Rules | 51 (44 declarative, 7 Python events) |
| Rule coverage | 50 of 51 rules ran in tests; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **9 to review** 🔴, 24 FYI 🟡: the assumptions the AI made beyond the requirements ([ad-libs.md](ad-libs.md)) |
| Security | enabled (SQL provider); 11 roles, 1 row-level grant |
| Messages and APIs | 0 Kafka topics in, 1 out; 2 HTTP endpoints |
| Kafka | simulated, no broker: messages are tested through /consume_debug; live delivery not verified |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._



&nbsp;

### What flows in and out

```mermaid
flowchart LR
    sys[["basic_demo_process<br/>51 rules, enforced at every commit"]]
    app("Admin App, JSON:API, agents") --> sys
    sys -.-> hget0("Tour: /tour, /tour/source")
    sys --> kout0[/"Kafka: order_shipped"/]
```

_Each arrow is a row of [Messages and APIs](#messages-and-apis) (dotted: data read on request). Every path in goes through the same rules._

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
| Requirements | 5 |
| Implemented (at least one file) | 5 of 5 |
| Tested (at least one scenario) | 5 of 5 |
| Processes | 1: Order To Cash |
| Use cases | 1: Place Order |
| Implementation not traced to a requirement | `api/api_discovery/tour.py` |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 47 passed, 0 failed; took 3.7 s |
| Scenarios with a logic log | 40 of 47 |
| Rules seen in at least one scenario's log | 50 of 51 (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

_Test results are as current as the last run (see the header). A gap is any requirement with no implementation or no test._

<details markdown>
<summary>How to read this table</summary>

Test results are read from `logs/behave.log`, so they are only as current as that run. Not recorded here: which version of a requirement the code was built against, and which clause of a requirement a given rule serves.

</details>



&nbsp;

### Traceability matrix

This is the requirements traceability matrix (RTM) that auditors expect: each requirement, what implements it, and the tests that cover it. The sections that follow go further, with the logs that show the rules ran.


<details markdown>
<summary>Show the matrix: 5 requirements, the files that implement them, and their tests</summary>

| Process | Use case | Requirement | Implemented by | Rules | Tests |
|---|---|---|---|---|---|
| Order To Cash | Place Order | Check Credit | [logic/logic_discovery/order_to_cash/place_order/check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) | 5 | ✅ 9 scenarios: 9 passed |
| Order To Cash | - | App Integration | [logic/logic_discovery/order_to_cash/app_integration.py](../../logic/logic_discovery/order_to_cash/app_integration.py) | 1 | ✅ 4 scenarios: 4 passed |
| Order To Cash | - | Order Approval | [logic/logic_discovery/order_to_cash/order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) | 22 | ✅ 14 scenarios: 14 passed |
| Order To Cash | - | Order Fulfillment | [logic/logic_discovery/order_to_cash/order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) | 22 | ✅ 14 scenarios: 14 passed |
| - | - | Users | [security/declare_security.py](../../security/declare_security.py) | 0 | ✅ 1 scenario: 6 passed |

</details>



&nbsp;

### Rule coverage by tests

**50 of 51 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `Order.after_flush_row_event → _send_order_shipped() [when order_status == 'Shipped']` | App Integration | 40: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +37 more |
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
| `Rule.state(column=Order.order_status, action="order_action", transitions=SysOrderStatusTransition, conditions={"needs_approval": lambda row:` | Order Fulfillment | 27: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +24 more |
| `Order.item_count = count(Item)` | Order Fulfillment | 39: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +36 more |
| `Order: item_count > 0` | Order Fulfillment | 4: An Order cannot be approved directly; Submit without an Item is rejected; An Order cannot be shipped directly; +1 more |
| `Order.row_event → _create_fulfillment_task() [when order_status == 'Ready to Ship']` | Order Fulfillment | 13: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +10 more |
| `Order.date_shipped = today() set on order_status == 'Shipped'` | Order Fulfillment | 40: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +37 more |
| `Order: logic_row.nest_level > 0` | Order Fulfillment | 4: An Order cannot be approved directly; Submit without an Item is rejected; An Order cannot be shipped directly; +1 more |
| `Order: order_action == 'ship' or (date_shipped is None if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.date_shipped]))` | Order Fulfillment | 4: An Order cannot be approved directly; Submit without an Item is rejected; An Order cannot be shipped directly; +1 more |
| `Order.row_event → _withdraw_open_tasks() [when order_status == 'Cancelled']` | Order Fulfillment | 6: A cancelled Order sends no message; Reject without a reason is refused; Sales manager rejects with a reason; +3 more |
| `Rule.state(column=SysTaskOrderFulfillment.task_status, action="task_action", transitions=SysOrderFulfillmentTransition)` | Order Fulfillment | 10: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +7 more |
| `SysTaskOrderFulfillment.assigned_role = SysConfig.current().fulfillment_role set on is_inserted()` | Order Fulfillment | 13: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +10 more |
| `SysTaskOrderFulfillment.created_by = Security.current_user_name() set on is_inserted()` | Order Fulfillment | 13: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +10 more |
| `SysTaskOrderFulfillment.created_on = now() set on is_inserted()` | Order Fulfillment | 13: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +10 more |
| `SysTaskOrderFulfillment.claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release')` | Order Fulfillment | 13: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +10 more |
| `SysTaskOrderFulfillment.claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release')` | Order Fulfillment | 13: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +10 more |
| `SysTaskOrderFulfillment.decided_by = Security.current_user_name() set on task_action == 'ship'` | Order Fulfillment | 13: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +10 more |
| `SysTaskOrderFulfillment.decided_on = now() set on task_action == 'ship'` | Order Fulfillment | 13: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +10 more |
| `SysTaskOrderFulfillment: not logic_row.is_inserted() or logic_row.nest_level > 0` | Order Fulfillment | 1: Only the holder can ship |
| `SysTaskOrderFulfillment: Security.current_user_has_role(assigned_role)` | Order Fulfillment | 1: Only the holder can ship |
| `SysTaskOrderFulfillment: logic_row.old_row.claimed_by == Security.current_user_name()` | Order Fulfillment | 1: Only the holder can ship |
| `SysTaskOrderFulfillment: logic_row.nest_level > 0` | Order Fulfillment | 1: Only the holder can ship |
| `SysTaskOrderFulfillment: logic_row.is_inserted() or task_action in ('claim', 'release') or not logic_row.are_attributes_changed([SysTaskOrderFulfillment.claimed_by, SysTaskOrderFulfillment.assigned_role])` | Order Fulfillment | 1: Only the holder can ship |
| `SysTaskOrderFulfillment.row_event → _request_order_ship() [when task_status == 'Shipped']` | Order Fulfillment | 4: Shipping an Order tells the shipping company; Changing a Shipped Order sends no second message; Warehouse ships an Order; +1 more |
| `Customer: balance <= credit_limit` | Check Credit | 2: Order over the credit limit is rejected; Raising a quantity over the credit limit is rejected |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None and order_status != 'Cancelled'` | Check Credit | 40: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +37 more |
| `Order.amount_total = sum(Item.amount)` | Check Credit | 39: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +36 more |
| `Item.amount = quantity * unit_price` | Check Credit | 39: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +36 more |
| `Item.unit_price = copy of Product.unit_price` | Check Credit | 39: Shipping an Order tells the shipping company; No message before the Order ships; A cancelled Order sends no message; +36 more |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |

</details>


_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**51 rules implement these requirements** (44 declarative, 7 Python events).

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

#### App Integration

Process: Order To Cash

Tests: ✅ 4 scenarios: 4 passed

```
**Process: Order to Cash**

**App Integration:**

1. When an Order ships, tell the shipping company: send the Order's id
   to the Kafka topic `order_shipped`.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Order.after_flush_row_event → _send_order_shipped() [when order_status == 'Shipped']` | after_flush_row_event | event (Python) | Order event (after flush): an Order that becomes Shipped is announced on the Kafka topic order_shipped. The message is the Order's key, {"id": 12}: the receiver reads the rest through the API. To send more, pass a mapper (integration/kafka/kafka_publish_discovery/). With no Kafka configured, the message is logged, not sent. | [app_integration.py](../../logic/logic_discovery/order_to_cash/app_integration.py) |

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

**Kafka mode: simulated (no broker).** `KAFKA_SERVER` is not set, so no Kafka consumer or producer runs. The tests deliver inbound messages by calling `/consume_debug`, which runs the same parse-and-save function the live consumer uses, so lookups, rules and the saved message are exercised, but Kafka delivery itself is not. Outbound messages are built and logged, not sent. To test with a real broker, set `KAFKA_SERVER` and `KAFKA_CONSUMER_GROUP` (see `integration/kafka/kafka_readme.md`).

| Direction | Channel | Name | Tests mention it | Handler | Tables created | Message shape | Requirement |
|---|---|---|---|---|---|---|---|
| ⬅ out | Kafka | `order_shipped` | ⚠ message checked in the log, not on the topic | Order.after_flush_row_event → _send_order_shipped() [when order_status == 'Shipped'] - Order event (after flush): an Order that becomes Shipped is announced on the Kafka topic order_shipped. The message is the Order's key, {"id": 12}: the receiver reads the rest through the API. To send more, pass a mapper (integration/kafka/kafka_publish_discovery/). With no Kafka configured, the message is logged, not sent. |  |  | App Integration |
| ➡ in | HTTP | `GET /tour` | ⚠ no test mentions it | `tour()` - the Live Demo page |  |  |  |
| ➡ in | HTTP | `GET /tour/source` | ⚠ no test mentions it | `tour_source()` - the project's prompt and rules, for the demo to show |  |  |  |

_"Tests mention it" checks the test sources, not delivery._

<details markdown>
<summary>How to read this column</summary>

A passing scenario proves a message reached a topic or an endpoint only if its steps look for it there. A handler that ran (see the logic log) is weaker evidence than a step that consumes the message. Channels no test mentions are flagged.

</details>

<details markdown>
<summary>How to read this table</summary>

Topics and endpoints are read from the discovery folders. The condition that triggers an outbound message lives in Python (see the rules under each requirement); here it is described by the handler's docstring. "Tables created" lists rows the handler's code constructs, following its calls within the project; blank means none were found, not that none exist.

</details>



&nbsp;
&nbsp;

## Tests and Results

**✅ 42 scenarios: 47 passed, 0 failed; took 3.7 s** (from the last run, `logs/behave.log`).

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
- App Integration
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
<summary>Show the 42 scenarios, each with the rules it ran and its logic log</summary>


&nbsp;
&nbsp;

### Feature: App Integration  

&nbsp;
&nbsp;

#### Scenario: Shipping an Order tells the shipping company ✅ (0.62 s)
&emsp;  Scenario: Shipping an Order tells the shipping company  
&emsp;&emsp;    Given an Order of 2 Gadget ready to ship  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    When wes presses ship on the fulfillment task  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Order status is "Shipped"  
&emsp;&emsp;    And the Order id is sent to order_shipped once  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping an Order tells the shipping company
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. State Rule Order.order_status (action: order_action)  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    10. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    16. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    17. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    18. RowEvent SysTaskOrderFulfillment._request_order_ship() name: ship_order  
```
**Logic Log** in Scenario: Shipping an Order tells the shipping company (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109be0c30, at=19:04:27.751, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:27,751 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x1011b2b70  session: 0x109be0c30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,751 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x1011b2b70  session: 0x109be0c30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,751 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x1011b2b70  session: 0x109be0c30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,751 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109be0c30, at=19:04:27.753, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:27,753 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109be0c30, at=19:04:27.754, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:27,754 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x1011b2b70  session: 0x109be0c30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,754 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x1011b2b70  session: 0x109be0c30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,754 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a107950, at=19:04:27.761, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:27,761 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 12, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a365650  session: 0x10a107950  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,761 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 12, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a365650  session: 0x10a107950  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,762 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 12, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a365650  session: 0x10a107950  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,763 - logic_logger - INFO
....Order[12] {Update - Adjusting order: item_count, amount_total} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad59310  session: 0x10a107950  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,763 - logic_logger - INFO
......Customer[6] {Update - Adjusting customer: balance} id: 6, name: Test 1798340667703669000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ad5ca50  session: 0x10a107950  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,764 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a107950, at=19:04:27.765, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:27,765 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a107950, at=19:04:27.769, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:27,769 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad59310  session: 0x10a107950  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,770 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad59310  session: 0x10a107950  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,770 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109eb3bf0, at=19:04:27.777, user=sam, request=POST /api/Order/12/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:27,777 - logic_logger - INFO
..Order[12] {Update - client} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10ad5ba70  session: 0x109eb3bf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,777 - logic_logger - INFO
..Order[12] {State order_status: Started --submit--> Ready to Ship} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ad5ba70  session: 0x109eb3bf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,778 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edf6a0  session: 0x109eb3bf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,779 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 12 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edf6a0  session: 0x109eb3bf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,779 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 12 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edf6a0  session: 0x109eb3bf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,781 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 12 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x109edf6a0  session: 0x109eb3bf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,781 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 12 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:27.781173, decided_by: None, decided_on: None  row: 0x109edf6a0  session: 0x109eb3bf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,781 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109eb3bf0, at=19:04:27.781, user=sam, request=POST /api/Order/12/submit)   										 - 2026-12-26 19:04:27,781 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109eb3bf0, at=19:04:27.782, user=sam, request=POST /api/Order/12/submit)   										 - 2026-12-26 19:04:27,782 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ad5ba70  session: 0x109eb3bf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,782 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10ad5ba70  session: 0x109eb3bf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,782 - logic_logger - INFO
....SysTaskOrderFulfillment[3] {AfterFlush Event} id: 3, order_id: 12, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 12 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:27.781173, decided_by: None, decided_on: None  row: 0x109edf6a0  session: 0x109eb3bf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:27,783 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:27.797, user=wes, request=POST /api/SysTaskOrderFulfillment/3/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:27,797 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {Update - client} id: 3, order_id: 12, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 12 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:27.781173, decided_by: None, decided_on: None  row: 0x109edf540  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,797 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {State task_status: Queued --claim--> Claimed} id: 3, order_id: 12, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 12 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:27.781173, decided_by: None, decided_on: None  row: 0x109edf540  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,797 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {Formula claimed_by} id: 3, order_id: 12, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 12 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:27.781173, decided_by: None, decided_on: None  row: 0x109edf540  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,797 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {Formula claimed_on} id: 3, order_id: 12, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:27.797699, reason: Order 12 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:27.781173, decided_by: None, decided_on: None  row: 0x109edf540  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,797 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:27.797, user=wes, request=POST /api/SysTaskOrderFulfillment/3/claim)   										 - 2026-12-26 19:04:27,797 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:27.798, user=wes, request=POST /api/SysTaskOrderFulfillment/3/claim)   										 - 2026-12-26 19:04:27,798 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {AfterFlush Event} id: 3, order_id: 12, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:27.797699, reason: Order 12 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:27.781173, decided_by: None, decided_on: None  row: 0x109edf540  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,798 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f460, at=19:04:27.805, user=wes, request=POST /api/SysTaskOrderFulfillment/3/ship) (sqlalchemy before_flush)			 - 2026-12-26 19:04:27,805 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {Update - client} id: 3, order_id: 12, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:27.797699, reason: Order 12 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:27.781173, decided_by: None, decided_on: None  row: 0x109edf8b0  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,806 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {State task_status: Claimed --ship--> Shipped} id: 3, order_id: 12, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:27.797699, reason: Order 12 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:27.781173, decided_by: None, decided_on: None  row: 0x109edf8b0  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,806 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {Formula decided_by} id: 3, order_id: 12, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:27.797699, reason: Order 12 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:27.781173, decided_by:  [None-->] wes, decided_on: None  row: 0x109edf8b0  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,806 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {Formula decided_on} id: 3, order_id: 12, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:27.797699, reason: Order 12 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:27.781173, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-26 19:04:27.806402  row: 0x109edf8b0  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,806 - logic_logger - INFO
....Order[12] {Update - shipped on fulfillment task 3} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10ad8ff70  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,806 - logic_logger - INFO
....Order[12] {State order_status: Ready to Ship --ship--> Shipped} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10ad8ff70  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,807 - logic_logger - INFO
....Order[12] {Formula date_shipped} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10ad8ff70  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,807 - logic_logger - INFO
......Customer[6] {Update - Adjusting customer: balance} id: 6, name: Test 1798340667703669000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ada80d0  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,807 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f460, at=19:04:27.808, user=wes, request=POST /api/SysTaskOrderFulfillment/3/ship)   										 - 2026-12-26 19:04:27,808 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f460, at=19:04:27.809, user=wes, request=POST /api/SysTaskOrderFulfillment/3/ship)   										 - 2026-12-26 19:04:27,809 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {AfterFlush Event} id: 3, order_id: 12, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:27.797699, reason: Order 12 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:27.781173, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-26 19:04:27.806402  row: 0x109edf8b0  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,809 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10ad8ff70  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,809 - logic_logger - INFO
....Order[12] {publish_kafka_message: topic='order_shipped', key={'id': 12} [Note: **Kafka not enabled**]} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10ad8ff70  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,809 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10ad8ff70  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:27,809 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: No message before the Order ships ✅ (0.55 s)
&emsp;  Scenario: No message before the Order ships  
&emsp;&emsp;    Given an Order of 2 Gadget ready to ship  
&emsp;&emsp;    When wes presses claim on the fulfillment task  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And nothing is sent to order_shipped  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: No message before the Order ships
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. State Rule Order.order_status (action: order_action)  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    10. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    16. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    17. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
```
**Logic Log** in Scenario: No message before the Order ships (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36ef10, at=19:04:28.330, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:28,330 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ad8e0d0  session: 0x10a36ef10  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,330 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ad8e0d0  session: 0x10a36ef10  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,330 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ad8e0d0  session: 0x10a36ef10  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,330 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ef10, at=19:04:28.332, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:28,332 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ef10, at=19:04:28.332, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:28,332 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ad8e0d0  session: 0x10a36ef10  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,332 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ad8e0d0  session: 0x10a36ef10  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,332 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f350, at=19:04:28.338, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:28,338 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 13, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a2fbbd0  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,338 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 13, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a2fbbd0  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,339 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 13, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a2fbbd0  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,339 - logic_logger - INFO
....Order[13] {Update - Adjusting order: item_count, amount_total} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad5bbb0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,339 - logic_logger - INFO
......Customer[7] {Update - Adjusting customer: balance} id: 7, name: Test 1798340668319925000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ad5d2d0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,339 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f350, at=19:04:28.341, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:28,341 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f350, at=19:04:28.342, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:28,342 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad5bbb0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,342 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad5bbb0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,342 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f020, at=19:04:28.347, user=sam, request=POST /api/Order/13/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:28,347 - logic_logger - INFO
..Order[13] {Update - client} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10adc0370  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,347 - logic_logger - INFO
..Order[13] {State order_status: Started --submit--> Ready to Ship} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10adc0370  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,347 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edfb70  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,348 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 13 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edfb70  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,349 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 13 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edfb70  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,349 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 13 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x109edfb70  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,349 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 13 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:28.349930, decided_by: None, decided_on: None  row: 0x109edfb70  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,349 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f020, at=19:04:28.350, user=sam, request=POST /api/Order/13/submit)   										 - 2026-12-26 19:04:28,350 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f020, at=19:04:28.350, user=sam, request=POST /api/Order/13/submit)   										 - 2026-12-26 19:04:28,350 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10adc0370  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,350 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10adc0370  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,350 - logic_logger - INFO
....SysTaskOrderFulfillment[4] {AfterFlush Event} id: 4, order_id: 13, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 13 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:28.349930, decided_by: None, decided_on: None  row: 0x109edfb70  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,350 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f460, at=19:04:28.361, user=wes, request=POST /api/SysTaskOrderFulfillment/4/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:28,361 - logic_logger - INFO
..SysTaskOrderFulfillment[4] {Update - client} id: 4, order_id: 13, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 13 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:28.349930, decided_by: None, decided_on: None  row: 0x109edfac0  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,361 - logic_logger - INFO
..SysTaskOrderFulfillment[4] {State task_status: Queued --claim--> Claimed} id: 4, order_id: 13, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 13 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:28.349930, decided_by: None, decided_on: None  row: 0x109edfac0  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,361 - logic_logger - INFO
..SysTaskOrderFulfillment[4] {Formula claimed_by} id: 4, order_id: 13, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 13 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:28.349930, decided_by: None, decided_on: None  row: 0x109edfac0  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,361 - logic_logger - INFO
..SysTaskOrderFulfillment[4] {Formula claimed_on} id: 4, order_id: 13, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:28.361727, reason: Order 13 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:28.349930, decided_by: None, decided_on: None  row: 0x109edfac0  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,361 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f460, at=19:04:28.361, user=wes, request=POST /api/SysTaskOrderFulfillment/4/claim)   										 - 2026-12-26 19:04:28,361 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f460, at=19:04:28.362, user=wes, request=POST /api/SysTaskOrderFulfillment/4/claim)   										 - 2026-12-26 19:04:28,362 - logic_logger - INFO
..SysTaskOrderFulfillment[4] {AfterFlush Event} id: 4, order_id: 13, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:28.361727, reason: Order 13 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:28.349930, decided_by: None, decided_on: None  row: 0x109edfac0  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,362 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A cancelled Order sends no message ✅ (0.56 s)
&emsp;  Scenario: A cancelled Order sends no message  
&emsp;&emsp;    Given an Order of 2 Gadget ready to ship  
&emsp;&emsp;    When sam presses cancel on the Order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Order status is "Cancelled"  
&emsp;&emsp;    And nothing is sent to order_shipped  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A cancelled Order sends no message
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    9. Derive Item.unit_price as Copy(product.unit_price)  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    12. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    13. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    17. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    18. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
```
**Logic Log** in Scenario: A cancelled Order sends no message (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36fdf0, at=19:04:28.885, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:28,885 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ad8f070  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,885 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ad8f070  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,886 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ad8f070  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,886 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fdf0, at=19:04:28.887, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:28,887 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fdf0, at=19:04:28.888, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:28,888 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ad8f070  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,888 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ad8f070  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,888 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4050, at=19:04:28.894, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:28,894 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 14, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ada9ad0  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,894 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 14, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ada9ad0  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,895 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 14, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ada9ad0  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,895 - logic_logger - INFO
....Order[14] {Update - Adjusting order: item_count, amount_total} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc2990  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,895 - logic_logger - INFO
......Customer[8] {Update - Adjusting customer: balance} id: 8, name: Test 1798340668873862000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10add9850  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,895 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4050, at=19:04:28.897, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:28,897 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4050, at=19:04:28.898, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:28,898 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc2990  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,898 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc2990  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,898 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4270, at=19:04:28.903, user=sam, request=POST /api/Order/14/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:28,903 - logic_logger - INFO
..Order[14] {Update - client} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10adc2fd0  session: 0x10ade4270  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,904 - logic_logger - INFO
..Order[14] {State order_status: Started --submit--> Ready to Ship} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10adc2fd0  session: 0x10ade4270  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,904 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edfac0  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,905 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 14 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edfac0  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,906 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 14 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edfac0  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,906 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 14 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x109edfac0  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,906 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 14 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:28.906923, decided_by: None, decided_on: None  row: 0x109edfac0  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,906 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4270, at=19:04:28.907, user=sam, request=POST /api/Order/14/submit)   										 - 2026-12-26 19:04:28,907 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4270, at=19:04:28.907, user=sam, request=POST /api/Order/14/submit)   										 - 2026-12-26 19:04:28,907 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10adc2fd0  session: 0x10ade4270  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,907 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10adc2fd0  session: 0x10ade4270  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,907 - logic_logger - INFO
....SysTaskOrderFulfillment[5] {AfterFlush Event} id: 5, order_id: 14, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 14 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:28.906923, decided_by: None, decided_on: None  row: 0x109edfac0  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:28,907 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fdf0, at=19:04:28.914, user=sam, request=POST /api/Order/14/cancel) (sqlalchemy before_flush)			 - 2026-12-26 19:04:28,914 - logic_logger - INFO
..Order[14] {Update - client} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10ad8f750  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,915 - logic_logger - INFO
..Order[14] {State order_status: Ready to Ship --cancel--> Cancelled} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Cancelled, item_count: 1  row: 0x10ad8f750  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,915 - logic_logger - INFO
....Customer[8] {Update - Adjusting customer: balance} id: 8, name: Test 1798340668873862000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a2454d0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,915 - logic_logger - INFO
....SysTaskOrderFulfillment[5] {Update - Order 14 cancelled} id: 5, order_id: 14, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 14 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:28.906923, decided_by: None, decided_on: None  row: 0x109edfa10  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,917 - logic_logger - INFO
....SysTaskOrderFulfillment[5] {State task_status: Queued --withdraw--> Withdrawn} id: 5, order_id: 14, task_status:  [Queued-->] Withdrawn, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 14 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:28.906923, decided_by: None, decided_on: None  row: 0x109edfa10  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,917 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fdf0, at=19:04:28.917, user=sam, request=POST /api/Order/14/cancel)   										 - 2026-12-26 19:04:28,917 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fdf0, at=19:04:28.918, user=sam, request=POST /api/Order/14/cancel)   										 - 2026-12-26 19:04:28,918 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Cancelled, item_count: 1  row: 0x10ad8f750  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,918 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Cancelled, item_count: 1  row: 0x10ad8f750  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,918 - logic_logger - INFO
....SysTaskOrderFulfillment[5] {AfterFlush Event} id: 5, order_id: 14, task_status:  [Queued-->] Withdrawn, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 14 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:28.906923, decided_by: None, decided_on: None  row: 0x109edfa10  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:28,918 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing a Shipped Order sends no second message ✅ (0.57 s)
&emsp;  Scenario: Changing a Shipped Order sends no second message  
&emsp;&emsp;    Given an Order of 2 Gadget ready to ship  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    And wes presses ship on the fulfillment task  
&emsp;&emsp;    When sam changes the Order notes  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Order id is sent to order_shipped once  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing a Shipped Order sends no second message
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. State Rule Order.order_status (action: order_action)  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    10. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    16. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    17. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    18. RowEvent SysTaskOrderFulfillment._request_order_ship() name: ship_order  
```
**Logic Log** in Scenario: Changing a Shipped Order sends no second message (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:29.444, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:29,444 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ad5bcf0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,444 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ad5bcf0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,444 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ad5bcf0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,444 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:29.445, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:29,445 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:29.446, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:29,446 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ad5bcf0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,446 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ad5bcf0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,446 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f8a0, at=19:04:29.452, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:29,452 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 15, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10add8850  session: 0x10a36f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,453 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 15, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10add8850  session: 0x10a36f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,453 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 15, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10add8850  session: 0x10a36f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,453 - logic_logger - INFO
....Order[15] {Update - Adjusting order: item_count, amount_total} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc1bd0  session: 0x10a36f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,454 - logic_logger - INFO
......Customer[9] {Update - Adjusting customer: balance} id: 9, name: Test 1798340669431713000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10adaa3d0  session: 0x10a36f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,454 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f8a0, at=19:04:29.456, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:29,456 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f8a0, at=19:04:29.457, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:29,457 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc1bd0  session: 0x10a36f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,457 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc1bd0  session: 0x10a36f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,457 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f350, at=19:04:29.462, user=sam, request=POST /api/Order/15/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:29,462 - logic_logger - INFO
..Order[15] {Update - client} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10adc1a90  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,463 - logic_logger - INFO
..Order[15] {State order_status: Started --submit--> Ready to Ship} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10adc1a90  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,463 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edfcd0  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,464 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 15 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edfcd0  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,464 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 15 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edfcd0  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,465 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 15 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x109edfcd0  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,465 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 15 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:29.465834, decided_by: None, decided_on: None  row: 0x109edfcd0  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,465 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f350, at=19:04:29.466, user=sam, request=POST /api/Order/15/submit)   										 - 2026-12-26 19:04:29,466 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f350, at=19:04:29.466, user=sam, request=POST /api/Order/15/submit)   										 - 2026-12-26 19:04:29,466 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10adc1a90  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,466 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10adc1a90  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,466 - logic_logger - INFO
....SysTaskOrderFulfillment[6] {AfterFlush Event} id: 6, order_id: 15, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 15 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:29.465834, decided_by: None, decided_on: None  row: 0x109edfcd0  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:29,466 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f350, at=19:04:29.476, user=wes, request=POST /api/SysTaskOrderFulfillment/6/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:29,476 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Update - client} id: 6, order_id: 15, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 15 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:29.465834, decided_by: None, decided_on: None  row: 0x109edfcd0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,476 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {State task_status: Queued --claim--> Claimed} id: 6, order_id: 15, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 15 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:29.465834, decided_by: None, decided_on: None  row: 0x109edfcd0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,477 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Formula claimed_by} id: 6, order_id: 15, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 15 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:29.465834, decided_by: None, decided_on: None  row: 0x109edfcd0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,477 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Formula claimed_on} id: 6, order_id: 15, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:29.477421, reason: Order 15 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:29.465834, decided_by: None, decided_on: None  row: 0x109edfcd0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,477 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f350, at=19:04:29.477, user=wes, request=POST /api/SysTaskOrderFulfillment/6/claim)   										 - 2026-12-26 19:04:29,477 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f350, at=19:04:29.477, user=wes, request=POST /api/SysTaskOrderFulfillment/6/claim)   										 - 2026-12-26 19:04:29,477 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {AfterFlush Event} id: 6, order_id: 15, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:29.477421, reason: Order 15 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:29.465834, decided_by: None, decided_on: None  row: 0x109edfcd0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,477 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fac0, at=19:04:29.484, user=wes, request=POST /api/SysTaskOrderFulfillment/6/ship) (sqlalchemy before_flush)			 - 2026-12-26 19:04:29,484 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Update - client} id: 6, order_id: 15, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:29.477421, reason: Order 15 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:29.465834, decided_by: None, decided_on: None  row: 0x109edfa10  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,484 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {State task_status: Claimed --ship--> Shipped} id: 6, order_id: 15, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:29.477421, reason: Order 15 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:29.465834, decided_by: None, decided_on: None  row: 0x109edfa10  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,484 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Formula decided_by} id: 6, order_id: 15, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:29.477421, reason: Order 15 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:29.465834, decided_by:  [None-->] wes, decided_on: None  row: 0x109edfa10  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,484 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Formula decided_on} id: 6, order_id: 15, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:29.477421, reason: Order 15 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:29.465834, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-26 19:04:29.484819  row: 0x109edfa10  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,484 - logic_logger - INFO
....Order[15] {Update - shipped on fulfillment task 6} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10adc0f50  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,485 - logic_logger - INFO
....Order[15] {State order_status: Ready to Ship --ship--> Shipped} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10adc0f50  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,485 - logic_logger - INFO
....Order[15] {Formula date_shipped} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10adc0f50  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,485 - logic_logger - INFO
......Customer[9] {Update - Adjusting customer: balance} id: 9, name: Test 1798340669431713000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10add88d0  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,485 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fac0, at=19:04:29.486, user=wes, request=POST /api/SysTaskOrderFulfillment/6/ship)   										 - 2026-12-26 19:04:29,486 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fac0, at=19:04:29.487, user=wes, request=POST /api/SysTaskOrderFulfillment/6/ship)   										 - 2026-12-26 19:04:29,487 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {AfterFlush Event} id: 6, order_id: 15, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:29.477421, reason: Order 15 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:29.465834, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-26 19:04:29.484819  row: 0x109edfa10  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,487 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10adc0f50  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,487 - logic_logger - INFO
....Order[15] {publish_kafka_message: topic='order_shipped', key={'id': 15} [Note: **Kafka not enabled**]} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10adc0f50  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,487 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10adc0f50  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,487 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:29.490, user=sam, request=PATCH /api/Order/15/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:29,490 - logic_logger - INFO
..Order[15] {Update - client} id: 15, notes:  [behave test-->] behave test: notes changed, customer_id: 9, CreatedOn: None, date_shipped: 2026-12-26, amount_total: 300.0000000000, order_status: Shipped, item_count: 1  row: 0x10adc1950  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,490 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:29.491, user=sam, request=PATCH /api/Order/15/)   										 - 2026-12-26 19:04:29,491 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:29.492, user=sam, request=PATCH /api/Order/15/)   										 - 2026-12-26 19:04:29,492 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes:  [behave test-->] behave test: notes changed, customer_id: 9, CreatedOn: None, date_shipped: 2026-12-26, amount_total: 300.0000000000, order_status: Shipped, item_count: 1  row: 0x10adc1950  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,492 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes:  [behave test-->] behave test: notes changed, customer_id: 9, CreatedOn: None, date_shipped: 2026-12-26, amount_total: 300.0000000000, order_status: Shipped, item_count: 1  row: 0x10adc1950  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:29,492 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Check Credit  

&nbsp;
&nbsp;

#### Scenario: Order within the credit limit is accepted ✅ (0.05 s)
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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order within the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36f460, at=19:04:30.018, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,018 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10adc2e90  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,018 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10adc2e90  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,018 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2e90  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,019 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f460, at=19:04:30.020, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,020 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f460, at=19:04:30.020, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,020 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2e90  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,021 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2e90  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,021 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4050, at=19:04:30.026, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,026 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 16, product_id: 1, quantity: 4, amount: None, unit_price: None  row: 0x10add9ad0  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,026 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 16, product_id: 1, quantity: 4, amount: None, unit_price: 150.0000000000  row: 0x10add9ad0  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,027 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 16, product_id: 1, quantity: 4, amount: 600.0000000000, unit_price: 150.0000000000  row: 0x10add9ad0  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,027 - logic_logger - INFO
....Order[16] {Update - Adjusting order: item_count, amount_total} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 600.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc39d0  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,027 - logic_logger - INFO
......Customer[10] {Update - Adjusting customer: balance} id: 10, name: Test 1798340670006558000, balance:  [0E-10-->] 600.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ae00450  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,028 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4050, at=19:04:30.029, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,029 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4050, at=19:04:30.030, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,030 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 600.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc39d0  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,030 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 600.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc39d0  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,030 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order exactly at the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:30.057, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,057 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10adc14f0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,057 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10adc14f0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,057 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc14f0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,057 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:30.058, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,058 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:30.058, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,058 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc14f0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,058 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc14f0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,059 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fdf0, at=19:04:30.062, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,062 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 17, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10ae02bd0  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,062 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 17, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10ae02bd0  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,063 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 17, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10ae02bd0  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,063 - logic_logger - INFO
....Order[17] {Update - Adjusting order: item_count, amount_total} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc11d0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,063 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Test 1798340670051627000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 1500.0000000000, email: None, email_opt_out: None  row: 0x10ad5ded0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,063 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fdf0, at=19:04:30.064, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,064 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fdf0, at=19:04:30.065, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,065 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc11d0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,065 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc11d0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,065 - logic_logger - INFO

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
    3. RowEvent Order._send_order_shipped() name: send_order_shipped  
    4. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    6. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order over the credit limit is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ade45a0, at=19:04:30.076, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,076 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10adc2b70  session: 0x10ade45a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,076 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10adc2b70  session: 0x10ade45a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,076 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2b70  session: 0x10ade45a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,076 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade45a0, at=19:04:30.076, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,076 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade45a0, at=19:04:30.077, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,077 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2b70  session: 0x10ade45a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,077 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2b70  session: 0x10ade45a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,077 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4050, at=19:04:30.080, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,080 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 18, product_id: 1, quantity: 7, amount: None, unit_price: None  row: 0x10ad5fb50  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,080 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 18, product_id: 1, quantity: 7, amount: None, unit_price: 150.0000000000  row: 0x10ad5fb50  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,080 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 18, product_id: 1, quantity: 7, amount: 1050.0000000000, unit_price: 150.0000000000  row: 0x10ad5fb50  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,081 - logic_logger - INFO
....Order[18] {Update - Adjusting order: item_count, amount_total} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1050.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad5ad50  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,081 - logic_logger - INFO
......Customer[12] {Update - Adjusting customer: balance} id: 12, name: Test 1798340670071317000, balance:  [0E-10-->] 1050.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10addb550  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,081 - logic_logger - INFO
......Customer[12] {Constraint Failure (Customer.credit_limit_check): Customer Test 1798340670071317000: balance (1050.0000000000) exceeds credit limit (1000.0000000000)} id: 12, name: Test 1798340670071317000, balance:  [0E-10-->] 1050.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10addb550  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,081 - logic_logger - INFO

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
    3. RowEvent Order._send_order_shipped() name: send_order_shipped  
    4. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    6. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Raising a quantity over the credit limit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ade4f30, at=19:04:30.097, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,097 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aef7430  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,097 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aef7430  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,097 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef7430  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,097 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4f30, at=19:04:30.098, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,098 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4f30, at=19:04:30.098, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,098 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef7430  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,099 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef7430  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,099 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f460, at=19:04:30.102, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,102 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 19, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10addb3d0  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,102 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 19, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10addb3d0  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,103 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 19, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10addb3d0  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,103 - logic_logger - INFO
....Order[19] {Update - Adjusting order: item_count, amount_total} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc2c10  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,103 - logic_logger - INFO
......Customer[13] {Update - Adjusting customer: balance} id: 13, name: Test 1798340670091799000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ae02850  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,103 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f460, at=19:04:30.104, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,104 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f460, at=19:04:30.105, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,105 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc2c10  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,105 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc2c10  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,105 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f8a0, at=19:04:30.109, user=sam, request=PATCH /api/Item/18/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,109 - logic_logger - INFO
..Item[18] {Update - client} id: 18, order_id: 19, product_id: 1, quantity:  [2-->] 7, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10addacd0  session: 0x10a36f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,109 - logic_logger - INFO
..Item[18] {Formula amount} id: 18, order_id: 19, product_id: 1, quantity:  [2-->] 7, amount:  [300.0000000000-->] 1050.0000000000, unit_price: 150.0000000000  row: 0x10addacd0  session: 0x10a36f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,109 - logic_logger - INFO
....Order[19] {Update - Adjusting order: amount_total} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 1050.0000000000, order_status: Started, item_count: 1  row: 0x10adc1630  session: 0x10a36f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,109 - logic_logger - INFO
......Customer[13] {Update - Adjusting customer: balance} id: 13, name: Test 1798340670091799000, balance:  [300.0000000000-->] 1050.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ae01850  session: 0x10a36f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,110 - logic_logger - INFO
......Customer[13] {Constraint Failure (Customer.credit_limit_check): Customer Test 1798340670091799000: balance (1050.0000000000) exceeds credit limit (1000.0000000000)} id: 13, name: Test 1798340670091799000, balance:  [300.0000000000-->] 1050.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ae01850  session: 0x10a36f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,110 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Changing a quantity adjusts the balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ade49e0, at=19:04:30.120, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,120 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10adc1a90  session: 0x10ade49e0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,120 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10adc1a90  session: 0x10ade49e0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,120 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc1a90  session: 0x10ade49e0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,120 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade49e0, at=19:04:30.121, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,121 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade49e0, at=19:04:30.121, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,121 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc1a90  session: 0x10ade49e0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,121 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc1a90  session: 0x10ade49e0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,121 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade47c0, at=19:04:30.124, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,124 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 20, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ad5f350  session: 0x10ade47c0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,124 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 20, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ad5f350  session: 0x10ade47c0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,125 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 20, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ad5f350  session: 0x10ade47c0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,125 - logic_logger - INFO
....Order[20] {Update - Adjusting order: item_count, amount_total} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aef62b0  session: 0x10ade47c0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,125 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1798340670115842000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af0c8d0  session: 0x10ade47c0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,125 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade47c0, at=19:04:30.126, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,126 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade47c0, at=19:04:30.127, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,127 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aef62b0  session: 0x10ade47c0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,127 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10aef62b0  session: 0x10ade47c0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,127 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade48d0, at=19:04:30.130, user=sam, request=PATCH /api/Item/19/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,130 - logic_logger - INFO
..Item[19] {Update - client} id: 19, order_id: 20, product_id: 1, quantity:  [2-->] 5, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ae02950  session: 0x10ade48d0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,130 - logic_logger - INFO
..Item[19] {Formula amount} id: 19, order_id: 20, product_id: 1, quantity:  [2-->] 5, amount:  [300.0000000000-->] 750.0000000000, unit_price: 150.0000000000  row: 0x10ae02950  session: 0x10ade48d0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,130 - logic_logger - INFO
....Order[20] {Update - Adjusting order: amount_total} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 750.0000000000, order_status: Started, item_count: 1  row: 0x10aef7390  session: 0x10ade48d0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,131 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1798340670115842000, balance:  [300.0000000000-->] 750.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af0ec50  session: 0x10ade48d0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,131 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade48d0, at=19:04:30.132, user=sam, request=PATCH /api/Item/19/)   										 - 2026-12-26 19:04:30,132 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade48d0, at=19:04:30.133, user=sam, request=PATCH /api/Item/19/)   										 - 2026-12-26 19:04:30,133 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 750.0000000000, order_status: Started, item_count: 1  row: 0x10aef7390  session: 0x10ade48d0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,133 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 750.0000000000, order_status: Started, item_count: 1  row: 0x10aef7390  session: 0x10ade48d0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,133 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Deleting an Item reduces the balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36f8a0, at=19:04:30.147, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,147 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10adc2c10  session: 0x10a36f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,147 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10adc2c10  session: 0x10a36f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,147 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2c10  session: 0x10a36f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,147 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f8a0, at=19:04:30.148, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,148 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f8a0, at=19:04:30.148, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,148 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2c10  session: 0x10a36f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,148 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2c10  session: 0x10a36f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,148 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fac0, at=19:04:30.151, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,151 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 21, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ae018d0  session: 0x10a36fac0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,151 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 21, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ae018d0  session: 0x10a36fac0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,152 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 21, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ae018d0  session: 0x10a36fac0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,152 - logic_logger - INFO
....Order[21] {Update - Adjusting order: item_count, amount_total} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad5aad0  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,152 - logic_logger - INFO
......Customer[15] {Update - Adjusting customer: balance} id: 15, name: Test 1798340670143034000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af0c350  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,152 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fac0, at=19:04:30.153, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,153 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fac0, at=19:04:30.153, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,153 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad5aad0  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,153 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad5aad0  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,153 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fdf0, at=19:04:30.157, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,157 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 21, product_id: 2, quantity: 3, amount: None, unit_price: None  row: 0x10ae03d50  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,157 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 21, product_id: 2, quantity: 3, amount: None, unit_price: 90.0000000000  row: 0x10ae03d50  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,157 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 21, product_id: 2, quantity: 3, amount: 270.0000000000, unit_price: 90.0000000000  row: 0x10ae03d50  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,157 - logic_logger - INFO
....Order[21] {Update - Adjusting order: item_count, amount_total} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 570.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10aef6530  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,157 - logic_logger - INFO
......Customer[15] {Update - Adjusting customer: balance} id: 15, name: Test 1798340670143034000, balance:  [300.0000000000-->] 570.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af0d6d0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,158 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fdf0, at=19:04:30.158, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,158 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fdf0, at=19:04:30.159, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,159 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 570.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10aef6530  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,159 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 570.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10aef6530  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,159 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f460, at=19:04:30.162, user=sam, request=DELETE /api/Item/20/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,162 - logic_logger - INFO
..Item[20] {Delete - client} id: 20, order_id: 21, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ae031d0  session: 0x10a36f460  ins_upd_dlt: dlt, initial: dlt - 2026-12-26 19:04:30,163 - logic_logger - INFO
....Order[21] {Update - Adjusting order: item_count, amount_total} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [570.0000000000-->] 270.0000000000, order_status: Started, item_count:  [2-->] 1  row: 0x10aef6350  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,163 - logic_logger - INFO
......Customer[15] {Update - Adjusting customer: balance} id: 15, name: Test 1798340670143034000, balance:  [570.0000000000-->] 270.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af0fa50  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,163 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f460, at=19:04:30.164, user=sam, request=DELETE /api/Item/20/)   										 - 2026-12-26 19:04:30,164 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f460, at=19:04:30.165, user=sam, request=DELETE /api/Item/20/)   										 - 2026-12-26 19:04:30,165 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [570.0000000000-->] 270.0000000000, order_status: Started, item_count:  [2-->] 1  row: 0x10aef6350  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,165 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [570.0000000000-->] 270.0000000000, order_status: Started, item_count:  [2-->] 1  row: 0x10aef6350  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,165 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Moving an Order to another Customer adjusts both balances (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36f460, at=19:04:30.178, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,178 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aef60d0  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,178 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aef60d0  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,178 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef60d0  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,178 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f460, at=19:04:30.179, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,179 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f460, at=19:04:30.179, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,179 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef60d0  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,179 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef60d0  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,179 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fdf0, at=19:04:30.182, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,182 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 22, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10add9ad0  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,182 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 22, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10add9ad0  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,183 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 22, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10add9ad0  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,183 - logic_logger - INFO
....Order[22] {Update - Adjusting order: item_count, amount_total} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad5ad50  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,183 - logic_logger - INFO
......Customer[16] {Update - Adjusting customer: balance} id: 16, name: Test 1798340670174004000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ae02cd0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,183 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fdf0, at=19:04:30.184, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,184 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fdf0, at=19:04:30.185, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,185 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad5ad50  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,185 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad5ad50  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,185 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36e8b0, at=19:04:30.192, user=sam, request=PATCH /api/Order/22/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,192 - logic_logger - INFO
..Order[22] {Update - client} id: 22, notes: behave test, customer_id:  [16-->] 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10adc3570  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,192 - logic_logger - INFO
....Customer[17] {Update - Adjusting customer: balance, balance} id: 17, name: Test 1798340670187054000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af0f2d0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,192 - logic_logger - INFO
....Customer[16] {Update - Adjusting Old customer} id: 16, name: Test 1798340670174004000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af0f0d0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,193 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36e8b0, at=19:04:30.193, user=sam, request=PATCH /api/Order/22/)   										 - 2026-12-26 19:04:30,193 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e8b0, at=19:04:30.194, user=sam, request=PATCH /api/Order/22/)   										 - 2026-12-26 19:04:30,194 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id:  [16-->] 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10adc3570  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,194 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id:  [16-->] 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10adc3570  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,194 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Moving an Item to another Order adjusts both Orders (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ade4050, at=19:04:30.206, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,206 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10adc2710  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,206 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10adc2710  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,206 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2710  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,207 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4050, at=19:04:30.207, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,207 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4050, at=19:04:30.207, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,207 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2710  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,207 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2710  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,207 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4c00, at=19:04:30.210, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,210 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 23, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10af0d550  session: 0x10ade4c00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,211 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 23, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10af0d550  session: 0x10ade4c00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,211 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 23, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10af0d550  session: 0x10ade4c00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,211 - logic_logger - INFO
....Order[23] {Update - Adjusting order: item_count, amount_total} id: 23, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2c9b0  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,211 - logic_logger - INFO
......Customer[18] {Update - Adjusting customer: balance} id: 18, name: Test 1798340670202172000, balance:  [0E-10-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ad5c6d0  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,212 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4c00, at=19:04:30.213, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,213 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4c00, at=19:04:30.213, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,213 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2c9b0  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,213 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2c9b0  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,213 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f020, at=19:04:30.216, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,216 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10adc14f0  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,216 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10adc14f0  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,216 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc14f0  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,216 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f020, at=19:04:30.217, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,217 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f020, at=19:04:30.217, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,217 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc14f0  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,217 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc14f0  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,217 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36e8b0, at=19:04:30.220, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,220 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 24, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ad5f850  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,220 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 24, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ad5f850  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,221 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 24, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ad5f850  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,221 - logic_logger - INFO
....Order[24] {Update - Adjusting order: item_count, amount_total} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc34d0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,221 - logic_logger - INFO
......Customer[18] {Update - Adjusting customer: balance} id: 18, name: Test 1798340670202172000, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ae013d0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,221 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36e8b0, at=19:04:30.222, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,222 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e8b0, at=19:04:30.222, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,222 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc34d0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,222 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc34d0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,222 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:30.226, user=sam, request=PATCH /api/Item/23/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,226 - logic_logger - INFO
..Item[23] {Update - client} id: 23, order_id:  [23-->] 24, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ad5ded0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,226 - logic_logger - INFO
..Item[23] {Prune Formula: amount [['quantity', 'unit_price']]} id: 23, order_id:  [23-->] 24, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ad5ded0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,226 - logic_logger - INFO
....Order[24] {Update - Adjusting order: item_count, item_count, amount_total, amount_total} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10ad5b9d0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,227 - logic_logger - INFO
......Customer[18] {Update - Adjusting customer: balance} id: 18, name: Test 1798340670202172000, balance:  [390.0000000000-->] 690.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10addacd0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,227 - logic_logger - INFO
....Order[23] {Update - Adjusting Old order} id: 23, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, order_status: Started, item_count:  [1-->] 0  row: 0x10ad5ad50  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,228 - logic_logger - INFO
......Customer[18] {Update - Adjusting customer: balance} id: 18, name: Test 1798340670202172000, balance:  [690.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10addacd0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,228 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:30.229, user=sam, request=PATCH /api/Item/23/)   										 - 2026-12-26 19:04:30,229 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:30.229, user=sam, request=PATCH /api/Item/23/)   										 - 2026-12-26 19:04:30,229 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10ad5b9d0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,229 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000, order_status: Started, item_count:  [1-->] 2  row: 0x10ad5b9d0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,229 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, order_status: Started, item_count:  [1-->] 0  row: 0x10ad5ad50  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,229 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, order_status: Started, item_count:  [1-->] 0  row: 0x10ad5ad50  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,229 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Changing the Product re-copies the price (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36e7a0, at=19:04:30.249, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,249 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aef6b70  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,249 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aef6b70  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,249 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef6b70  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,249 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36e7a0, at=19:04:30.250, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,250 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e7a0, at=19:04:30.250, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,250 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef6b70  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,250 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef6b70  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,250 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fac0, at=19:04:30.253, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,253 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 25, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10af0ee50  session: 0x10a36fac0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,253 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 25, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10af0ee50  session: 0x10a36fac0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,253 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 25, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10af0ee50  session: 0x10a36fac0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,253 - logic_logger - INFO
....Order[25] {Update - Adjusting order: item_count, amount_total} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad5b570  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,253 - logic_logger - INFO
......Customer[19] {Update - Adjusting customer: balance} id: 19, name: Test 1798340670244577000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af0f7d0  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,254 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fac0, at=19:04:30.255, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,255 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fac0, at=19:04:30.255, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,255 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad5b570  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,255 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10ad5b570  session: 0x10a36fac0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,255 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fdf0, at=19:04:30.259, user=sam, request=PATCH /api/Item/25/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,259 - logic_logger - INFO
..Item[25] {Update - client} id: 25, order_id: 25, product_id:  [1-->] 2, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10af0c7d0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,259 - logic_logger - INFO
..Item[25] {copy_rules for role: product - unit_price} id: 25, order_id: 25, product_id:  [1-->] 2, quantity: 2, amount: 300.0000000000, unit_price:  [150.0000000000-->] 90.0000000000  row: 0x10af0c7d0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,259 - logic_logger - INFO
..Item[25] {Formula amount} id: 25, order_id: 25, product_id:  [1-->] 2, quantity: 2, amount:  [300.0000000000-->] 180.0000000000, unit_price:  [150.0000000000-->] 90.0000000000  row: 0x10af0c7d0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,259 - logic_logger - INFO
....Order[25] {Update - Adjusting order: amount_total} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 180.0000000000, order_status: Started, item_count: 1  row: 0x10adc3610  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,259 - logic_logger - INFO
......Customer[19] {Update - Adjusting customer: balance} id: 19, name: Test 1798340670244577000, balance:  [300.0000000000-->] 180.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a367f50  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,260 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fdf0, at=19:04:30.261, user=sam, request=PATCH /api/Item/25/)   										 - 2026-12-26 19:04:30,261 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fdf0, at=19:04:30.261, user=sam, request=PATCH /api/Item/25/)   										 - 2026-12-26 19:04:30,261 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 180.0000000000, order_status: Started, item_count: 1  row: 0x10adc3610  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,261 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 180.0000000000, order_status: Started, item_count: 1  row: 0x10adc3610  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,261 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_approval_task() name: to_approval_queue  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    17. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
```
**Logic Log** in Scenario: Submitting an Order over 1,000 sends it for approval (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:30.276, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,276 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10adc2490  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,276 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10adc2490  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,276 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2490  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,276 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:30.276, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,276 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:30.277, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,277 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2490  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,277 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2490  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,277 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4050, at=19:04:30.280, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,280 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 26, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10ae01ad0  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,280 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 26, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10ae01ad0  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,280 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 26, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10ae01ad0  session: 0x10ade4050  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,280 - logic_logger - INFO
....Order[26] {Update - Adjusting order: item_count, amount_total} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2d4f0  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,280 - logic_logger - INFO
......Customer[20] {Update - Adjusting customer: balance} id: 20, name: Test 1798340670271638000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10af35050  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,281 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4050, at=19:04:30.282, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,282 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4050, at=19:04:30.282, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,282 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2d4f0  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,282 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2d4f0  session: 0x10ade4050  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,282 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade46b0, at=19:04:30.286, user=sam, request=POST /api/Order/26/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,286 - logic_logger - INFO
..Order[26] {Update - client} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10af2db30  session: 0x10ade46b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,286 - logic_logger - INFO
..Order[26] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2db30  session: 0x10ade46b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,286 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 26 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 26 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 26 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.288707, reason: Order 26 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.288707, reason: Order 26 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.288707, reason: Order 26 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.288932, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ade46b0, at=19:04:30.289, user=sam, request=POST /api/Order/26/submit)   										 - 2026-12-26 19:04:30,289 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade46b0, at=19:04:30.289, user=sam, request=POST /api/Order/26/submit)   										 - 2026-12-26 19:04:30,289 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2db30  session: 0x10ade46b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,289 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2db30  session: 0x10ade46b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,289 - logic_logger - INFO
....SysTaskOrderApproval[4] {AfterFlush Event} id: 4, order_id: 26, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.288707, reason: Order 26 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.288932, created_amount_total: 1500.0000000000  (+7 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales manager claims, and a second claim is rejected ✅ (0.06 s)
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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_approval_task() name: to_approval_queue  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    17. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    21. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    22. Constraint SysTaskOrderApproval.claim_by_team  
```
**Logic Log** in Scenario: Warehouse cannot claim an approval (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36e7a0, at=19:04:30.370, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,370 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af2d090  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,370 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af2d090  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,370 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2d090  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,370 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36e7a0, at=19:04:30.370, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,370 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e7a0, at=19:04:30.371, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,371 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2d090  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,371 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2d090  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,371 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ee00, at=19:04:30.374, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,374 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 28, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10a1e3150  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,374 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 28, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10a1e3150  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,374 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 28, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10a1e3150  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,374 - logic_logger - INFO
....Order[28] {Update - Adjusting order: item_count, amount_total} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2e210  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,374 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test 1798340670365860000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10a32f4d0  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,375 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ee00, at=19:04:30.376, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,376 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ee00, at=19:04:30.376, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,376 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2e210  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,376 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2e210  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,376 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f020, at=19:04:30.380, user=sam, request=POST /api/Order/28/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,380 - logic_logger - INFO
..Order[28] {Update - client} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10adc2170  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,380 - logic_logger - INFO
..Order[28] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10adc2170  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,380 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 28 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 28 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 28 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.382276, reason: Order 28 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.382276, reason: Order 28 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.382276, reason: Order 28 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.382462, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10a36f020, at=19:04:30.382, user=sam, request=POST /api/Order/28/submit)   										 - 2026-12-26 19:04:30,382 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f020, at=19:04:30.383, user=sam, request=POST /api/Order/28/submit)   										 - 2026-12-26 19:04:30,383 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10adc2170  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,383 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10adc2170  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,383 - logic_logger - INFO
....SysTaskOrderApproval[6] {AfterFlush Event} id: 6, order_id: 28, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.382276, reason: Order 28 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.382462, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36ef10, at=19:04:30.390, user=wes, request=POST /api/SysTaskOrderApproval/6/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,390 - logic_logger - INFO
..SysTaskOrderApproval[6] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[6] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[6] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+14 not shown)
..SysTaskOrderApproval[6] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:30.391185  (+13 not shown)
..SysTaskOrderApproval[6] {Constraint Failure (SysTaskOrderApproval.claim_by_team): Task 6 is for the sales_manager team} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:30.391185  (+13 not shown)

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_approval_task() name: to_approval_queue  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    17. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    21. State Rule SysTaskOrderApproval.task_status (action: task_action)  
```
**Logic Log** in Scenario: Holder releases the task (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:30.398, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,398 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af2ead0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,398 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af2ead0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,398 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2ead0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,398 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:30.399, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,399 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:30.399, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,399 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2ead0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,399 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2ead0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,399 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4490, at=19:04:30.402, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,402 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 29, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10add9ad0  session: 0x10ade4490  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,402 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 29, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10add9ad0  session: 0x10ade4490  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,403 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 29, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10add9ad0  session: 0x10ade4490  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,403 - logic_logger - INFO
....Order[29] {Update - Adjusting order: item_count, amount_total} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2efd0  session: 0x10ade4490  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,403 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Test 1798340670394511000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10af34ad0  session: 0x10ade4490  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,403 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4490, at=19:04:30.404, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,404 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4490, at=19:04:30.405, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,405 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2efd0  session: 0x10ade4490  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,405 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2efd0  session: 0x10ade4490  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,405 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4c00, at=19:04:30.409, user=sam, request=POST /api/Order/29/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,409 - logic_logger - INFO
..Order[29] {Update - client} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10af2f610  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,409 - logic_logger - INFO
..Order[29] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2f610  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,409 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 29 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 29 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 29 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.411606, reason: Order 29 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.411606, reason: Order 29 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.411606, reason: Order 29 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.411824, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ade4c00, at=19:04:30.412, user=sam, request=POST /api/Order/29/submit)   										 - 2026-12-26 19:04:30,412 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4c00, at=19:04:30.412, user=sam, request=POST /api/Order/29/submit)   										 - 2026-12-26 19:04:30,412 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2f610  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,412 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2f610  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,412 - logic_logger - INFO
....SysTaskOrderApproval[7] {AfterFlush Event} id: 7, order_id: 29, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.411606, reason: Order 29 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.411824, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:30.421, user=joe, request=POST /api/SysTaskOrderApproval/7/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,421 - logic_logger - INFO
..SysTaskOrderApproval[7] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[7] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[7] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[7] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.421767  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:30.421, user=joe, request=POST /api/SysTaskOrderApproval/7/claim)   										 - 2026-12-26 19:04:30,421 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:30.422, user=joe, request=POST /api/SysTaskOrderApproval/7/claim)   										 - 2026-12-26 19:04:30,422 - logic_logger - INFO
..SysTaskOrderApproval[7] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.421767  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36f570, at=19:04:30.427, user=joe, request=POST /api/SysTaskOrderApproval/7/release) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,427 - logic_logger - INFO
..SysTaskOrderApproval[7] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[7] {State task_status: Claimed --release--> Queued} task_status:  [Claimed-->] Queued  (+15 not shown)
..SysTaskOrderApproval[7] {Formula claimed_by} task_status:  [Claimed-->] Queued, claimed_by:  [joe-->] None  (+14 not shown)
..SysTaskOrderApproval[7] {Formula claimed_on} task_status:  [Claimed-->] Queued, claimed_by:  [joe-->] None, claimed_on:  [2026-12-26 19:04:30.421767-->] None  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10a36f570, at=19:04:30.428, user=joe, request=POST /api/SysTaskOrderApproval/7/release)   										 - 2026-12-26 19:04:30,428 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f570, at=19:04:30.428, user=joe, request=POST /api/SysTaskOrderApproval/7/release)   										 - 2026-12-26 19:04:30,428 - logic_logger - INFO
..SysTaskOrderApproval[7] {AfterFlush Event} task_status:  [Claimed-->] Queued, claimed_by:  [joe-->] None, claimed_on:  [2026-12-26 19:04:30.421767-->] None  (+13 not shown)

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_approval_task() name: to_approval_queue  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    17. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    21. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    22. Constraint SysTaskOrderApproval.act_by_holder  
```
**Logic Log** in Scenario: Only the holder can approve (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36f020, at=19:04:30.440, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,440 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aef79d0  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,440 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aef79d0  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,440 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef79d0  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,440 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f020, at=19:04:30.441, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,441 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f020, at=19:04:30.441, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,441 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef79d0  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,442 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef79d0  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,442 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36e7a0, at=19:04:30.444, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,444 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 30, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10ad5ef50  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,444 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 30, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10ad5ef50  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,445 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 30, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10ad5ef50  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,445 - logic_logger - INFO
....Order[30] {Update - Adjusting order: item_count, amount_total} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc3390  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,445 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: Test 1798340670436326000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aef3b50  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,445 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36e7a0, at=19:04:30.446, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,446 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e7a0, at=19:04:30.447, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,447 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc3390  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,447 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10adc3390  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,447 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f570, at=19:04:30.450, user=sam, request=POST /api/Order/30/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,450 - logic_logger - INFO
..Order[30] {Update - client} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x107738af0  session: 0x10a36f570  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,450 - logic_logger - INFO
..Order[30] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x107738af0  session: 0x10a36f570  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,450 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 30 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 30 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 30 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.452476, reason: Order 30 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.452476, reason: Order 30 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.452476, reason: Order 30 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.452662, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10a36f570, at=19:04:30.452, user=sam, request=POST /api/Order/30/submit)   										 - 2026-12-26 19:04:30,452 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f570, at=19:04:30.453, user=sam, request=POST /api/Order/30/submit)   										 - 2026-12-26 19:04:30,453 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x107738af0  session: 0x10a36f570  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,453 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x107738af0  session: 0x10a36f570  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,453 - logic_logger - INFO
....SysTaskOrderApproval[8] {AfterFlush Event} id: 8, order_id: 30, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.452476, reason: Order 30 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.452662, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:30.460, user=joe, request=POST /api/SysTaskOrderApproval/8/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,460 - logic_logger - INFO
..SysTaskOrderApproval[8] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[8] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[8] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[8] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.460948  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:30.461, user=joe, request=POST /api/SysTaskOrderApproval/8/claim)   										 - 2026-12-26 19:04:30,461 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:30.461, user=joe, request=POST /api/SysTaskOrderApproval/8/claim)   										 - 2026-12-26 19:04:30,461 - logic_logger - INFO
..SysTaskOrderApproval[8] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.460948  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36fdf0, at=19:04:30.466, user=ann, request=POST /api/SysTaskOrderApproval/8/approve) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,466 - logic_logger - INFO
..SysTaskOrderApproval[8] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[8] {State task_status: Claimed --approve--> Approved} task_status:  [Claimed-->] Approved  (+15 not shown)
..SysTaskOrderApproval[8] {Formula decided_by} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann  (+14 not shown)
..SysTaskOrderApproval[8] {Formula decided_on} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann, decided_on:  [None-->] 2026-12-26 19:04:30.467372  (+13 not shown)
..SysTaskOrderApproval[8] {Formula decided_amount_total} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann, decided_on:  [None-->] 2026-12-26 19:04:30.467372, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
..SysTaskOrderApproval[8] {Constraint Failure (SysTaskOrderApproval.act_by_holder): Task 8: only the person who claimed it can act on it} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann, decided_on:  [None-->] 2026-12-26 19:04:30.467372, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales manager approves ✅ (0.05 s)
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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_approval_task() name: to_approval_queue  
    8. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
  Item  
    9. Derive Item.unit_price as Copy(product.unit_price)  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    17. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    21. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    23. RowEvent SysTaskOrderApproval._request_order_decision() name: decide_order  
  SysTaskOrderFulfillment  
    24. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    25. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    26. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    27. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    28. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    29. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    30. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
```
**Logic Log** in Scenario: Sales manager approves (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36e7a0, at=19:04:30.475, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,475 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10adc2fd0  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,475 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10adc2fd0  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,475 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2fd0  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,475 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36e7a0, at=19:04:30.475, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,475 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e7a0, at=19:04:30.476, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,476 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2fd0  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,476 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2fd0  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,476 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:30.478, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,478 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 31, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10a291cd0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,479 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 31, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10a291cd0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,479 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 31, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10a291cd0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,479 - logic_logger - INFO
....Order[31] {Update - Adjusting order: item_count, amount_total} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2f2f0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,479 - logic_logger - INFO
......Customer[25] {Update - Adjusting customer: balance} id: 25, name: Test 1798340670471052000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ad5d050  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,479 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:30.480, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,480 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:30.481, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,481 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2f2f0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,481 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2f2f0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,481 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade47c0, at=19:04:30.484, user=sam, request=POST /api/Order/31/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,484 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10af2d9f0  session: 0x10ade47c0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,484 - logic_logger - INFO
..Order[31] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2d9f0  session: 0x10ade47c0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,484 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 31 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 31 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 31 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.486376, reason: Order 31 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.486376, reason: Order 31 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.486376, reason: Order 31 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.486561, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ade47c0, at=19:04:30.486, user=sam, request=POST /api/Order/31/submit)   										 - 2026-12-26 19:04:30,486 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade47c0, at=19:04:30.487, user=sam, request=POST /api/Order/31/submit)   										 - 2026-12-26 19:04:30,487 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2d9f0  session: 0x10ade47c0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,487 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2d9f0  session: 0x10ade47c0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,487 - logic_logger - INFO
....SysTaskOrderApproval[9] {AfterFlush Event} id: 9, order_id: 31, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.486376, reason: Order 31 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.486561, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10ade4490, at=19:04:30.494, user=joe, request=POST /api/SysTaskOrderApproval/9/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,494 - logic_logger - INFO
..SysTaskOrderApproval[9] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[9] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[9] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[9] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.495058  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ade4490, at=19:04:30.495, user=joe, request=POST /api/SysTaskOrderApproval/9/claim)   										 - 2026-12-26 19:04:30,495 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4490, at=19:04:30.495, user=joe, request=POST /api/SysTaskOrderApproval/9/claim)   										 - 2026-12-26 19:04:30,495 - logic_logger - INFO
..SysTaskOrderApproval[9] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.495058  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:30.501, user=joe, request=POST /api/SysTaskOrderApproval/9/approve) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,501 - logic_logger - INFO
..SysTaskOrderApproval[9] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[9] {State task_status: Claimed --approve--> Approved} task_status:  [Claimed-->] Approved  (+15 not shown)
..SysTaskOrderApproval[9] {Formula decided_by} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[9] {Formula decided_on} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-26 19:04:30.501619  (+13 not shown)
..SysTaskOrderApproval[9] {Formula decided_amount_total} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-26 19:04:30.501619, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[31] {Update - approved on approval task 9} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10aef72f0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,502 - logic_logger - INFO
....Order[31] {State order_status: Awaiting Approval --approve--> Ready to Ship} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1  row: 0x10aef72f0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,502 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ae12fc0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,503 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 31 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ae12fc0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,503 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 31 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ae12fc0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,503 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 31 is ready to ship, created_by: joe, created_on: None, decided_by: None, decided_on: None  row: 0x10ae12fc0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,503 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 31 is ready to ship, created_by: joe, created_on: 2026-12-26 19:04:30.503708, decided_by: None, decided_on: None  row: 0x10ae12fc0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,503 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:30.503, user=joe, request=POST /api/SysTaskOrderApproval/9/approve)   										 - 2026-12-26 19:04:30,503 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:30.504, user=joe, request=POST /api/SysTaskOrderApproval/9/approve)   										 - 2026-12-26 19:04:30,504 - logic_logger - INFO
..SysTaskOrderApproval[9] {AfterFlush Event} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-26 19:04:30.501619, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1  row: 0x10aef72f0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,504 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1  row: 0x10aef72f0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,504 - logic_logger - INFO
......SysTaskOrderFulfillment[7] {AfterFlush Event} id: 7, order_id: 31, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 31 is ready to ship, created_by: joe, created_on: 2026-12-26 19:04:30.503708, decided_by: None, decided_on: None  row: 0x10ae12fc0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,504 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_approval_task() name: to_approval_queue  
    8. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    9. Derive Item.unit_price as Copy(product.unit_price)  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    17. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    21. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    23. RowEvent SysTaskOrderApproval._request_order_decision() name: decide_order  
    24. Required SysTaskOrderApproval.reject_needs_reason decision_comment  
```
**Logic Log** in Scenario: Reject without a reason is refused (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:30.521, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,521 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aef6e90  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,521 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aef6e90  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,521 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef6e90  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,521 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:30.522, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,522 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:30.522, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,522 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef6e90  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,522 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef6e90  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,522 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade48d0, at=19:04:30.525, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,525 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 32, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10ae03cd0  session: 0x10ade48d0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,525 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 32, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10ae03cd0  session: 0x10ade48d0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,526 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 32, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10ae03cd0  session: 0x10ade48d0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,526 - logic_logger - INFO
....Order[32] {Update - Adjusting order: item_count, amount_total} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2c050  session: 0x10ade48d0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,526 - logic_logger - INFO
......Customer[26] {Update - Adjusting customer: balance} id: 26, name: Test 1798340670517146000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ae014d0  session: 0x10ade48d0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,526 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade48d0, at=19:04:30.527, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,527 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade48d0, at=19:04:30.528, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,528 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2c050  session: 0x10ade48d0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,528 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2c050  session: 0x10ade48d0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,528 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:30.531, user=sam, request=POST /api/Order/32/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,531 - logic_logger - INFO
..Order[32] {Update - client} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10af2f930  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,531 - logic_logger - INFO
..Order[32] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2f930  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,531 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 32 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 32 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 32 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.533276, reason: Order 32 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.533276, reason: Order 32 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.533276, reason: Order 32 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.533465, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:30.533, user=sam, request=POST /api/Order/32/submit)   										 - 2026-12-26 19:04:30,533 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:30.534, user=sam, request=POST /api/Order/32/submit)   										 - 2026-12-26 19:04:30,534 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2f930  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,534 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2f930  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,534 - logic_logger - INFO
....SysTaskOrderApproval[10] {AfterFlush Event} id: 10, order_id: 32, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.533276, reason: Order 32 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.533465, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36e7a0, at=19:04:30.541, user=joe, request=POST /api/SysTaskOrderApproval/10/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,541 - logic_logger - INFO
..SysTaskOrderApproval[10] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[10] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[10] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[10] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.541808  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10a36e7a0, at=19:04:30.542, user=joe, request=POST /api/SysTaskOrderApproval/10/claim)   										 - 2026-12-26 19:04:30,542 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e7a0, at=19:04:30.542, user=joe, request=POST /api/SysTaskOrderApproval/10/claim)   										 - 2026-12-26 19:04:30,542 - logic_logger - INFO
..SysTaskOrderApproval[10] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.541808  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36f460, at=19:04:30.547, user=joe, request=POST /api/SysTaskOrderApproval/10/reject) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,547 - logic_logger - INFO
..SysTaskOrderApproval[10] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[10] {State task_status: Claimed --reject--> Rejected} task_status:  [Claimed-->] Rejected  (+15 not shown)
..SysTaskOrderApproval[10] {Formula decided_by} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[10] {Formula decided_on} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-26 19:04:30.548014  (+13 not shown)
..SysTaskOrderApproval[10] {Formula decided_amount_total} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-26 19:04:30.548014, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
..SysTaskOrderApproval[10] {Required Failure (collected) (SysTaskOrderApproval.reject_needs_reason): Reject requires a reason: enter the Decision Comment first} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-26 19:04:30.548014, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[32] {Update - rejected on approval task 10} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10aef7430  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,548 - logic_logger - INFO
....Order[32] {State order_status: Awaiting Approval --reject--> Cancelled} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10aef7430  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,548 - logic_logger - INFO
......Customer[26] {Update - Adjusting customer: balance} id: 26, name: Test 1798340670517146000, balance:  [1500.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10af605d0  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,548 - logic_logger - INFO
..SysTaskOrderApproval[10] {Constraint Failures (collected): 1} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-26 19:04:30.548014, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_approval_task() name: to_approval_queue  
    8. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    9. Derive Item.unit_price as Copy(product.unit_price)  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    17. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    21. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    23. RowEvent SysTaskOrderApproval._request_order_decision() name: decide_order  
```
**Logic Log** in Scenario: Sales manager rejects with a reason (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:30.559, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,559 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10adc25d0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,559 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10adc25d0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,559 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc25d0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,559 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:30.560, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,560 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:30.560, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,560 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc25d0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,560 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc25d0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,560 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f570, at=19:04:30.563, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,563 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 33, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10af0f150  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,563 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 33, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10af0f150  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,563 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 33, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10af0f150  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,563 - logic_logger - INFO
....Order[33] {Update - Adjusting order: item_count, amount_total} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2c730  session: 0x10a36f570  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,563 - logic_logger - INFO
......Customer[27] {Update - Adjusting customer: balance} id: 27, name: Test 1798340670555356000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ad5f9d0  session: 0x10a36f570  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,564 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f570, at=19:04:30.565, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,565 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f570, at=19:04:30.565, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,565 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2c730  session: 0x10a36f570  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,565 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2c730  session: 0x10a36f570  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,565 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4f30, at=19:04:30.568, user=sam, request=POST /api/Order/33/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,568 - logic_logger - INFO
..Order[33] {Update - client} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10af2c0f0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,568 - logic_logger - INFO
..Order[33] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2c0f0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,569 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 33 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 33 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 33 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.570759, reason: Order 33 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.570759, reason: Order 33 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.570759, reason: Order 33 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.570945, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ade4f30, at=19:04:30.571, user=sam, request=POST /api/Order/33/submit)   										 - 2026-12-26 19:04:30,571 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4f30, at=19:04:30.571, user=sam, request=POST /api/Order/33/submit)   										 - 2026-12-26 19:04:30,571 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2c0f0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,571 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2c0f0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,571 - logic_logger - INFO
....SysTaskOrderApproval[11] {AfterFlush Event} id: 11, order_id: 33, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.570759, reason: Order 33 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.570945, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10ade4270, at=19:04:30.578, user=joe, request=POST /api/SysTaskOrderApproval/11/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,578 - logic_logger - INFO
..SysTaskOrderApproval[11] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[11] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[11] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[11] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.579226  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ade4270, at=19:04:30.579, user=joe, request=POST /api/SysTaskOrderApproval/11/claim)   										 - 2026-12-26 19:04:30,579 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4270, at=19:04:30.579, user=joe, request=POST /api/SysTaskOrderApproval/11/claim)   										 - 2026-12-26 19:04:30,579 - logic_logger - INFO
..SysTaskOrderApproval[11] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.579226  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10ade4160, at=19:04:30.585, user=joe, request=PATCH /api/SysTaskOrderApproval/11/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,585 - logic_logger - INFO
..SysTaskOrderApproval[11] {Update - client} decision_comment:  [None-->] customer asked for too much  (+15 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ade4160, at=19:04:30.585, user=joe, request=PATCH /api/SysTaskOrderApproval/11/)   										 - 2026-12-26 19:04:30,585 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4160, at=19:04:30.585, user=joe, request=PATCH /api/SysTaskOrderApproval/11/)   										 - 2026-12-26 19:04:30,585 - logic_logger - INFO
..SysTaskOrderApproval[11] {AfterFlush Event} decision_comment:  [None-->] customer asked for too much  (+15 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:30.592, user=joe, request=POST /api/SysTaskOrderApproval/11/reject) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,592 - logic_logger - INFO
..SysTaskOrderApproval[11] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[11] {State task_status: Claimed --reject--> Rejected} task_status:  [Claimed-->] Rejected  (+15 not shown)
..SysTaskOrderApproval[11] {Formula decided_by} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[11] {Formula decided_on} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-26 19:04:30.592926  (+13 not shown)
..SysTaskOrderApproval[11] {Formula decided_amount_total} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-26 19:04:30.592926, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[33] {Update - rejected on approval task 11} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10af2c230  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,593 - logic_logger - INFO
....Order[33] {State order_status: Awaiting Approval --reject--> Cancelled} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10af2c230  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,593 - logic_logger - INFO
......Customer[27] {Update - Adjusting customer: balance} id: 27, name: Test 1798340670555356000, balance:  [1500.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10af0c5d0  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,593 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:30.594, user=joe, request=POST /api/SysTaskOrderApproval/11/reject)   										 - 2026-12-26 19:04:30,594 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:30.595, user=joe, request=POST /api/SysTaskOrderApproval/11/reject)   										 - 2026-12-26 19:04:30,595 - logic_logger - INFO
..SysTaskOrderApproval[11] {AfterFlush Event} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-26 19:04:30.592926, decided_amount_total:  [None-->] 1500.0000000000  (+12 not shown)
....Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10af2c230  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,595 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10af2c230  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,595 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_approval_task() name: to_approval_queue  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    17. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    21. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    22. Constraint SysTaskOrderApproval.claim_by_team  
```
**Logic Log** in Scenario: Approval not decided in time is escalated (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36e7a0, at=19:04:30.610, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,610 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10adc3e30  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,610 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10adc3e30  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,610 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc3e30  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,610 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36e7a0, at=19:04:30.611, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,611 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e7a0, at=19:04:30.611, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,611 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc3e30  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,611 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc3e30  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,611 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:30.614, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,614 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 34, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10ad5eb50  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,614 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 34, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10ad5eb50  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,614 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 34, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10ad5eb50  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,614 - logic_logger - INFO
....Order[34] {Update - Adjusting order: item_count, amount_total} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2e8f0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,614 - logic_logger - INFO
......Customer[28] {Update - Adjusting customer: balance} id: 28, name: Test 1798340670605893000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ae02750  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,615 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:30.615, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,615 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:30.616, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,616 - logic_logger - INFO
....Order[34] {AfterFlush Event} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2e8f0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,616 - logic_logger - INFO
....Order[34] {AfterFlush Event} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2e8f0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,616 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4c00, at=19:04:30.619, user=sam, request=POST /api/Order/34/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,619 - logic_logger - INFO
..Order[34] {Update - client} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10af2e670  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,619 - logic_logger - INFO
..Order[34] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2e670  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,619 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 34 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 34 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 34 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.621407, reason: Order 34 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.621407, reason: Order 34 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.621407, reason: Order 34 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.621598, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ade4c00, at=19:04:30.621, user=sam, request=POST /api/Order/34/submit)   										 - 2026-12-26 19:04:30,621 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4c00, at=19:04:30.622, user=sam, request=POST /api/Order/34/submit)   										 - 2026-12-26 19:04:30,622 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2e670  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,622 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: behave test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2e670  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,622 - logic_logger - INFO
....SysTaskOrderApproval[12] {AfterFlush Event} id: 12, order_id: 34, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.621407, reason: Order 34 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.621598, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10ade47c0, at=19:04:30.629, user=joe, request=POST /api/SysTaskOrderApproval/12/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,629 - logic_logger - INFO
..SysTaskOrderApproval[12] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[12] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[12] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[12] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.629698  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ade47c0, at=19:04:30.629, user=joe, request=POST /api/SysTaskOrderApproval/12/claim)   										 - 2026-12-26 19:04:30,629 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade47c0, at=19:04:30.630, user=joe, request=POST /api/SysTaskOrderApproval/12/claim)   										 - 2026-12-26 19:04:30,630 - logic_logger - INFO
..SysTaskOrderApproval[12] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.629698  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10ade46b0, at=19:04:30.637, user=timer, run=approval_escalation@2026-12-26T19:04:30) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,637 - logic_logger - INFO
..SysTaskOrderApproval[12] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[12] {State task_status: Claimed --escalate--> Queued} task_status:  [Claimed-->] Queued  (+15 not shown)
..SysTaskOrderApproval[12] {Formula assigned_role} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director  (+14 not shown)
..SysTaskOrderApproval[12] {Formula respond_by} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-26 19:03:30.635769-->] 2026-12-28 19:04:30.638488  (+13 not shown)
..SysTaskOrderApproval[12] {Formula escalated_on} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-26 19:03:30.635769-->] 2026-12-28 19:04:30.638488, escalated_on:  [None-->] 2026-12-26 19:04:30.638617  (+12 not shown)
..SysTaskOrderApproval[12] {Formula claimed_by} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, claimed_by:  [joe-->] None, respond_by:  [2026-12-26 19:03:30.635769-->] 2026-12-28 19:04:30.638488, escalated_on:  [None-->] 2026-12-26 19:04:30.638617  (+11 not shown)
..SysTaskOrderApproval[12] {Formula claimed_on} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, claimed_by:  [joe-->] None, claimed_on:  [2026-12-26 19:04:30.629698-->] None, respond_by:  [2026-12-26 19:03:30.635769-->] 2026-12-28 19:04:30.638488, escalated_on:  [None-->] 2026-12-26 19:04:30.638617  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ade46b0, at=19:04:30.638, user=timer, run=approval_escalation@2026-12-26T19:04:30)   										 - 2026-12-26 19:04:30,638 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade46b0, at=19:04:30.639, user=timer, run=approval_escalation@2026-12-26T19:04:30)   										 - 2026-12-26 19:04:30,639 - logic_logger - INFO
..SysTaskOrderApproval[12] {AfterFlush Event} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, claimed_by:  [joe-->] None, claimed_on:  [2026-12-26 19:04:30.629698-->] None, respond_by:  [2026-12-26 19:03:30.635769-->] 2026-12-28 19:04:30.638488, escalated_on:  [None-->] 2026-12-26 19:04:30.638617  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36e7a0, at=19:04:30.655, user=joe, request=POST /api/SysTaskOrderApproval/12/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,655 - logic_logger - INFO
..SysTaskOrderApproval[12] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[12] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[12] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[12] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.655612  (+13 not shown)
..SysTaskOrderApproval[12] {Constraint Failure (SysTaskOrderApproval.claim_by_team): Task 12 is for the sales_director team} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:30.655612  (+13 not shown)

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_approval_task() name: to_approval_queue  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    17. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    21. Constraint SysTaskOrderApproval.escalate_by_timer  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
```
**Logic Log** in Scenario: A user cannot escalate (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36fdf0, at=19:04:30.676, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,676 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10ae08410  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,676 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10ae08410  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,676 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ae08410  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,676 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fdf0, at=19:04:30.677, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,677 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fdf0, at=19:04:30.677, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,677 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ae08410  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,677 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10ae08410  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,677 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36e8b0, at=19:04:30.680, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,680 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 35, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10ae03450  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,680 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 35, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10ae03450  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,681 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 35, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10ae03450  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,681 - logic_logger - INFO
....Order[35] {Update - Adjusting order: item_count, amount_total} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6f6b0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,681 - logic_logger - INFO
......Customer[29] {Update - Adjusting customer: balance} id: 29, name: Test 1798340670672094000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ad5c9d0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,681 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36e8b0, at=19:04:30.682, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,682 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e8b0, at=19:04:30.682, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,682 - logic_logger - INFO
....Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6f6b0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,682 - logic_logger - INFO
....Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6f6b0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,682 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f020, at=19:04:30.686, user=sam, request=POST /api/Order/35/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,686 - logic_logger - INFO
..Order[35] {Update - client} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10af6ecb0  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,686 - logic_logger - INFO
..Order[35] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af6ecb0  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,686 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 35 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 35 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 35 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.688378, reason: Order 35 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.688378, reason: Order 35 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.688378, reason: Order 35 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.688571, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10a36f020, at=19:04:30.688, user=sam, request=POST /api/Order/35/submit)   										 - 2026-12-26 19:04:30,688 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f020, at=19:04:30.689, user=sam, request=POST /api/Order/35/submit)   										 - 2026-12-26 19:04:30,689 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af6ecb0  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,689 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af6ecb0  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,689 - logic_logger - INFO
....SysTaskOrderApproval[13] {AfterFlush Event} id: 13, order_id: 35, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.688378, reason: Order 35 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.688571, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36fac0, at=19:04:30.696, user=joe, request=PATCH /api/SysTaskOrderApproval/13/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,696 - logic_logger - INFO
..SysTaskOrderApproval[13] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[13] {State task_status: Queued --escalate--> Queued}   (+16 not shown)
..SysTaskOrderApproval[13] {Formula assigned_role} assigned_role:  [sales_manager-->] sales_director  (+15 not shown)
..SysTaskOrderApproval[13] {Formula respond_by} assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-28 19:04:30.688378-->] 2026-12-28 19:04:30.697184  (+14 not shown)
..SysTaskOrderApproval[13] {Formula escalated_on} assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-28 19:04:30.688378-->] 2026-12-28 19:04:30.697184, escalated_on:  [None-->] 2026-12-26 19:04:30.697316  (+13 not shown)
..SysTaskOrderApproval[13] {Constraint Failure (SysTaskOrderApproval.escalate_by_timer): Task 13: escalation is done by the timer, when Respond By passes} assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-28 19:04:30.688378-->] 2026-12-28 19:04:30.697184, escalated_on:  [None-->] 2026-12-26 19:04:30.697316  (+13 not shown)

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_approval_task() name: to_approval_queue  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    17. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    21. Constraint SysTaskOrderApproval.withdraw_on_cancel  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
```
**Logic Log** in Scenario: A user cannot withdraw an approval task (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36f350, at=19:04:30.704, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,704 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af2fc50  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,704 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af2fc50  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,704 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2fc50  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,704 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f350, at=19:04:30.705, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,705 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f350, at=19:04:30.705, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,705 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2fc50  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,705 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2fc50  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,705 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ee00, at=19:04:30.708, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,708 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 36, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10ad5d350  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,708 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 36, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10ad5d350  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,708 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 36, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10ad5d350  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,708 - logic_logger - INFO
....Order[36] {Update - Adjusting order: item_count, amount_total} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6d950  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,709 - logic_logger - INFO
......Customer[30] {Update - Adjusting customer: balance} id: 30, name: Test 1798340670700415000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10af0e7d0  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,709 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ee00, at=19:04:30.710, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,710 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ee00, at=19:04:30.710, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,710 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6d950  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,710 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6d950  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,710 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade47c0, at=19:04:30.713, user=sam, request=POST /api/Order/36/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,713 - logic_logger - INFO
..Order[36] {Update - client} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10af6e7b0  session: 0x10ade47c0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,714 - logic_logger - INFO
..Order[36] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af6e7b0  session: 0x10ade47c0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,714 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 36 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 36 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 36 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.715853, reason: Order 36 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.715853, reason: Order 36 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.715853, reason: Order 36 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.716044, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ade47c0, at=19:04:30.716, user=sam, request=POST /api/Order/36/submit)   										 - 2026-12-26 19:04:30,716 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade47c0, at=19:04:30.717, user=sam, request=POST /api/Order/36/submit)   										 - 2026-12-26 19:04:30,717 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af6e7b0  session: 0x10ade47c0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,717 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af6e7b0  session: 0x10ade47c0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,717 - logic_logger - INFO
....SysTaskOrderApproval[14] {AfterFlush Event} id: 14, order_id: 36, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.715853, reason: Order 36 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.716044, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36ee00, at=19:04:30.725, user=joe, request=PATCH /api/SysTaskOrderApproval/14/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,725 - logic_logger - INFO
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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_approval_task() name: to_approval_queue  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    10. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    11. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    17. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    21. Constraint SysTaskOrderApproval.holder_by_action  
```
**Logic Log** in Scenario: Claimed By cannot be set by hand (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36e8b0, at=19:04:30.732, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,732 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x107738b90  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,733 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x107738b90  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,733 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x107738b90  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,733 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36e8b0, at=19:04:30.733, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,733 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e8b0, at=19:04:30.734, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,734 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x107738b90  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,734 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x107738b90  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,734 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fdf0, at=19:04:30.737, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,737 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 37, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10af60550  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,737 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 37, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10af60550  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,737 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 37, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10af60550  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,737 - logic_logger - INFO
....Order[37] {Update - Adjusting order: item_count, amount_total} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6e490  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,737 - logic_logger - INFO
......Customer[31] {Update - Adjusting customer: balance} id: 31, name: Test 1798340670728654000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ae03bd0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,738 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fdf0, at=19:04:30.738, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,738 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fdf0, at=19:04:30.739, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,739 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6e490  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,739 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6e490  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,739 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4160, at=19:04:30.742, user=sam, request=POST /api/Order/37/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,742 - logic_logger - INFO
..Order[37] {Update - client} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10af6e7b0  session: 0x10ade4160  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,742 - logic_logger - INFO
..Order[37] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af6e7b0  session: 0x10ade4160  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,742 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 37 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 37 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 37 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.744393, reason: Order 37 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.744393, reason: Order 37 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.744393, reason: Order 37 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.744583, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ade4160, at=19:04:30.744, user=sam, request=POST /api/Order/37/submit)   										 - 2026-12-26 19:04:30,744 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4160, at=19:04:30.745, user=sam, request=POST /api/Order/37/submit)   										 - 2026-12-26 19:04:30,745 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af6e7b0  session: 0x10ade4160  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,745 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af6e7b0  session: 0x10ade4160  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,745 - logic_logger - INFO
....SysTaskOrderApproval[15] {AfterFlush Event} id: 15, order_id: 37, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.744393, reason: Order 37 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.744583, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10ade4380, at=19:04:30.752, user=ann, request=PATCH /api/SysTaskOrderApproval/15/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,752 - logic_logger - INFO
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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    8. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    9. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    10. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    11. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    15. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    16. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    17. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    18. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    19. Constraint SysTaskOrderApproval.created_by_rule  
```
**Logic Log** in Scenario: An approval task cannot be created directly (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:30.760, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,760 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af2c370  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,760 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af2c370  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,760 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2c370  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,760 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:30.760, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,760 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:30.761, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,761 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2c370  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,761 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2c370  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,761 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:30.763, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,763 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 38, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ae015d0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,764 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 38, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ae015d0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,764 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 38, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ae015d0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,764 - logic_logger - INFO
....Order[38] {Update - Adjusting order: item_count, amount_total} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6f250  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,764 - logic_logger - INFO
......Customer[32] {Update - Adjusting customer: balance} id: 32, name: Test 1798340670755878000, balance:  [0E-10-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10af0d450  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,764 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:30.765, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,765 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:30.766, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,766 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6f250  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,766 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6f250  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,766 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f350, at=19:04:30.769, user=joe, request=POST /api/SysTaskOrderApproval/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,769 - logic_logger - INFO
..SysTaskOrderApproval[None] {Insert - client} order_id: 38  (+15 not shown)
..SysTaskOrderApproval[None] {server_defaults: task_status } order_id: 38, task_status: Queued  (+14 not shown)
..SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} order_id: 38, task_status: Queued, created_amount_total: 300.0000000000  (+13 not shown)
..SysTaskOrderApproval[None] {Formula assigned_role} order_id: 38, task_status: Queued, assigned_role: sales_manager, created_amount_total: 300.0000000000  (+12 not shown)
..SysTaskOrderApproval[None] {Formula respond_by} order_id: 38, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.770118, created_amount_total: 300.0000000000  (+11 not shown)
..SysTaskOrderApproval[None] {Formula created_by} order_id: 38, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.770118, created_by: joe, created_amount_total: 300.0000000000  (+10 not shown)
..SysTaskOrderApproval[None] {Formula created_on} order_id: 38, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.770118, created_by: joe, created_on: 2026-12-26 19:04:30.770290, created_amount_total: 300.0000000000  (+9 not shown)
..SysTaskOrderApproval[None] {Constraint Failure (SysTaskOrderApproval.created_by_rule): An approval task is created when its Order is submitted, not directly} order_id: 38, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.770118, created_by: joe, created_on: 2026-12-26 19:04:30.770290, created_amount_total: 300.0000000000  (+9 not shown)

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_approval_task() name: to_approval_queue  
    8. Constraint Order.decided_on_task  
  Item  
    9. Derive Item.unit_price as Copy(product.unit_price)  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    17. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    21. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
```
**Logic Log** in Scenario: An Order cannot be approved directly (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ade4490, at=19:04:30.777, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,777 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af6f390  session: 0x10ade4490  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,777 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af6f390  session: 0x10ade4490  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,777 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6f390  session: 0x10ade4490  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,777 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4490, at=19:04:30.777, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,778 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4490, at=19:04:30.778, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,778 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6f390  session: 0x10ade4490  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,778 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6f390  session: 0x10ade4490  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,778 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4270, at=19:04:30.781, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,781 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 39, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10ad5fe50  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,781 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 39, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10ad5fe50  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,781 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 39, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10ad5fe50  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,781 - logic_logger - INFO
....Order[39] {Update - Adjusting order: item_count, amount_total} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6fc50  session: 0x10ade4270  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,781 - logic_logger - INFO
......Customer[33] {Update - Adjusting customer: balance} id: 33, name: Test 1798340670773221000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10af61bd0  session: 0x10ade4270  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,782 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4270, at=19:04:30.782, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,782 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4270, at=19:04:30.783, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,783 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6fc50  session: 0x10ade4270  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,783 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6fc50  session: 0x10ade4270  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,783 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4f30, at=19:04:30.786, user=sam, request=POST /api/Order/39/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,786 - logic_logger - INFO
..Order[39] {Update - client} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10afb00f0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,786 - logic_logger - INFO
..Order[39] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10afb00f0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,787 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 39 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 39 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 39 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.788495, reason: Order 39 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.788495, reason: Order 39 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.788495, reason: Order 39 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.788677, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10ade4f30, at=19:04:30.788, user=sam, request=POST /api/Order/39/submit)   										 - 2026-12-26 19:04:30,788 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4f30, at=19:04:30.789, user=sam, request=POST /api/Order/39/submit)   										 - 2026-12-26 19:04:30,789 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10afb00f0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,789 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10afb00f0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,789 - logic_logger - INFO
....SysTaskOrderApproval[16] {AfterFlush Event} id: 16, order_id: 39, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:30.788495, reason: Order 39 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:30.788677, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36f350, at=19:04:30.794, user=joe, request=PATCH /api/Order/39/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,794 - logic_logger - INFO
..Order[39] {Update - client} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10adc3a70  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,794 - logic_logger - INFO
..Order[39] {State order_status: Awaiting Approval --approve--> Ready to Ship} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1  row: 0x10adc3a70  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,794 - logic_logger - INFO
..Order[39] {Constraint Failure (Order.decided_on_task): Order 39: Approve and Reject are done on its approval task, by a sales manager} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1  row: 0x10adc3a70  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,794 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: A new Order is Started (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36f460, at=19:04:30.805, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,805 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af2f930  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,805 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af2f930  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,805 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2f930  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,805 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f460, at=19:04:30.805, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,805 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f460, at=19:04:30.806, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,806 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2f930  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,806 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2f930  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,806 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fdf0, at=19:04:30.809, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,809 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 40, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10af632d0  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,809 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 40, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10af632d0  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,810 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 40, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10af632d0  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,810 - logic_logger - INFO
....Order[40] {Update - Adjusting order: item_count, amount_total} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6fbb0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,810 - logic_logger - INFO
......Customer[34] {Update - Adjusting customer: balance} id: 34, name: Test 1798340670800301000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ad5e7d0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,810 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fdf0, at=19:04:30.811, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,811 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fdf0, at=19:04:30.812, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,812 - logic_logger - INFO
....Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6fbb0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,812 - logic_logger - INFO
....Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6fbb0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,812 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. State Rule Order.order_status (action: order_action)  
    5. Constraint Order.submit_needs_items  
```
**Logic Log** in Scenario: Submit without an Item is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ade4270, at=19:04:30.826, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,826 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af6d090  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,826 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af6d090  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,826 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6d090  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,826 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4270, at=19:04:30.827, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,827 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4270, at=19:04:30.827, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,827 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6d090  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,827 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6d090  session: 0x10ade4270  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,827 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade45a0, at=19:04:30.831, user=sam, request=POST /api/Order/41/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,831 - logic_logger - INFO
..Order[41] {Update - client} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status: Started, item_count: 0  row: 0x10af6ee90  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,831 - logic_logger - INFO
..Order[41] {State order_status: Started --submit--> Ready to Ship} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status:  [Started-->] Ready to Ship, item_count: 0  row: 0x10af6ee90  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,832 - logic_logger - INFO
..Order[41] {Constraint Failure (Order.submit_needs_items): Order 41 has no Items: add one before Submit} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status:  [Started-->] Ready to Ship, item_count: 0  row: 0x10af6ee90  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,832 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. State Rule Order.order_status (action: order_action)  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    10. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    16. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: Submitting an Order of exactly 1,000 needs no approval (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:30.844, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,844 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af2cf50  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,844 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af2cf50  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,844 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2cf50  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,844 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:30.844, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,844 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:30.845, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,845 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2cf50  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,845 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2cf50  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,845 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f350, at=19:04:30.848, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,848 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 42, product_id: 6, quantity: 5, amount: None, unit_price: None  row: 0x10af0fbd0  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,848 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 42, product_id: 6, quantity: 5, amount: None, unit_price: 200.0000000000  row: 0x10af0fbd0  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,848 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 42, product_id: 6, quantity: 5, amount: 1000.0000000000, unit_price: 200.0000000000  row: 0x10af0fbd0  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,849 - logic_logger - INFO
....Order[42] {Update - Adjusting order: item_count, amount_total} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6e5d0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,849 - logic_logger - INFO
......Customer[36] {Update - Adjusting customer: balance} id: 36, name: Test 1798340670839582000, balance:  [0E-10-->] 1000.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ae032d0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,849 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f350, at=19:04:30.850, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,850 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f350, at=19:04:30.850, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,850 - logic_logger - INFO
....Order[42] {AfterFlush Event} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6e5d0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,850 - logic_logger - INFO
....Order[42] {AfterFlush Event} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6e5d0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,850 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ee00, at=19:04:30.854, user=sam, request=POST /api/Order/42/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,854 - logic_logger - INFO
..Order[42] {Update - client} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status: Started, item_count: 1  row: 0x10af6ead0  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,854 - logic_logger - INFO
..Order[42] {State order_status: Started --submit--> Ready to Ship} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6ead0  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,854 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10af94730  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,855 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10af94730  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,855 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10af94730  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,856 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10af94730  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,856 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.856302, decided_by: None, decided_on: None  row: 0x10af94730  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,856 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ee00, at=19:04:30.856, user=sam, request=POST /api/Order/42/submit)   										 - 2026-12-26 19:04:30,856 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ee00, at=19:04:30.856, user=sam, request=POST /api/Order/42/submit)   										 - 2026-12-26 19:04:30,856 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6ead0  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,856 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: behave test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6ead0  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,856 - logic_logger - INFO
....SysTaskOrderFulfillment[8] {AfterFlush Event} id: 8, order_id: 42, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 42 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.856302, decided_by: None, decided_on: None  row: 0x10af94730  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,857 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. State Rule Order.order_status (action: order_action)  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    10. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    16. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    17. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    18. RowEvent SysTaskOrderFulfillment._request_order_ship() name: ship_order  
```
**Logic Log** in Scenario: Warehouse ships an Order (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36f570, at=19:04:30.874, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,874 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10aef7430  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,874 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10aef7430  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,874 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef7430  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,874 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f570, at=19:04:30.875, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,875 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f570, at=19:04:30.875, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,875 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef7430  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,875 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10aef7430  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,875 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:30.878, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,878 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 43, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a365ad0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,878 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 43, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a365ad0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,878 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 43, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a365ad0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,878 - logic_logger - INFO
....Order[43] {Update - Adjusting order: item_count, amount_total} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2f570  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,878 - logic_logger - INFO
......Customer[37] {Update - Adjusting customer: balance} id: 37, name: Test 1798340670869953000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af0fad0  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,879 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:30.880, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,880 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:30.880, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,880 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2f570  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,880 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2f570  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,880 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f460, at=19:04:30.884, user=sam, request=POST /api/Order/43/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,884 - logic_logger - INFO
..Order[43] {Update - client} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10af6ca50  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,884 - logic_logger - INFO
..Order[43] {State order_status: Started --submit--> Ready to Ship} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6ca50  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,884 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ae13280  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,885 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ae13280  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,885 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ae13280  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,885 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10ae13280  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,885 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.885952, decided_by: None, decided_on: None  row: 0x10ae13280  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,885 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f460, at=19:04:30.886, user=sam, request=POST /api/Order/43/submit)   										 - 2026-12-26 19:04:30,886 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f460, at=19:04:30.886, user=sam, request=POST /api/Order/43/submit)   										 - 2026-12-26 19:04:30,886 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6ca50  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,886 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6ca50  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,886 - logic_logger - INFO
....SysTaskOrderFulfillment[9] {AfterFlush Event} id: 9, order_id: 43, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.885952, decided_by: None, decided_on: None  row: 0x10ae13280  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,886 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36e7a0, at=19:04:30.894, user=wes, request=POST /api/SysTaskOrderFulfillment/9/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,894 - logic_logger - INFO
..SysTaskOrderFulfillment[9] {Update - client} id: 9, order_id: 43, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.885952, decided_by: None, decided_on: None  row: 0x10ae13e30  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,894 - logic_logger - INFO
..SysTaskOrderFulfillment[9] {State task_status: Queued --claim--> Claimed} id: 9, order_id: 43, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.885952, decided_by: None, decided_on: None  row: 0x10ae13e30  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,894 - logic_logger - INFO
..SysTaskOrderFulfillment[9] {Formula claimed_by} id: 9, order_id: 43, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.885952, decided_by: None, decided_on: None  row: 0x10ae13e30  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,894 - logic_logger - INFO
..SysTaskOrderFulfillment[9] {Formula claimed_on} id: 9, order_id: 43, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:30.895006, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.885952, decided_by: None, decided_on: None  row: 0x10ae13e30  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,895 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36e7a0, at=19:04:30.895, user=wes, request=POST /api/SysTaskOrderFulfillment/9/claim)   										 - 2026-12-26 19:04:30,895 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e7a0, at=19:04:30.895, user=wes, request=POST /api/SysTaskOrderFulfillment/9/claim)   										 - 2026-12-26 19:04:30,895 - logic_logger - INFO
..SysTaskOrderFulfillment[9] {AfterFlush Event} id: 9, order_id: 43, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:30.895006, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.885952, decided_by: None, decided_on: None  row: 0x10ae13e30  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,895 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade45a0, at=19:04:30.903, user=wes, request=POST /api/SysTaskOrderFulfillment/9/ship) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,904 - logic_logger - INFO
..SysTaskOrderFulfillment[9] {Update - client} id: 9, order_id: 43, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:30.895006, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.885952, decided_by: None, decided_on: None  row: 0x10ae13e30  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,904 - logic_logger - INFO
..SysTaskOrderFulfillment[9] {State task_status: Claimed --ship--> Shipped} id: 9, order_id: 43, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:30.895006, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.885952, decided_by: None, decided_on: None  row: 0x10ae13e30  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,904 - logic_logger - INFO
..SysTaskOrderFulfillment[9] {Formula decided_by} id: 9, order_id: 43, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:30.895006, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.885952, decided_by:  [None-->] wes, decided_on: None  row: 0x10ae13e30  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,904 - logic_logger - INFO
..SysTaskOrderFulfillment[9] {Formula decided_on} id: 9, order_id: 43, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:30.895006, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.885952, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-26 19:04:30.904450  row: 0x10ae13e30  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,904 - logic_logger - INFO
....Order[43] {Update - shipped on fulfillment task 9} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10af2f750  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,904 - logic_logger - INFO
....Order[43] {State order_status: Ready to Ship --ship--> Shipped} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10af2f750  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,905 - logic_logger - INFO
....Order[43] {Formula date_shipped} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10af2f750  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,905 - logic_logger - INFO
......Customer[37] {Update - Adjusting customer: balance} id: 37, name: Test 1798340670869953000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af36250  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,905 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade45a0, at=19:04:30.906, user=wes, request=POST /api/SysTaskOrderFulfillment/9/ship)   										 - 2026-12-26 19:04:30,906 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade45a0, at=19:04:30.906, user=wes, request=POST /api/SysTaskOrderFulfillment/9/ship)   										 - 2026-12-26 19:04:30,906 - logic_logger - INFO
..SysTaskOrderFulfillment[9] {AfterFlush Event} id: 9, order_id: 43, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:30.895006, reason: Order 43 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.885952, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-26 19:04:30.904450  row: 0x10ae13e30  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,906 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10af2f750  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,906 - logic_logger - INFO
....Order[43] {publish_kafka_message: topic='order_shipped', key={'id': 43} [Note: **Kafka not enabled**]} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10af2f750  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,906 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10af2f750  session: 0x10ade45a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,906 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. State Rule Order.order_status (action: order_action)  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    10. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    16. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    17. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
```
**Logic Log** in Scenario: Warehouse releases a claimed task (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36fac0, at=19:04:30.926, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,926 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af2edf0  session: 0x10a36fac0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,926 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af2edf0  session: 0x10a36fac0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,926 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2edf0  session: 0x10a36fac0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,926 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fac0, at=19:04:30.926, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,926 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fac0, at=19:04:30.927, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,927 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2edf0  session: 0x10a36fac0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,927 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2edf0  session: 0x10a36fac0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,927 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f460, at=19:04:30.930, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,930 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 44, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a1e3ed0  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,930 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 44, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a1e3ed0  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,930 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 44, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a1e3ed0  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,930 - logic_logger - INFO
....Order[44] {Update - Adjusting order: item_count, amount_total} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6ef30  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,930 - logic_logger - INFO
......Customer[38] {Update - Adjusting customer: balance} id: 38, name: Test 1798340670921773000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ae008d0  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,931 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f460, at=19:04:30.932, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,932 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f460, at=19:04:30.932, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,932 - logic_logger - INFO
....Order[44] {AfterFlush Event} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6ef30  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,932 - logic_logger - INFO
....Order[44] {AfterFlush Event} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6ef30  session: 0x10a36f460  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,932 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f570, at=19:04:30.935, user=sam, request=POST /api/Order/44/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,935 - logic_logger - INFO
..Order[44] {Update - client} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10af6ce10  session: 0x10a36f570  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,935 - logic_logger - INFO
..Order[44] {State order_status: Started --submit--> Ready to Ship} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6ce10  session: 0x10a36f570  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,936 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109b16d00  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,937 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 44 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109b16d00  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,937 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 44 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109b16d00  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,937 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 44 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x109b16d00  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,937 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 44 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.937681, decided_by: None, decided_on: None  row: 0x109b16d00  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,937 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f570, at=19:04:30.937, user=sam, request=POST /api/Order/44/submit)   										 - 2026-12-26 19:04:30,937 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f570, at=19:04:30.938, user=sam, request=POST /api/Order/44/submit)   										 - 2026-12-26 19:04:30,938 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6ce10  session: 0x10a36f570  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,938 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: behave test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6ce10  session: 0x10a36f570  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,938 - logic_logger - INFO
....SysTaskOrderFulfillment[10] {AfterFlush Event} id: 10, order_id: 44, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 44 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.937681, decided_by: None, decided_on: None  row: 0x109b16d00  session: 0x10a36f570  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,938 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ee00, at=19:04:30.945, user=wes, request=POST /api/SysTaskOrderFulfillment/10/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,945 - logic_logger - INFO
..SysTaskOrderFulfillment[10] {Update - client} id: 10, order_id: 44, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 44 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.937681, decided_by: None, decided_on: None  row: 0x10ae12db0  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,945 - logic_logger - INFO
..SysTaskOrderFulfillment[10] {State task_status: Queued --claim--> Claimed} id: 10, order_id: 44, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 44 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.937681, decided_by: None, decided_on: None  row: 0x10ae12db0  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,946 - logic_logger - INFO
..SysTaskOrderFulfillment[10] {Formula claimed_by} id: 10, order_id: 44, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 44 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.937681, decided_by: None, decided_on: None  row: 0x10ae12db0  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,946 - logic_logger - INFO
..SysTaskOrderFulfillment[10] {Formula claimed_on} id: 10, order_id: 44, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:30.946157, reason: Order 44 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.937681, decided_by: None, decided_on: None  row: 0x10ae12db0  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,946 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ee00, at=19:04:30.946, user=wes, request=POST /api/SysTaskOrderFulfillment/10/claim)   										 - 2026-12-26 19:04:30,946 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ee00, at=19:04:30.946, user=wes, request=POST /api/SysTaskOrderFulfillment/10/claim)   										 - 2026-12-26 19:04:30,946 - logic_logger - INFO
..SysTaskOrderFulfillment[10] {AfterFlush Event} id: 10, order_id: 44, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:30.946157, reason: Order 44 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.937681, decided_by: None, decided_on: None  row: 0x10ae12db0  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,946 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:30.951, user=wes, request=POST /api/SysTaskOrderFulfillment/10/release) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,951 - logic_logger - INFO
..SysTaskOrderFulfillment[10] {Update - client} id: 10, order_id: 44, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:30.946157, reason: Order 44 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.937681, decided_by: None, decided_on: None  row: 0x10ae12ba0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,951 - logic_logger - INFO
..SysTaskOrderFulfillment[10] {State task_status: Claimed --release--> Queued} id: 10, order_id: 44, task_status:  [Claimed-->] Queued, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:30.946157, reason: Order 44 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.937681, decided_by: None, decided_on: None  row: 0x10ae12ba0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,951 - logic_logger - INFO
..SysTaskOrderFulfillment[10] {Formula claimed_by} id: 10, order_id: 44, task_status:  [Claimed-->] Queued, assigned_role: warehouse, claimed_by:  [wes-->] None, claimed_on: 2026-12-26 19:04:30.946157, reason: Order 44 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.937681, decided_by: None, decided_on: None  row: 0x10ae12ba0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,952 - logic_logger - INFO
..SysTaskOrderFulfillment[10] {Formula claimed_on} id: 10, order_id: 44, task_status:  [Claimed-->] Queued, assigned_role: warehouse, claimed_by:  [wes-->] None, claimed_on:  [2026-12-26 19:04:30.946157-->] None, reason: Order 44 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.937681, decided_by: None, decided_on: None  row: 0x10ae12ba0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,952 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:30.952, user=wes, request=POST /api/SysTaskOrderFulfillment/10/release)   										 - 2026-12-26 19:04:30,952 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:30.952, user=wes, request=POST /api/SysTaskOrderFulfillment/10/release)   										 - 2026-12-26 19:04:30,952 - logic_logger - INFO
..SysTaskOrderFulfillment[10] {AfterFlush Event} id: 10, order_id: 44, task_status:  [Claimed-->] Queued, assigned_role: warehouse, claimed_by:  [wes-->] None, claimed_on:  [2026-12-26 19:04:30.946157-->] None, reason: Order 44 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.937681, decided_by: None, decided_on: None  row: 0x10ae12ba0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,952 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. State Rule Order.order_status (action: order_action)  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    10. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    16. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    17. Constraint SysTaskOrderFulfillment.claim_by_team  
    18. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
```
**Logic Log** in Scenario: Sales cannot claim a warehouse task (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36e7a0, at=19:04:30.964, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,964 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af2d770  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,964 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af2d770  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,964 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2d770  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,964 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36e7a0, at=19:04:30.965, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,965 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e7a0, at=19:04:30.965, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,965 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2d770  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,965 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2d770  session: 0x10a36e7a0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,965 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fdf0, at=19:04:30.968, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,968 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 45, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10af0dcd0  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,968 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 45, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10af0dcd0  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,968 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 45, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10af0dcd0  session: 0x10a36fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,968 - logic_logger - INFO
....Order[45] {Update - Adjusting order: item_count, amount_total} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6e210  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,969 - logic_logger - INFO
......Customer[39] {Update - Adjusting customer: balance} id: 39, name: Test 1798340670960080000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af87250  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,969 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fdf0, at=19:04:30.970, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,970 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fdf0, at=19:04:30.970, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,970 - logic_logger - INFO
....Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6e210  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,970 - logic_logger - INFO
....Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6e210  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,970 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade5150, at=19:04:30.974, user=sam, request=POST /api/Order/45/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,974 - logic_logger - INFO
..Order[45] {Update - client} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10af2d770  session: 0x10ade5150  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,974 - logic_logger - INFO
..Order[45] {State order_status: Started --submit--> Ready to Ship} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af2d770  session: 0x10ade5150  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,975 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ae12db0  session: 0x10ade5150  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,975 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 45 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ae12db0  session: 0x10ade5150  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,975 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 45 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10ae12db0  session: 0x10ade5150  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,976 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 45 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10ae12db0  session: 0x10ade5150  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,976 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 45 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.976525, decided_by: None, decided_on: None  row: 0x10ae12db0  session: 0x10ade5150  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,976 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade5150, at=19:04:30.976, user=sam, request=POST /api/Order/45/submit)   										 - 2026-12-26 19:04:30,976 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade5150, at=19:04:30.977, user=sam, request=POST /api/Order/45/submit)   										 - 2026-12-26 19:04:30,977 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af2d770  session: 0x10ade5150  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,977 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af2d770  session: 0x10ade5150  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,977 - logic_logger - INFO
....SysTaskOrderFulfillment[11] {AfterFlush Event} id: 11, order_id: 45, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 45 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.976525, decided_by: None, decided_on: None  row: 0x10ae12db0  session: 0x10ade5150  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,977 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fdf0, at=19:04:30.984, user=sam, request=POST /api/SysTaskOrderFulfillment/11/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,984 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Update - client} id: 11, order_id: 45, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 45 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.976525, decided_by: None, decided_on: None  row: 0x10ae12ba0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,984 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {State task_status: Queued --claim--> Claimed} id: 11, order_id: 45, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 45 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.976525, decided_by: None, decided_on: None  row: 0x10ae12ba0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,984 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Formula claimed_by} id: 11, order_id: 45, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] sam, claimed_on: None, reason: Order 45 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.976525, decided_by: None, decided_on: None  row: 0x10ae12ba0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,984 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Formula claimed_on} id: 11, order_id: 45, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] sam, claimed_on:  [None-->] 2026-12-26 19:04:30.984701, reason: Order 45 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.976525, decided_by: None, decided_on: None  row: 0x10ae12ba0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,984 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Constraint Failure (SysTaskOrderFulfillment.claim_by_team): Task 11 is for the warehouse team} id: 11, order_id: 45, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] sam, claimed_on:  [None-->] 2026-12-26 19:04:30.984701, reason: Order 45 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:30.976525, decided_by: None, decided_on: None  row: 0x10ae12ba0  session: 0x10a36fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,984 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. State Rule Order.order_status (action: order_action)  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    10. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    12. Constraint SysTaskOrderFulfillment.act_by_holder  
  [...]  
    13. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    17. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    18. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
```
**Logic Log** in Scenario: Only the holder can ship (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:30.992, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,992 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af2ce10  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,992 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af2ce10  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,992 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2ce10  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,992 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:30.992, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,992 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:30.993, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:30,993 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2ce10  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,993 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2ce10  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,993 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f350, at=19:04:30.996, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:30,996 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 46, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a365850  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,996 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 46, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a365850  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,996 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 46, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a365850  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:30,996 - logic_logger - INFO
....Order[46] {Update - Adjusting order: item_count, amount_total} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6f250  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,996 - logic_logger - INFO
......Customer[40] {Update - Adjusting customer: balance} id: 40, name: Test 1798340670987874000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af0c2d0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,997 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f350, at=19:04:30.997, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,997 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f350, at=19:04:30.998, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:30,998 - logic_logger - INFO
....Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6f250  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,998 - logic_logger - INFO
....Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6f250  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:30,998 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4f30, at=19:04:31.001, user=sam, request=POST /api/Order/46/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,001 - logic_logger - INFO
..Order[46] {Update - client} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10af6f4d0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,001 - logic_logger - INFO
..Order[46] {State order_status: Started --submit--> Ready to Ship} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6f4d0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,001 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10af949f0  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,002 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 46 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10af949f0  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,002 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 46 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10af949f0  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,003 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 46 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10af949f0  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,003 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 46 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.003274, decided_by: None, decided_on: None  row: 0x10af949f0  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,003 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4f30, at=19:04:31.003, user=sam, request=POST /api/Order/46/submit)   										 - 2026-12-26 19:04:31,003 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4f30, at=19:04:31.003, user=sam, request=POST /api/Order/46/submit)   										 - 2026-12-26 19:04:31,003 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6f4d0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,003 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6f4d0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,003 - logic_logger - INFO
....SysTaskOrderFulfillment[12] {AfterFlush Event} id: 12, order_id: 46, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 46 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.003274, decided_by: None, decided_on: None  row: 0x10af949f0  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,003 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ee00, at=19:04:31.011, user=wes, request=POST /api/SysTaskOrderFulfillment/12/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,011 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {Update - client} id: 12, order_id: 46, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 46 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.003274, decided_by: None, decided_on: None  row: 0x109b16d00  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,011 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {State task_status: Queued --claim--> Claimed} id: 12, order_id: 46, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 46 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.003274, decided_by: None, decided_on: None  row: 0x109b16d00  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,011 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {Formula claimed_by} id: 12, order_id: 46, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 46 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.003274, decided_by: None, decided_on: None  row: 0x109b16d00  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,011 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {Formula claimed_on} id: 12, order_id: 46, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:31.011478, reason: Order 46 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.003274, decided_by: None, decided_on: None  row: 0x109b16d00  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,011 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ee00, at=19:04:31.011, user=wes, request=POST /api/SysTaskOrderFulfillment/12/claim)   										 - 2026-12-26 19:04:31,011 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ee00, at=19:04:31.011, user=wes, request=POST /api/SysTaskOrderFulfillment/12/claim)   										 - 2026-12-26 19:04:31,011 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {AfterFlush Event} id: 12, order_id: 46, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:31.011478, reason: Order 46 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.003274, decided_by: None, decided_on: None  row: 0x109b16d00  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,011 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36e7a0, at=19:04:31.018, user=kim, request=POST /api/SysTaskOrderFulfillment/12/ship) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,018 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {Update - client} id: 12, order_id: 46, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:31.011478, reason: Order 46 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.003274, decided_by: None, decided_on: None  row: 0x10af94680  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,018 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {State task_status: Claimed --ship--> Shipped} id: 12, order_id: 46, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:31.011478, reason: Order 46 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.003274, decided_by: None, decided_on: None  row: 0x10af94680  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,018 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {Formula decided_by} id: 12, order_id: 46, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:31.011478, reason: Order 46 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.003274, decided_by:  [None-->] kim, decided_on: None  row: 0x10af94680  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,018 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {Formula decided_on} id: 12, order_id: 46, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:31.011478, reason: Order 46 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.003274, decided_by:  [None-->] kim, decided_on:  [None-->] 2026-12-26 19:04:31.018522  row: 0x10af94680  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,018 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {Constraint Failure (SysTaskOrderFulfillment.act_by_holder): Task 12: only the person who claimed it can act on it} id: 12, order_id: 46, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:31.011478, reason: Order 46 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.003274, decided_by:  [None-->] kim, decided_on:  [None-->] 2026-12-26 19:04:31.018522  row: 0x10af94680  session: 0x10a36e7a0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,018 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. State Rule Order.order_status (action: order_action)  
    8. Constraint Order.ship_on_task  
  Item  
    9. Derive Item.unit_price as Copy(product.unit_price)  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    12. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    13. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    17. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: An Order cannot be shipped directly (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:31.027, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,027 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af6fb10  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,027 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af6fb10  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,027 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6fb10  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,027 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:31.028, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,028 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:31.028, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,028 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6fb10  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,028 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6fb10  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,028 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4c00, at=19:04:31.031, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,031 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 47, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10af0ec50  session: 0x10ade4c00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,031 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 47, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10af0ec50  session: 0x10ade4c00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,031 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 47, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10af0ec50  session: 0x10ade4c00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,031 - logic_logger - INFO
....Order[47] {Update - Adjusting order: item_count, amount_total} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6e710  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,032 - logic_logger - INFO
......Customer[41] {Update - Adjusting customer: balance} id: 41, name: Test 1798340671023569000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af36bd0  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,032 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4c00, at=19:04:31.033, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,033 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4c00, at=19:04:31.033, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,033 - logic_logger - INFO
....Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6e710  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,033 - logic_logger - INFO
....Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6e710  session: 0x10ade4c00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,033 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4f30, at=19:04:31.036, user=sam, request=POST /api/Order/47/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,036 - logic_logger - INFO
..Order[47] {Update - client} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10af6e7b0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,036 - logic_logger - INFO
..Order[47] {State order_status: Started --submit--> Ready to Ship} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6e7b0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,037 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edfe30  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,038 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 47 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edfe30  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,038 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 47 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x109edfe30  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,038 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 47 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x109edfe30  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,038 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 47 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.038989, decided_by: None, decided_on: None  row: 0x109edfe30  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,039 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4f30, at=19:04:31.039, user=sam, request=POST /api/Order/47/submit)   										 - 2026-12-26 19:04:31,039 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4f30, at=19:04:31.039, user=sam, request=POST /api/Order/47/submit)   										 - 2026-12-26 19:04:31,039 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6e7b0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,039 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6e7b0  session: 0x10ade4f30  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,039 - logic_logger - INFO
....SysTaskOrderFulfillment[13] {AfterFlush Event} id: 13, order_id: 47, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 47 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.038989, decided_by: None, decided_on: None  row: 0x109edfe30  session: 0x10ade4f30  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,039 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:31.044, user=sam, request=PATCH /api/Order/47/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,044 - logic_logger - INFO
..Order[47] {Update - client} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10af2ddb0  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,044 - logic_logger - INFO
..Order[47] {State order_status: Ready to Ship --ship--> Shipped} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10af2ddb0  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,044 - logic_logger - INFO
..Order[47] {Formula date_shipped} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10af2ddb0  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,044 - logic_logger - INFO
....Customer[41] {Update - Adjusting customer: balance} id: 41, name: Test 1798340671023569000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a365650  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,044 - logic_logger - INFO
..Order[47] {Constraint Failure (Order.ship_on_task): Order 47: Ship is done on its fulfillment task, by the warehouse} id: 47, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10af2ddb0  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,045 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Constraint Order.date_shipped_by_ship  
  Item  
    7. Derive Item.unit_price as Copy(product.unit_price)  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: date_shipped cannot be set by hand (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36ee00, at=19:04:31.053, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,053 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af2f070  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,053 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af2f070  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,053 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2f070  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,054 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ee00, at=19:04:31.054, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,054 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ee00, at=19:04:31.054, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,054 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2f070  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,054 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af2f070  session: 0x10a36ee00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,054 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:31.057, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,057 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 48, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a3646d0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,057 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 48, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a3646d0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,058 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 48, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a3646d0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,058 - logic_logger - INFO
....Order[48] {Update - Adjusting order: item_count, amount_total} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6ed50  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,058 - logic_logger - INFO
......Customer[42] {Update - Adjusting customer: balance} id: 42, name: Test 1798340671049697000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ae02bd0  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,058 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:31.059, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,059 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:31.059, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,059 - logic_logger - INFO
....Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6ed50  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,060 - logic_logger - INFO
....Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6ed50  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,060 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade49e0, at=19:04:31.064, user=sam, request=PATCH /api/Order/48/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,064 - logic_logger - INFO
..Order[48] {Update - client} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10af6e8f0  session: 0x10ade49e0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,064 - logic_logger - INFO
....Customer[42] {Update - Adjusting customer: balance} id: 42, name: Test 1798340671049697000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af607d0  session: 0x10ade49e0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,064 - logic_logger - INFO
..Order[48] {Constraint Failure (Order.date_shipped_by_ship): Order 48: date_shipped is set only by Ship} id: 48, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10af6e8f0  session: 0x10ade49e0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,064 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: The status cannot be set directly (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:31.074, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,074 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10adc2fd0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,074 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10adc2fd0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,074 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2fd0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,074 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:31.075, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,075 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:31.075, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,075 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2fd0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,075 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10adc2fd0  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,075 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f350, at=19:04:31.078, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,078 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 49, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ae0d050  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,078 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 49, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ae0d050  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,078 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 49, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ae0d050  session: 0x10a36f350  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,078 - logic_logger - INFO
....Order[49] {Update - Adjusting order: item_count, amount_total} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2f930  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,078 - logic_logger - INFO
......Customer[43] {Update - Adjusting customer: balance} id: 43, name: Test 1798340671069634000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ae013d0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,079 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f350, at=19:04:31.079, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,080 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f350, at=19:04:31.080, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,080 - logic_logger - INFO
....Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2f930  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,080 - logic_logger - INFO
....Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af2f930  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,080 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
    7. State Rule Order.order_status (action: order_action)  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Cancelling a Started Order (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36ef10, at=19:04:31.090, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,090 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af6e850  session: 0x10a36ef10  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,091 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af6e850  session: 0x10a36ef10  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,091 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6e850  session: 0x10a36ef10  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,091 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ef10, at=19:04:31.091, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,091 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ef10, at=19:04:31.092, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,092 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6e850  session: 0x10a36ef10  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,092 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6e850  session: 0x10a36ef10  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,092 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade4380, at=19:04:31.094, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,094 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 50, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10af0f050  session: 0x10ade4380  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,094 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 50, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10af0f050  session: 0x10ade4380  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,095 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 50, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10af0f050  session: 0x10ade4380  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,095 - logic_logger - INFO
....Order[50] {Update - Adjusting order: item_count, amount_total} id: 50, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6ce10  session: 0x10ade4380  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,095 - logic_logger - INFO
......Customer[44] {Update - Adjusting customer: balance} id: 44, name: Test 1798340671086842000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a2935d0  session: 0x10ade4380  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,095 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade4380, at=19:04:31.096, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,096 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade4380, at=19:04:31.097, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,097 - logic_logger - INFO
....Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6ce10  session: 0x10ade4380  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,097 - logic_logger - INFO
....Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6ce10  session: 0x10ade4380  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,097 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ade49e0, at=19:04:31.100, user=sam, request=POST /api/Order/50/cancel) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,100 - logic_logger - INFO
..Order[50] {Update - client} id: 50, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10af6d770  session: 0x10ade49e0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,100 - logic_logger - INFO
..Order[50] {State order_status: Started --cancel--> Cancelled} id: 50, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Cancelled, item_count: 1  row: 0x10af6d770  session: 0x10ade49e0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,101 - logic_logger - INFO
....Customer[44] {Update - Adjusting customer: balance} id: 44, name: Test 1798340671086842000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ad5dad0  session: 0x10ade49e0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,101 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ade49e0, at=19:04:31.102, user=sam, request=POST /api/Order/50/cancel)   										 - 2026-12-26 19:04:31,102 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ade49e0, at=19:04:31.102, user=sam, request=POST /api/Order/50/cancel)   										 - 2026-12-26 19:04:31,102 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Cancelled, item_count: 1  row: 0x10af6d770  session: 0x10ade49e0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,102 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Cancelled, item_count: 1  row: 0x10af6d770  session: 0x10ade49e0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,102 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._create_approval_task() name: to_approval_queue  
    8. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    9. Derive Item.unit_price as Copy(product.unit_price)  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): queued_or_escalated = lambda row, logic_row: logi [...]  
    12. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): queued_or_escalated = lambda row, logic_row: logi [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    17. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in DECISIO [...]  
    19. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in DECISIO [...]  
    20. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in DECISIO [...]  
    21. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
```
**Logic Log** in Scenario: Cancelling an Order awaiting approval (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36f020, at=19:04:31.113, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,113 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af6e170  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,113 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af6e170  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,113 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6e170  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,113 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f020, at=19:04:31.114, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,114 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f020, at=19:04:31.114, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,114 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6e170  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,114 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6e170  session: 0x10a36f020  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,114 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:31.117, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,117 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 51, product_id: 1, quantity: 10, amount: None, unit_price: None  row: 0x10a32f7d0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,117 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 51, product_id: 1, quantity: 10, amount: None, unit_price: 150.0000000000  row: 0x10a32f7d0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,118 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 51, product_id: 1, quantity: 10, amount: 1500.0000000000, unit_price: 150.0000000000  row: 0x10a32f7d0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,118 - logic_logger - INFO
....Order[51] {Update - Adjusting order: item_count, amount_total} id: 51, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10a387430  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,118 - logic_logger - INFO
......Customer[45] {Update - Adjusting customer: balance} id: 45, name: Test 1798340671109440000, balance:  [0E-10-->] 1500.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10af0c0d0  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,118 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:31.119, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,119 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:31.119, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,119 - logic_logger - INFO
....Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10a387430  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,119 - logic_logger - INFO
....Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1500.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10a387430  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,119 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36e8b0, at=19:04:31.123, user=sam, request=POST /api/Order/51/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,123 - logic_logger - INFO
..Order[51] {Update - client} id: 51, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Started, item_count: 1  row: 0x10af2fa70  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,123 - logic_logger - INFO
..Order[51] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 51, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2fa70  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,123 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - needs approval} task_status: Queued, reason: Order 51 for 1,500.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 51 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 51 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:31.125126, reason: Order 51 for 1,500.00 is over the approval threshold, created_amount_total: 1500.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:31.125126, reason: Order 51 for 1,500.00 is over the approval threshold, created_by: sam, created_amount_total: 1500.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:31.125126, reason: Order 51 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:31.125339, created_amount_total: 1500.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10a36e8b0, at=19:04:31.125, user=sam, request=POST /api/Order/51/submit)   										 - 2026-12-26 19:04:31,125 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e8b0, at=19:04:31.125, user=sam, request=POST /api/Order/51/submit)   										 - 2026-12-26 19:04:31,125 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2fa70  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,125 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1  row: 0x10af2fa70  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,125 - logic_logger - INFO
....SysTaskOrderApproval[17] {AfterFlush Event} id: 17, order_id: 51, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-28 19:04:31.125126, reason: Order 51 for 1,500.00 is over the approval threshold, created_by: sam, created_on: 2026-12-26 19:04:31.125339, created_amount_total: 1500.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36f350, at=19:04:31.133, user=joe, request=POST /api/SysTaskOrderApproval/17/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,133 - logic_logger - INFO
..SysTaskOrderApproval[17] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[17] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[17] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[17] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:31.133767  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10a36f350, at=19:04:31.133, user=joe, request=POST /api/SysTaskOrderApproval/17/claim)   										 - 2026-12-26 19:04:31,133 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f350, at=19:04:31.134, user=joe, request=POST /api/SysTaskOrderApproval/17/claim)   										 - 2026-12-26 19:04:31,134 - logic_logger - INFO
..SysTaskOrderApproval[17] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-26 19:04:31.133767  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10a36ee00, at=19:04:31.136, user=sam, request=POST /api/Order/51/cancel) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,136 - logic_logger - INFO
..Order[51] {Update - client} id: 51, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status: Awaiting Approval, item_count: 1  row: 0x10aef7b10  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,136 - logic_logger - INFO
..Order[51] {State order_status: Awaiting Approval --cancel--> Cancelled} id: 51, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10aef7b10  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,137 - logic_logger - INFO
....Customer[45] {Update - Adjusting customer: balance} id: 45, name: Test 1798340671109440000, balance:  [1500.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10af37050  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,137 - logic_logger - INFO
....SysTaskOrderApproval[17] {Update - Order 51 cancelled}   (+16 not shown)
....SysTaskOrderApproval[17] {State task_status: Claimed --withdraw--> Withdrawn} task_status:  [Claimed-->] Withdrawn  (+15 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10a36ee00, at=19:04:31.138, user=sam, request=POST /api/Order/51/cancel)   										 - 2026-12-26 19:04:31,138 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ee00, at=19:04:31.139, user=sam, request=POST /api/Order/51/cancel)   										 - 2026-12-26 19:04:31,139 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10aef7b10  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,139 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 1500.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1  row: 0x10aef7b10  session: 0x10a36ee00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,139 - logic_logger - INFO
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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    9. Derive Item.unit_price as Copy(product.unit_price)  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    12. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    13. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    17. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    18. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
```
**Logic Log** in Scenario: Cancelling an Order ready to ship (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:31.152, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,152 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10af6e170  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,152 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10af6e170  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,152 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6e170  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,152 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:31.153, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,153 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:31.153, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,153 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6e170  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,153 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10af6e170  session: 0x10a36ff00  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,153 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36e8b0, at=19:04:31.156, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,156 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 52, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ae01cd0  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,156 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 52, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ae01cd0  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,156 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 52, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ae01cd0  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,156 - logic_logger - INFO
....Order[52] {Update - Adjusting order: item_count, amount_total} id: 52, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6d9f0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,157 - logic_logger - INFO
......Customer[46] {Update - Adjusting customer: balance} id: 46, name: Test 1798340671148544000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af0fa50  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,157 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36e8b0, at=19:04:31.158, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,158 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e8b0, at=19:04:31.158, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,158 - logic_logger - INFO
....Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6d9f0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,158 - logic_logger - INFO
....Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6d9f0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,158 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:31.161, user=sam, request=POST /api/Order/52/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,161 - logic_logger - INFO
..Order[52] {Update - client} id: 52, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10af2f750  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,162 - logic_logger - INFO
..Order[52] {State order_status: Started --submit--> Ready to Ship} id: 52, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af2f750  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,162 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10af95230  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,163 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 52 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10af95230  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,163 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 52 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10af95230  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,163 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 52 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10af95230  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,163 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 52 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.163795, decided_by: None, decided_on: None  row: 0x10af95230  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,163 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:31.163, user=sam, request=POST /api/Order/52/submit)   										 - 2026-12-26 19:04:31,163 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:31.164, user=sam, request=POST /api/Order/52/submit)   										 - 2026-12-26 19:04:31,164 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af2f750  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,164 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af2f750  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,164 - logic_logger - INFO
....SysTaskOrderFulfillment[14] {AfterFlush Event} id: 14, order_id: 52, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 52 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.163795, decided_by: None, decided_on: None  row: 0x10af95230  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,164 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f020, at=19:04:31.168, user=sam, request=POST /api/Order/52/cancel) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,168 - logic_logger - INFO
..Order[52] {Update - client} id: 52, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10af2e210  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,169 - logic_logger - INFO
..Order[52] {State order_status: Ready to Ship --cancel--> Cancelled} id: 52, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Cancelled, item_count: 1  row: 0x10af2e210  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,169 - logic_logger - INFO
....Customer[46] {Update - Adjusting customer: balance} id: 46, name: Test 1798340671148544000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af35ed0  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,169 - logic_logger - INFO
....SysTaskOrderFulfillment[14] {Update - Order 52 cancelled} id: 14, order_id: 52, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 52 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.163795, decided_by: None, decided_on: None  row: 0x10af950d0  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,170 - logic_logger - INFO
....SysTaskOrderFulfillment[14] {State task_status: Queued --withdraw--> Withdrawn} id: 14, order_id: 52, task_status:  [Queued-->] Withdrawn, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 52 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.163795, decided_by: None, decided_on: None  row: 0x10af950d0  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,170 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f020, at=19:04:31.170, user=sam, request=POST /api/Order/52/cancel)   										 - 2026-12-26 19:04:31,170 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f020, at=19:04:31.171, user=sam, request=POST /api/Order/52/cancel)   										 - 2026-12-26 19:04:31,171 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Cancelled, item_count: 1  row: 0x10af2e210  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,171 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Cancelled, item_count: 1  row: 0x10af2e210  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,171 - logic_logger - INFO
....SysTaskOrderFulfillment[14] {AfterFlush Event} id: 14, order_id: 52, task_status:  [Queued-->] Withdrawn, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 52 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.163795, decided_by: None, decided_on: None  row: 0x10af950d0  session: 0x10a36f020  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,171 - logic_logger - INFO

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
    2. RowEvent Order._send_order_shipped() name: send_order_shipped  
    3. Derive Order.date_shipped as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. RowEvent Order._create_fulfillment_task() name: to_warehouse_queue  
    7. State Rule Order.order_status (action: order_action)  
  Item  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
  SysTaskOrderFulfillment  
    10. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    11. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    12. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    15. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
    16. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    17. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    18. RowEvent SysTaskOrderFulfillment._request_order_ship() name: ship_order  
```
**Logic Log** in Scenario: A Shipped Order cannot be cancelled (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a36f460, at=19:04:31.184, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,184 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None  row: 0x10a387430  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,184 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0  row: 0x10a387430  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,184 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10a387430  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,184 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f460, at=19:04:31.185, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,185 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f460, at=19:04:31.185, user=sam, request=POST /api/Order/)   										 - 2026-12-26 19:04:31,185 - logic_logger - INFO
..Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10a387430  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,185 - logic_logger - INFO
..Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0  row: 0x10a387430  session: 0x10a36f460  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,185 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36fce0, at=19:04:31.188, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,188 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 53, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10add9ad0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,188 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 53, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10add9ad0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,188 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 53, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10add9ad0  session: 0x10a36fce0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,188 - logic_logger - INFO
....Order[53] {Update - Adjusting order: item_count, amount_total} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6fc50  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,189 - logic_logger - INFO
......Customer[47] {Update - Adjusting customer: balance} id: 47, name: Test 1798340671180425000, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10af34ad0  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,189 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36fce0, at=19:04:31.190, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,190 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36fce0, at=19:04:31.190, user=sam, request=POST /api/Item/)   										 - 2026-12-26 19:04:31,190 - logic_logger - INFO
....Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6fc50  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,190 - logic_logger - INFO
....Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1  row: 0x10af6fc50  session: 0x10a36fce0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,190 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36e8b0, at=19:04:31.193, user=sam, request=POST /api/Order/53/submit) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,193 - logic_logger - INFO
..Order[53] {Update - client} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1  row: 0x10af6e7b0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,193 - logic_logger - INFO
..Order[53] {State order_status: Started --submit--> Ready to Ship} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6e7b0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,194 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: None, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10af95230  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,195 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Insert - ready to ship} id: None, order_id: None, task_status: Queued, assigned_role: None, claimed_by: None, claimed_on: None, reason: Order 53 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10af95230  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,195 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula assigned_role} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 53 is ready to ship, created_by: None, created_on: None, decided_by: None, decided_on: None  row: 0x10af95230  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,195 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_by} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 53 is ready to ship, created_by: sam, created_on: None, decided_by: None, decided_on: None  row: 0x10af95230  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,195 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {Formula created_on} id: None, order_id: None, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 53 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.195757, decided_by: None, decided_on: None  row: 0x10af95230  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,195 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36e8b0, at=19:04:31.195, user=sam, request=POST /api/Order/53/submit)   										 - 2026-12-26 19:04:31,195 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36e8b0, at=19:04:31.196, user=sam, request=POST /api/Order/53/submit)   										 - 2026-12-26 19:04:31,196 - logic_logger - INFO
..Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6e7b0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,196 - logic_logger - INFO
..Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1  row: 0x10af6e7b0  session: 0x10a36e8b0  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,196 - logic_logger - INFO
....SysTaskOrderFulfillment[15] {AfterFlush Event} id: 15, order_id: 53, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 53 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.195757, decided_by: None, decided_on: None  row: 0x10af95230  session: 0x10a36e8b0  ins_upd_dlt: ins, initial: ins - 2026-12-26 19:04:31,196 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36f350, at=19:04:31.203, user=wes, request=POST /api/SysTaskOrderFulfillment/15/claim) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,203 - logic_logger - INFO
..SysTaskOrderFulfillment[15] {Update - client} id: 15, order_id: 53, task_status: Queued, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 53 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.195757, decided_by: None, decided_on: None  row: 0x10af950d0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,203 - logic_logger - INFO
..SysTaskOrderFulfillment[15] {State task_status: Queued --claim--> Claimed} id: 15, order_id: 53, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by: None, claimed_on: None, reason: Order 53 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.195757, decided_by: None, decided_on: None  row: 0x10af950d0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,203 - logic_logger - INFO
..SysTaskOrderFulfillment[15] {Formula claimed_by} id: 15, order_id: 53, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on: None, reason: Order 53 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.195757, decided_by: None, decided_on: None  row: 0x10af950d0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,203 - logic_logger - INFO
..SysTaskOrderFulfillment[15] {Formula claimed_on} id: 15, order_id: 53, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:31.203849, reason: Order 53 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.195757, decided_by: None, decided_on: None  row: 0x10af950d0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,203 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36f350, at=19:04:31.204, user=wes, request=POST /api/SysTaskOrderFulfillment/15/claim)   										 - 2026-12-26 19:04:31,204 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36f350, at=19:04:31.204, user=wes, request=POST /api/SysTaskOrderFulfillment/15/claim)   										 - 2026-12-26 19:04:31,204 - logic_logger - INFO
..SysTaskOrderFulfillment[15] {AfterFlush Event} id: 15, order_id: 53, task_status:  [Queued-->] Claimed, assigned_role: warehouse, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-26 19:04:31.203849, reason: Order 53 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.195757, decided_by: None, decided_on: None  row: 0x10af950d0  session: 0x10a36f350  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,204 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a36ff00, at=19:04:31.209, user=wes, request=POST /api/SysTaskOrderFulfillment/15/ship) (sqlalchemy before_flush)			 - 2026-12-26 19:04:31,209 - logic_logger - INFO
..SysTaskOrderFulfillment[15] {Update - client} id: 15, order_id: 53, task_status: Claimed, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:31.203849, reason: Order 53 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.195757, decided_by: None, decided_on: None  row: 0x10af95020  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,209 - logic_logger - INFO
..SysTaskOrderFulfillment[15] {State task_status: Claimed --ship--> Shipped} id: 15, order_id: 53, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:31.203849, reason: Order 53 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.195757, decided_by: None, decided_on: None  row: 0x10af95020  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,209 - logic_logger - INFO
..SysTaskOrderFulfillment[15] {Formula decided_by} id: 15, order_id: 53, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:31.203849, reason: Order 53 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.195757, decided_by:  [None-->] wes, decided_on: None  row: 0x10af95020  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,209 - logic_logger - INFO
..SysTaskOrderFulfillment[15] {Formula decided_on} id: 15, order_id: 53, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:31.203849, reason: Order 53 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.195757, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-26 19:04:31.209489  row: 0x10af95020  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,209 - logic_logger - INFO
....Order[53] {Update - shipped on fulfillment task 15} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1  row: 0x10af6dc70  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,209 - logic_logger - INFO
....Order[53] {State order_status: Ready to Ship --ship--> Shipped} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10af6dc70  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,210 - logic_logger - INFO
....Order[53] {Formula date_shipped} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10af6dc70  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,210 - logic_logger - INFO
......Customer[47] {Update - Adjusting customer: balance} id: 47, name: Test 1798340671180425000, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ae00b50  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,210 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a36ff00, at=19:04:31.211, user=wes, request=POST /api/SysTaskOrderFulfillment/15/ship)   										 - 2026-12-26 19:04:31,211 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a36ff00, at=19:04:31.211, user=wes, request=POST /api/SysTaskOrderFulfillment/15/ship)   										 - 2026-12-26 19:04:31,211 - logic_logger - INFO
..SysTaskOrderFulfillment[15] {AfterFlush Event} id: 15, order_id: 53, task_status:  [Claimed-->] Shipped, assigned_role: warehouse, claimed_by: wes, claimed_on: 2026-12-26 19:04:31.203849, reason: Order 53 is ready to ship, created_by: sam, created_on: 2026-12-26 19:04:31.195757, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-26 19:04:31.209489  row: 0x10af95020  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,211 - logic_logger - INFO
....Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10af6dc70  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,211 - logic_logger - INFO
....Order[53] {publish_kafka_message: topic='order_shipped', key={'id': 53} [Note: **Kafka not enabled**]} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10af6dc70  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,211 - logic_logger - INFO
....Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped:  [None-->] 2026-12-26, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1  row: 0x10af6dc70  session: 0x10a36ff00  ins_upd_dlt: upd, initial: upd - 2026-12-26 19:04:31,211 - logic_logger - INFO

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
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/samples/basic_demo_process/test/api_logic_server_behave/behave_run.py completed at December 26, 2026 19:04:31  
Behave run time: 3.718 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | December 26, 2026 19:04 |
| Generator | `requirements_traceability_report.py` 2.45 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 9cb7ea3d8f0e) |
| Tests last ran | December 26, 2026 19:04 |
| Project | basic_demo_process |
| Project created | December 23, 2026 14:54:04 |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

