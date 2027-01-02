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


**Project:** basic_demo_process &nbsp;|&nbsp; **Generated:** January 01, 2027 17:02 &nbsp;|&nbsp; **Rules:** 72 &nbsp;|&nbsp; **Test scenarios:** 61 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.46

**Last test run:** December 27, 2026 22:56, took 2.1 s (114h 5m before this report; test results and logic logs below are from that run)  
⚠ **7 files changed after that run** (e.g. `api/api_discovery/authentication_expose_api_models.py`): re-run the tests before relying on the results.


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**⚠ all 4 requirements implemented; all tested; all 61 scenarios pass; files changed since the last run.**

| Item | Status |
|---|---|
| Last test run | ✅ 61 passed, 0 failed (December 27, 2026 22:56, 114h 5m ago); took 2.1 s |
| Rules | 72 (65 declarative, 7 Python events) |
| Rule coverage | 64 of 72 rules ran in tests - not run: `SysConfig: by_admin()`, `SysOrderState: by_admin()`, `SysApprovalTaskState: by_admin()`, `SysApprovalTaskTransition: by_admin()`, `SysFulfillmentTaskState: by_admin()`, `SysFulfillmentTaskTransition: by_admin()`, `each_class: False`; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **10 to review** 🔴, 18 FYI 🟡: the assumptions the AI made beyond the requirements ([ad-libs.md](ad-libs.md)) |
| Security | enabled (SQL provider); 14 roles, 0 row-level grants |
| Messages and APIs | 0 Kafka topics in, 1 out; 11 HTTP endpoints |
| Kafka | simulated, no broker: messages are tested through /consume_debug; live delivery not verified |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._



&nbsp;

### What flows in and out

```mermaid
flowchart LR
    sys[["basic_demo_process<br/>72 rules, enforced at every commit"]]
    app("Admin App, JSON:API, agents") --> sys
    hin0("PUT /page_help/#lt;table#gt;") --> sys
    hin1("POST /page_suggestions/#lt;table#gt;") --> sys
    hin2("PATCH /page_suggestions/#lt;table#gt;/#lt;int:suggestion_id#gt;") --> sys
    hin3("POST /tour/now") --> sys
    sys -.-> hget0("Page help: /page_help, /page_help/…, /page_suggestions/…")
    sys -.-> hget1("Tour: /tour, /tour/agent-change.jpg, /tour/source")
    sys -.-> hget2("Work queues: /work_queues")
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
| Requirements | 4 |
| Implemented (at least one file) | 4 of 4 |
| Tested (at least one scenario) | 4 of 4 |
| Processes | 1: Order To Cash |
| Use cases | 1: Place Order |
| Implementation not traced to a requirement | `integration/kafka/kafka_publish_discovery/order_shipped.py`, `api/api_discovery/page_help.py`, `api/api_discovery/tour.py`, `api/api_discovery/work_queues.py`, `security/declare_security.py` |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 61 passed, 0 failed; took 2.1 s |
| Scenarios with a logic log | 56 of 61 |
| Rules seen in at least one scenario's log | 64 of 72 - not seen: `SysConfig: by_admin()`, `SysOrderState: by_admin()`, `SysApprovalTaskState: by_admin()`, `SysApprovalTaskTransition: by_admin()`, `SysFulfillmentTaskState: by_admin()`, `SysFulfillmentTaskTransition: by_admin()`, `each_class: False` (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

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
| Order To Cash | Place Order | Check Credit | [logic/logic_discovery/order_to_cash/place_order/check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) | 6 | ✅ 12 scenarios: 12 passed |
| Order To Cash | - | App Integration | [logic/logic_discovery/order_to_cash/app_integration.py](../../logic/logic_discovery/order_to_cash/app_integration.py) | 1 | ✅ 3 scenarios: 3 passed |
| Order To Cash | - | Order Approval | [logic/logic_discovery/order_to_cash/order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) | 25 | ✅ 21 scenarios: 21 passed |
| Order To Cash | - | Order Fulfillment | [logic/logic_discovery/order_to_cash/order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) | 30 | ✅ 25 scenarios: 25 passed |

</details>



&nbsp;

### Rule coverage by tests

**71 of 72 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when date_shipped is not None]` | App Integration | 52: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +49 more |
| `Order.row_event → _request_approval() [when order_status == 'Awaiting Approval']` | Order Approval | 16: Submit over the threshold goes for approval; Approve lets it ship; Reject without a reason is refused; +13 more |
| `Rule.state(column=SysTaskOrderApproval.task_status, action="task_action", transitions=SysApprovalTaskTransition)` | Order Approval | 12: Approve lets it ship; Reject without a reason is refused; Reject with a reason cancels the Order; +9 more |
| `SysTaskOrderApproval.assigned_role = SysConfig.current().escalation_role if task_action == 'escalate' else SysConfig.current().approver_role set on is_inserted() or task_action == 'escalate'` | Order Approval | 16: Submit over the threshold goes for approval; Approve lets it ship; Reject without a reason is refused; +13 more |
| `SysTaskOrderApproval.respond_by = now() + timedelta(days=SysConfig.current().escalation_respond_days if task_action == 'escalate' else SysConfig.current().approval_respond_days) set on is_inserted() or task_action == 'escalate'` | Order Approval | 16: Submit over the threshold goes for approval; Approve lets it ship; Reject without a reason is refused; +13 more |
| `SysTaskOrderApproval.escalated_on = now() set on task_action == 'escalate'` | Order Approval | 16: Submit over the threshold goes for approval; Approve lets it ship; Reject without a reason is refused; +13 more |
| `SysTaskOrderApproval.created_by = Security.current_user_name() set on is_inserted()` | Order Approval | 16: Submit over the threshold goes for approval; Approve lets it ship; Reject without a reason is refused; +13 more |
| `SysTaskOrderApproval.created_on = now() set on is_inserted()` | Order Approval | 16: Submit over the threshold goes for approval; Approve lets it ship; Reject without a reason is refused; +13 more |
| `SysTaskOrderApproval.created_amount_total = copy of Order.amount_total` | Order Approval | 16: Submit over the threshold goes for approval; Approve lets it ship; Reject without a reason is refused; +13 more |
| `SysTaskOrderApproval.claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')` | Order Approval | 16: Submit over the threshold goes for approval; Approve lets it ship; Reject without a reason is refused; +13 more |
| `SysTaskOrderApproval.claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')` | Order Approval | 16: Submit over the threshold goes for approval; Approve lets it ship; Reject without a reason is refused; +13 more |
| `SysTaskOrderApproval.decided_by = Security.current_user_name() set on task_action in ('approve', 'reject')` | Order Approval | 16: Submit over the threshold goes for approval; Approve lets it ship; Reject without a reason is refused; +13 more |
| `SysTaskOrderApproval.decided_on = now() set on task_action in ('approve', 'reject')` | Order Approval | 16: Submit over the threshold goes for approval; Approve lets it ship; Reject without a reason is refused; +13 more |
| `SysTaskOrderApproval.decided_amount_total = order.amount_total set on task_action in ('approve', 'reject')` | Order Approval | 16: Submit over the threshold goes for approval; Approve lets it ship; Reject without a reason is refused; +13 more |
| `SysTaskOrderApproval: required decision_comment [when task_action == 'reject']` | Order Approval | 11: Reject without a reason is refused; A late approval is escalated to the sales director; An approval task cannot be posted directly; +8 more |
| `SysTaskOrderApproval.row_event → _decide_the_order() [when task_action in ('approve', 'reject')]` | Order Approval | 4: Approve lets it ship; Reject without a reason is refused; Reject with a reason cancels the Order; +1 more |
| `SysTaskOrderApproval: not logic_row.is_inserted() or logic_row.nest_level > 0` | Order Approval | 11: Reject without a reason is refused; A late approval is escalated to the sales director; An approval task cannot be posted directly; +8 more |
| `SysTaskOrderApproval: Security.current_user_has_role(assigned_role)` | Order Approval | 11: Reject without a reason is refused; A late approval is escalated to the sales director; An approval task cannot be posted directly; +8 more |
| `SysTaskOrderApproval: Security.current_user_name() not in (created_by, order.created_by)` | Order Approval | 11: Reject without a reason is refused; A late approval is escalated to the sales director; An approval task cannot be posted directly; +8 more |
| `SysTaskOrderApproval: logic_row.old_row.claimed_by == Security.current_user_name()` | Order Approval | 11: Reject without a reason is refused; A late approval is escalated to the sales director; An approval task cannot be posted directly; +8 more |
| `SysTaskOrderApproval: logic_row.is_inserted() or task_action in ('claim', 'release', 'escalate') or not logic_row.are_attributes_changed([SysTaskOrderApproval.claimed_by, SysTaskOrderApproval.claimed_on, SysTaskOrderApproval.assigned_role, SysTaskOrderApproval.respond_by, SysTaskOrderApproval.escalated_on])` | Order Approval | 11: Reject without a reason is refused; A late approval is escalated to the sales director; An approval task cannot be posted directly; +8 more |
| `SysTaskOrderApproval: timer_context.get() is not None` | Order Approval | 11: Reject without a reason is refused; A late approval is escalated to the sales director; An approval task cannot be posted directly; +8 more |
| `SysTaskOrderApproval: logic_row.nest_level > 0` | Order Approval | 11: Reject without a reason is refused; A late approval is escalated to the sales director; An approval task cannot be posted directly; +8 more |
| `SysTaskOrderApproval: logic_row.is_inserted() or logic_row.is_updated() and not logic_row.are_attributes_changed([SysTaskOrderApproval.created_by, SysTaskOrderApproval.created_on, SysTaskOrderApproval.reason, SysTaskOrderApproval.order_id, SysTaskOrderApproval.created_amount_total])` | Order Approval | 11: Reject without a reason is refused; A late approval is escalated to the sales director; An approval task cannot be posted directly; +8 more |
| `SysTaskOrderApproval: logic_row.is_inserted() or task_action in ('approve', 'reject') or not logic_row.are_attributes_changed([SysTaskOrderApproval.decided_by, SysTaskOrderApproval.decided_on, SysTaskOrderApproval.decided_amount_total])` | Order Approval | 11: Reject without a reason is refused; A late approval is escalated to the sales director; An approval task cannot be posted directly; +8 more |
| `SysTaskOrderApproval: logic_row.is_inserted() or not logic_row.are_attributes_changed([SysTaskOrderApproval.decision_comment]) or logic_row.old_row.task_status == 'Claimed' and logic_row.old_row.claimed_by == Security.current_user_name()` | Order Approval | 11: Reject without a reason is refused; A late approval is escalated to the sales director; An approval task cannot be posted directly; +8 more |
| `Rule.state(column=Order.order_status, action="order_action", transitions=SysOrderTransition, conditions={"needs_approval": lambda row: row.a` | Order Fulfillment | 38: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +35 more |
| `Order.item_count = count(Item)` | Order Fulfillment | 50: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +47 more |
| `Order: order_status in ('Started', 'Cancelled') or item_count > 0` | Order Fulfillment | 5: Submitting an empty Order is refused; A submitted Order cannot be deleted; Approving on the Order is refused; +2 more |
| `Order: logic_row.is_inserted() or (row if logic_row.is_deleted() else logic_row.old_row).order_status == 'Started' or logic_row.is_updated() and not logic_row.are_attributes_changed([Order.customer_id, Order.amount_total, Order.item_count])` | Order Fulfillment | 5: Submitting an empty Order is refused; A submitted Order cannot be deleted; Approving on the Order is refused; +2 more |
| `Item: logic_row.is_inserted() or order.order_status == 'Started' or not logic_row.are_attributes_changed([Item.product_id, Item.quantity, Item.order_id])` | Order Fulfillment | 1: Changing the price directly is refused |
| `Order.created_by = Security.current_user_name() set on is_inserted()` | Order Fulfillment | 52: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +49 more |
| `Order: logic_row.is_inserted() or not logic_row.are_attributes_changed([Order.created_by])` | Order Fulfillment | 5: Submitting an empty Order is refused; A submitted Order cannot be deleted; Approving on the Order is refused; +2 more |
| `Order: logic_row.nest_level > 0` | Order Fulfillment | 5: Submitting an empty Order is refused; A submitted Order cannot be deleted; Approving on the Order is refused; +2 more |
| `Order.row_event → _send_to_warehouse() [when order_status == 'Ready to Ship']` | Order Fulfillment | 23: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +20 more |
| `Order.date_shipped = today() set on order_status == 'Shipped'` | Order Fulfillment | 52: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +49 more |
| `Order: order_action == 'ship' or (not date_shipped if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.date_shipped]))` | Order Fulfillment | 5: Submitting an empty Order is refused; A submitted Order cannot be deleted; Approving on the Order is refused; +2 more |
| `Order.row_event → _withdraw_open_tasks() [when order_action == 'cancel']` | Order Fulfillment | 3: Cancelling an Order takes it out of the balance; Cancelling a Awaiting Approval Order withdraws its task; Cancelling a Ready to Ship Order withdraws its warehouse task |
| `Rule.state(column=SysTaskOrderFulfillment.task_status, action="task_action", transitions=SysFulfillmentTaskTransition)` | Order Fulfillment | 14: Shipping an Order sends its id to order_shipped; Changing a shipped Order sends no second message; Shipping an Order takes it out of the balance; +11 more |
| `SysTaskOrderFulfillment.assigned_role = SysConfig.current().fulfillment_role set on is_inserted()` | Order Fulfillment | 23: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +20 more |
| `SysTaskOrderFulfillment.created_by = Security.current_user_name() set on is_inserted()` | Order Fulfillment | 23: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +20 more |
| `SysTaskOrderFulfillment.created_on = now() set on is_inserted()` | Order Fulfillment | 23: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +20 more |
| `SysTaskOrderFulfillment.created_amount_total = copy of Order.amount_total` | Order Fulfillment | 23: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +20 more |
| `SysTaskOrderFulfillment.claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release')` | Order Fulfillment | 23: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +20 more |
| `SysTaskOrderFulfillment.claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release')` | Order Fulfillment | 23: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +20 more |
| `SysTaskOrderFulfillment.decided_by = Security.current_user_name() set on task_action == 'ship'` | Order Fulfillment | 23: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +20 more |
| `SysTaskOrderFulfillment.decided_on = now() set on task_action == 'ship'` | Order Fulfillment | 23: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +20 more |
| `SysTaskOrderFulfillment.row_event → _ship_the_order() [when task_action == 'ship']` | Order Fulfillment | 5: Shipping an Order sends its id to order_shipped; Changing a shipped Order sends no second message; Shipping an Order takes it out of the balance; +2 more |
| `SysTaskOrderFulfillment: not logic_row.is_inserted() or logic_row.nest_level > 0` | Order Fulfillment | 8: Only the holder writes the comment on an approval; A warehouse task cannot be posted directly; Only the warehouse can claim a warehouse task; +5 more |
| `SysTaskOrderFulfillment: Security.current_user_has_role(assigned_role)` | Order Fulfillment | 8: Only the holder writes the comment on an approval; A warehouse task cannot be posted directly; Only the warehouse can claim a warehouse task; +5 more |
| `SysTaskOrderFulfillment: logic_row.old_row.claimed_by == Security.current_user_name()` | Order Fulfillment | 8: Only the holder writes the comment on an approval; A warehouse task cannot be posted directly; Only the warehouse can claim a warehouse task; +5 more |
| `SysTaskOrderFulfillment: logic_row.is_inserted() or task_action in ('claim', 'release') or not logic_row.are_attributes_changed([SysTaskOrderFulfillment.claimed_by, SysTaskOrderFulfillment.claimed_on, SysTaskOrderFulfillment.assigned_role])` | Order Fulfillment | 8: Only the holder writes the comment on an approval; A warehouse task cannot be posted directly; Only the warehouse can claim a warehouse task; +5 more |
| `SysTaskOrderFulfillment: logic_row.nest_level > 0` | Order Fulfillment | 8: Only the holder writes the comment on an approval; A warehouse task cannot be posted directly; Only the warehouse can claim a warehouse task; +5 more |
| `SysTaskOrderFulfillment: logic_row.is_inserted() or logic_row.is_updated() and not logic_row.are_attributes_changed([SysTaskOrderFulfillment.created_by, SysTaskOrderFulfillment.created_on, SysTaskOrderFulfillment.reason, SysTaskOrderFulfillment.order_id, SysTaskOrderFulfillment.created_amount_total])` | Order Fulfillment | 8: Only the holder writes the comment on an approval; A warehouse task cannot be posted directly; Only the warehouse can claim a warehouse task; +5 more |
| `SysTaskOrderFulfillment: logic_row.is_inserted() or task_action == 'ship' or not logic_row.are_attributes_changed([SysTaskOrderFulfillment.decided_by, SysTaskOrderFulfillment.decided_on])` | Order Fulfillment | 8: Only the holder writes the comment on an approval; A warehouse task cannot be posted directly; Only the warehouse can claim a warehouse task; +5 more |
| `SysTaskOrderFulfillment: logic_row.is_inserted() or not logic_row.are_attributes_changed([SysTaskOrderFulfillment.decision_comment]) or logic_row.old_row.task_status == 'Claimed' and logic_row.old_row.claimed_by == Security.current_user_name()` | Order Fulfillment | 8: Only the holder writes the comment on an approval; A warehouse task cannot be posted directly; Only the warehouse can claim a warehouse task; +5 more |
| `Customer: balance <= credit_limit` | Check Credit | 3: Order over the credit limit is refused; Raising a quantity over the credit limit is refused; Only an admin changes a credit limit |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None and order_status != 'Cancelled'` | Check Credit | 52: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +49 more |
| `Order.amount_total = sum(Item.amount)` | Check Credit | 50: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +47 more |
| `Item.amount = quantity * unit_price` | Check Credit | 50: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +47 more |
| `Item.unit_price = copy of Product.unit_price` | Check Credit | 50: Shipping an Order sends its id to order_shipped; Submitting an Order sends no message; Changing a shipped Order sends no second message; +47 more |
| `Item: not logic_row.are_attributes_changed([Item.unit_price]) or logic_row.are_attributes_changed([Item.product_id])` | Check Credit | 1: Changing the price directly is refused |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |
| `SysConfig: by_admin()` | (none) | ⚠ not seen in any scenario's log |
| `SysOrderState: by_admin()` | (none) | ⚠ not seen in any scenario's log |
| `SysOrderTransition: by_admin()` | (none) | 2: Only an admin changes the settings; Only an admin changes the transitions |
| `SysApprovalTaskState: by_admin()` | (none) | ⚠ not seen in any scenario's log |
| `SysApprovalTaskTransition: by_admin()` | (none) | ⚠ not seen in any scenario's log |
| `SysFulfillmentTaskState: by_admin()` | (none) | ⚠ not seen in any scenario's log |
| `SysFulfillmentTaskTransition: by_admin()` | (none) | ⚠ not seen in any scenario's log |
| `Customer: by_admin() or not (logic_row.is_inserted() or logic_row.are_attributes_changed([Customer.credit_limit]))` | (none) | 3: Order over the credit limit is refused; Raising a quantity over the credit limit is refused; Only an admin changes a credit limit |
| `each_class: False` | (none) | ⚠ not seen in any scenario's log |

</details>


_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**72 rules implement these requirements** (65 declarative, 7 Python events).

Each requirement below is shown with the rules that implement it. **The rules are what runs:** the engine enforces them on every change to the data, from every source (Admin App, API, messages), so they cannot be skipped. Read a requirement beside its rules, and you have traced it from business policy to the running system.

_Declarative rules are shown exactly as declared. Events are Python code: the report shows what each one says it does (its docstring), not an analysis of the code. Where a logic diagram is shown, click it to see how the rules connect._

<details markdown>
<summary>How to create or refresh the logic diagrams</summary>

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

Tests: ✅ 12 scenarios: 12 passed

```
**Check Credit**, on placing orders:

1. The Customer's balance does not exceed the credit limit.
2. The Customer's balance is the sum of the unshipped, not Cancelled, Order amount_total.
3. The Order's amount_total is the sum of the Item amount.
4. The Item amount is the quantity * unit_price.
5. The Item unit_price is copied from the Product unit_price.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Customer: balance <= credit_limit` | constraint | declarative | Error: Customer {row.name} balance ({row.balance}) exceeds credit limit ({row.credit_limit}) | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None and order_status != 'Cancelled'` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Order.amount_total = sum(Item.amount)` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Item.amount = quantity * unit_price` | formula | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Item.unit_price = copy of Product.unit_price` | copy | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Item: not logic_row.are_attributes_changed([Item.unit_price]) or logic_row.are_attributes_changed([Item.product_id])` | constraint | declarative | Error: Item unit_price comes from the Product: it cannot be changed directly | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |

<details markdown>
<summary>Logic diagram: check_credit</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: check_credit](check_credit/logic_diagrams/logic_diagram_check_credit.svg)

</td>
<td width="35%">

**Rules**

1. `unit_price = copy(unit_price)`<br>
2. `amount = quantity * unit_price`<br>
3. `amount_total = sum(amount)`<br>
4. `balance = sum(amount_total where date_shipped, order_status)`<br>
5. constraint: `Customer`<br>
6. constraint: `Item`<br>
1. The Customer's balance does not exceed the credit limit.<br>
2. The Customer's balance is the sum of the unshipped, not Cancelled, Order amount_total.<br>
3. The Order's amount_total is the sum of the Item amount.<br>
4. The Item amount is the quantity * unit_price.<br>
5. The Item unit_price is copied from the Product unit_price.

</td>
</tr></table>

</details>

#### App Integration

Process: Order To Cash

Tests: ✅ 3 scenarios: 3 passed

```
**App Integration:**

1. When an Order ships, tell the shipping company: send the Order's id to the Kafka topic `order_shipped`.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when date_shipped is not None]` | after_flush_row_event | event (Python) | (no docstring) | [app_integration.py](../../logic/logic_discovery/order_to_cash/app_integration.py) |

<details markdown>
<summary>Logic diagram: app_integration</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: app_integration](app_integration/logic_diagrams/logic_diagram_app_integration.svg)

</td>
<td width="35%">

**Rules**

1. `Order` → `send_row_to_kafka` (after_flush)<br>
1. When an Order ships, tell the shipping company: send the Order's id to the Kafka topic `order_shipped`.

</td>
</tr></table>

</details>

#### Order Approval

Process: Order To Cash

Tests: ✅ 21 scenarios: 21 passed

```
**Order Approval:**

1. When an Order over 1,000 is submitted, it goes to the sales managers for approval, to respond within 2 days.
2. Approve lets it ship. Reject requires a reason, and cancels the Order.
3. If it is not decided in time, it is escalated to the sales director, with 2 more days.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Order.row_event → _request_approval() [when order_status == 'Awaiting Approval']` | row_event | event (Python) | Order event: a submitted Order over the approval threshold goes to the sales managers, as an approval task in their queue. | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `Rule.state(column=SysTaskOrderApproval.task_status, action="task_action", transitions=SysApprovalTaskTransition)` | state | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.assigned_role = SysConfig.current().escalation_role if task_action == 'escalate' else SysConfig.current().approver_role set on is_inserted() or task_action == 'escalate'` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.respond_by = now() + timedelta(days=SysConfig.current().escalation_respond_days if task_action == 'escalate' else SysConfig.current().approval_respond_days) set on is_inserted() or task_action == 'escalate'` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.escalated_on = now() set on task_action == 'escalate'` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.created_by = Security.current_user_name() set on is_inserted()` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.created_on = now() set on is_inserted()` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.created_amount_total = copy of Order.amount_total` | copy | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.decided_by = Security.current_user_name() set on task_action in ('approve', 'reject')` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.decided_on = now() set on task_action in ('approve', 'reject')` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.decided_amount_total = order.amount_total set on task_action in ('approve', 'reject')` | formula | declarative |  | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: required decision_comment [when task_action == 'reject']` | required | declarative | Error: Reject requires a reason (decision_comment) | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval.row_event → _decide_the_order() [when task_action in ('approve', 'reject')]` | row_event | event (Python) | SysTaskOrderApproval event: the decision (approve or reject) requests the Order's own action, so approve lets it ship and reject cancels it. | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: not logic_row.is_inserted() or logic_row.nest_level > 0` | constraint | declarative | Error: Approval tasks are created by the rules (an Order submitted over the threshold), not directly | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: Security.current_user_has_role(assigned_role)` | constraint | declarative | Error: Task {row.id} is for the {row.assigned_role} team | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: Security.current_user_name() not in (created_by, order.created_by)` | constraint | declarative | Error: Task {row.id}: you cannot approve your own request | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: logic_row.old_row.claimed_by == Security.current_user_name()` | constraint | declarative | Error: Task {row.id}: only the person who claimed it can {row.task_action} it | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: logic_row.is_inserted() or task_action in ('claim', 'release', 'escalate') or not logic_row.are_attributes_changed([SysTaskOrderApproval.claimed_by, SysTaskOrderApproval.claimed_on, SysTaskOrderApproval.assigned_role, SysTaskOrderApproval.respond_by, SysTaskOrderApproval.escalated_on])` | constraint | declarative | Error: Task {row.id}: who holds it, its team and its deadline change only by Claim, Release and the escalation timer | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: timer_context.get() is not None` | constraint | declarative | Error: Task {row.id}: escalation is done by the timer, when the deadline passes | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: logic_row.nest_level > 0` | constraint | declarative | Error: Task {row.id} is withdrawn only by cancelling its Order | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: logic_row.is_inserted() or logic_row.is_updated() and not logic_row.are_attributes_changed([SysTaskOrderApproval.created_by, SysTaskOrderApproval.created_on, SysTaskOrderApproval.reason, SysTaskOrderApproval.order_id, SysTaskOrderApproval.created_amount_total])` | constraint | declarative | Error: Task {row.id}: its record (who asked, for what) is kept: it cannot be changed or deleted | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: logic_row.is_inserted() or task_action in ('approve', 'reject') or not logic_row.are_attributes_changed([SysTaskOrderApproval.decided_by, SysTaskOrderApproval.decided_on, SysTaskOrderApproval.decided_amount_total])` | constraint | declarative | Error: Task {row.id}: the decision (who, when, what) is set only by Approve or Reject | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |
| `SysTaskOrderApproval: logic_row.is_inserted() or not logic_row.are_attributes_changed([SysTaskOrderApproval.decision_comment]) or logic_row.old_row.task_status == 'Claimed' and logic_row.old_row.claimed_by == Security.current_user_name()` | constraint | declarative | Error: Task {row.id}: only the person holding it can write its comment | [order_approval.py](../../logic/logic_discovery/order_to_cash/order_approval.py) |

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

<details markdown>
<summary>Logic diagram: order_approval</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: order_approval](order_approval/logic_diagrams/logic_diagram_order_approval.svg)

</td>
<td width="35%">

**Rules**

1. `created_amount_total = copy(amount_total)`<br>
2. `assigned_role = models.SysConfig.current().escalation_role if task_action == 'escalate' else models.SysConfig.current().approver_role set on is_inserted() or task_action == 'escalate'`<br>
3. `respond_by = now() + timedelta(days=models.SysConfig.current().escalation_respond_days if task_action == 'escalate' else models.SysConfig.current().approval_respond_days) set on is_inserted() or task_action == 'escalate'`<br>
4. `escalated_on = now() set on task_action == 'escalate'`<br>
5. `created_by = Security.current_user_name() set on is_inserted()`<br>
6. `created_on = now() set on is_inserted()`<br>
7. `claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')`<br>
8. `claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')`<br>
9. `decided_by = Security.current_user_name() set on task_action in ('approve', 'reject')`<br>
10. `decided_on = now() set on task_action in ('approve', 'reject')`<br>
11. `decided_amount_total = order.amount_total set on task_action in ('approve', 'reject')`<br>
12. `task_status = state(task_action, SysApprovalTaskTransition)`<br>
13. constraint: `SysTaskOrderApproval`<br>
14. `Order` → `_request_approval` (row_event) — Order event: a submitted Order over the approval threshold goes to the sales managers, as an approval task in their queue.<br>
15. `SysTaskOrderApproval` → `_decide_the_order` (row_event) — SysTaskOrderApproval event: the decision (approve or reject) requests the Order's own action, so approve lets it ship and reject cancels it.<br>
1. When an Order over 1,000 is submitted, it goes to the sales managers for approval, to respond within 2 days.<br>
2. Approve lets it ship. Reject requires a reason, and cancels the Order.<br>
3. If it is not decided in time, it is escalated to the sales director, with 2 more days.

</td>
</tr></table>

</details>

#### Order Fulfillment

Process: Order To Cash

Tests: ✅ 25 scenarios: 25 passed

```
**Order Fulfillment:**

1. A new Order is Started. Submit sends it on; it must have at least one Item.
2. An Order ready to ship (submitted, and approved if it needed approval) goes to the warehouse team.
3. Ship sets date_shipped.
4. An Order not yet shipped can be cancelled.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Rule.state(column=Order.order_status, action="order_action", transitions=SysOrderTransition, conditions={"needs_approval": lambda row: row.a` | state | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.item_count = count(Item)` | count | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: order_status in ('Started', 'Cancelled') or item_count > 0` | constraint | declarative | Error: Order {row.id} needs at least one Item to be submitted | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: logic_row.is_inserted() or (row if logic_row.is_deleted() else logic_row.old_row).order_status == 'Started' or logic_row.is_updated() and not logic_row.are_attributes_changed([Order.customer_id, Order.amount_total, Order.item_count])` | constraint | declarative | Error: Order {row.id} is {row.order_status}: what was submitted (customer, items, total) cannot change | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item: logic_row.is_inserted() or order.order_status == 'Started' or not logic_row.are_attributes_changed([Item.product_id, Item.quantity, Item.order_id])` | constraint | declarative | Error: Order {row.order_id} is {row.order.order_status}: its Items cannot change | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.created_by = Security.current_user_name() set on is_inserted()` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: logic_row.is_inserted() or not logic_row.are_attributes_changed([Order.created_by])` | constraint | declarative | Error: Order {row.id}: who placed it cannot change | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: logic_row.nest_level > 0` | constraint | declarative | Error: Order {row.id}: {row.order_action} is done on its task, not on the Order | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.row_event → _send_to_warehouse() [when order_status == 'Ready to Ship']` | row_event | event (Python) | Order event: an Order that becomes Ready to Ship goes to the warehouse team, as a fulfillment task in their queue. | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.date_shipped = today() set on order_status == 'Shipped'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: order_action == 'ship' or (not date_shipped if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.date_shipped]))` | constraint | declarative | Error: Order {row.id}: date_shipped is set only by Ship | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.row_event → _withdraw_open_tasks() [when order_action == 'cancel']` | row_event | event (Python) | Order event: cancelling an Order withdraws its open (Queued or Claimed) approval and fulfillment tasks. | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Rule.state(column=SysTaskOrderFulfillment.task_status, action="task_action", transitions=SysFulfillmentTaskTransition)` | state | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.assigned_role = SysConfig.current().fulfillment_role set on is_inserted()` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.created_by = Security.current_user_name() set on is_inserted()` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.created_on = now() set on is_inserted()` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.created_amount_total = copy of Order.amount_total` | copy | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release')` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release')` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.decided_by = Security.current_user_name() set on task_action == 'ship'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.decided_on = now() set on task_action == 'ship'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment.row_event → _ship_the_order() [when task_action == 'ship']` | row_event | event (Python) | SysTaskOrderFulfillment event: the warehouse's Ship requests the Order's own ship action (Rule.state checks it). | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment: not logic_row.is_inserted() or logic_row.nest_level > 0` | constraint | declarative | Error: Fulfillment tasks are created by the rules (an Order ready to ship), not directly | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment: Security.current_user_has_role(assigned_role)` | constraint | declarative | Error: Task {row.id} is for the {row.assigned_role} team | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment: logic_row.old_row.claimed_by == Security.current_user_name()` | constraint | declarative | Error: Task {row.id}: only the person who claimed it can {row.task_action} it | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment: logic_row.is_inserted() or task_action in ('claim', 'release') or not logic_row.are_attributes_changed([SysTaskOrderFulfillment.claimed_by, SysTaskOrderFulfillment.claimed_on, SysTaskOrderFulfillment.assigned_role])` | constraint | declarative | Error: Task {row.id}: who holds it and its team change only by Claim and Release | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment: logic_row.nest_level > 0` | constraint | declarative | Error: Task {row.id} is withdrawn only by cancelling its Order | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment: logic_row.is_inserted() or logic_row.is_updated() and not logic_row.are_attributes_changed([SysTaskOrderFulfillment.created_by, SysTaskOrderFulfillment.created_on, SysTaskOrderFulfillment.reason, SysTaskOrderFulfillment.order_id, SysTaskOrderFulfillment.created_amount_total])` | constraint | declarative | Error: Task {row.id}: its record (who asked, for what) is kept: it cannot be changed or deleted | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment: logic_row.is_inserted() or task_action == 'ship' or not logic_row.are_attributes_changed([SysTaskOrderFulfillment.decided_by, SysTaskOrderFulfillment.decided_on])` | constraint | declarative | Error: Task {row.id}: who shipped it, and when, is set only by Ship | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `SysTaskOrderFulfillment: logic_row.is_inserted() or not logic_row.are_attributes_changed([SysTaskOrderFulfillment.decision_comment]) or logic_row.old_row.task_status == 'Claimed' and logic_row.old_row.claimed_by == Security.current_user_name()` | constraint | declarative | Error: Task {row.id}: only the person holding it can write its comment | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |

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

<details markdown>
<summary>Logic diagram: order_fulfillment</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: order_fulfillment](order_fulfillment/logic_diagrams/logic_diagram_order_fulfillment.svg)

</td>
<td width="35%">

**Rules**

1. `created_amount_total = copy(amount_total)`<br>
2. `created_by = Security.current_user_name() set on is_inserted()`<br>
3. `date_shipped = today() set on order_status == 'Shipped'`<br>
4. `assigned_role = models.SysConfig.current().fulfillment_role set on is_inserted()`<br>
5. `created_by = Security.current_user_name() set on is_inserted()`<br>
6. `created_on = now() set on is_inserted()`<br>
7. `claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release')`<br>
8. `claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release')`<br>
9. `decided_by = Security.current_user_name() set on task_action == 'ship'`<br>
10. `decided_on = now() set on task_action == 'ship'`<br>
11. `order_status = state(order_action, SysOrderTransition) [needs_approval]`<br>
12. `task_status = state(task_action, SysFulfillmentTaskTransition)`<br>
13. `item_count = count(Item)`<br>
14. constraint: `Order`<br>
15. constraint: `Item`<br>
16. constraint: `SysTaskOrderFulfillment`<br>
17. `Order` → `_send_to_warehouse` (row_event) — Order event: an Order that becomes Ready to Ship goes to the warehouse team, as a fulfillment task in their queue.<br>
18. `Order` → `_withdraw_open_tasks` (row_event) — Order event: cancelling an Order withdraws its open (Queued or Claimed) approval and fulfillment tasks.<br>
19. `SysTaskOrderFulfillment` → `_ship_the_order` (row_event) — SysTaskOrderFulfillment event: the warehouse's Ship requests the Order's own ship action (Rule.state checks it).<br>
1. A new Order is Started. Submit sends it on; it must have at least one Item.<br>
2. An Order ready to ship (submitted, and approved if it needed approval) goes to the warehouse team.<br>
3. Ship sets date_shipped.<br>
4. An Order not yet shipped can be cancelled.

</td>
</tr></table>

</details>


&nbsp;
&nbsp;

## Data Model

The tables the rules run over. Derived columns (in italics) are computed by rules — no code writes them. Tinted groups are the subtypes.

![db diagram](db_diagram.generated.svg)

_Generated from `docs/db.dbml` (parents above children; shaded rows are derived by rules). To use your own layout, save it as `docs/db_diagram.png`._



&nbsp;

### Derived columns


<details markdown>
<summary>Show the 26 derived columns and their rules</summary>

| Table | Column | Rule | Definition |
|---|---|---|---|
| SysTaskOrderApproval | assigned_role | formula | `SysTaskOrderApproval.assigned_role = SysConfig.current().escalation_role if task_action == 'escalate' else SysConfig.current().approver_role set on is_inserted() or task_action == 'escalate'` |
| SysTaskOrderApproval | respond_by | formula | `SysTaskOrderApproval.respond_by = now() + timedelta(days=SysConfig.current().escalation_respond_days if task_action == 'escalate' else SysConfig.current().approval_respond_days) set on is_inserted() or task_action == 'escalate'` |
| SysTaskOrderApproval | escalated_on | formula | `SysTaskOrderApproval.escalated_on = now() set on task_action == 'escalate'` |
| SysTaskOrderApproval | created_by | formula | `SysTaskOrderApproval.created_by = Security.current_user_name() set on is_inserted()` |
| SysTaskOrderApproval | created_on | formula | `SysTaskOrderApproval.created_on = now() set on is_inserted()` |
| SysTaskOrderApproval | created_amount_total | copy | `SysTaskOrderApproval.created_amount_total = copy of Order.amount_total` |
| SysTaskOrderApproval | claimed_by | formula | `SysTaskOrderApproval.claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')` |
| SysTaskOrderApproval | claimed_on | formula | `SysTaskOrderApproval.claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')` |
| SysTaskOrderApproval | decided_by | formula | `SysTaskOrderApproval.decided_by = Security.current_user_name() set on task_action in ('approve', 'reject')` |
| SysTaskOrderApproval | decided_on | formula | `SysTaskOrderApproval.decided_on = now() set on task_action in ('approve', 'reject')` |
| SysTaskOrderApproval | decided_amount_total | formula | `SysTaskOrderApproval.decided_amount_total = order.amount_total set on task_action in ('approve', 'reject')` |
| Order | item_count | count | `Order.item_count = count(Item)` |
| Order | created_by | formula | `Order.created_by = Security.current_user_name() set on is_inserted()` |
| Order | date_shipped | formula | `Order.date_shipped = today() set on order_status == 'Shipped'` |
| SysTaskOrderFulfillment | assigned_role | formula | `SysTaskOrderFulfillment.assigned_role = SysConfig.current().fulfillment_role set on is_inserted()` |
| SysTaskOrderFulfillment | created_by | formula | `SysTaskOrderFulfillment.created_by = Security.current_user_name() set on is_inserted()` |
| SysTaskOrderFulfillment | created_on | formula | `SysTaskOrderFulfillment.created_on = now() set on is_inserted()` |
| SysTaskOrderFulfillment | created_amount_total | copy | `SysTaskOrderFulfillment.created_amount_total = copy of Order.amount_total` |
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
| default-roles-kcals | ✅ | — | — | — |
| uma_authorization | ✅ | — | — | — |
| sales | ✅ | ✅ | ✅ | ✅ |
| sales_manager | ✅ | ✅ | ✅ | — |
| sales_director | ✅ | ✅ | ✅ | — |
| warehouse | ✅ | ✅ | ✅ | — |


&nbsp;

### Row-level grants (Grant)

None declared (`Grant`).


&nbsp;
&nbsp;

## Messages and APIs

How data enters and leaves beyond the standard API: Kafka topics in and out, custom HTTP endpoints — and whether any test touches each one.

**Kafka mode: simulated (no broker).** `KAFKA_SERVER` is not set, so no Kafka consumer or producer runs. The tests deliver inbound messages by calling `/consume_debug`, which runs the same parse-and-save function the live consumer uses, so lookups, rules and the saved message are exercised, but Kafka delivery itself is not. Outbound messages are built and logged, not sent. To test with a real broker, set `KAFKA_SERVER` and `KAFKA_CONSUMER_GROUP` (see `integration/kafka/kafka_readme.md`).

| Direction | Channel | Name | Tests mention it | Handler | Tables created | Message shape | Requirement |
|---|---|---|---|---|---|---|---|
| ⬅ out | Kafka | `order_shipped` | ⚠ message checked in the log, not on the topic | Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when date_shipped is not None] - (no docstring) |  | [order_shipped.json](../../integration/kafka/message_formats/order_shipped.json) | App Integration |
| ➡ in | HTTP | `GET /page_help` | ⚠ no test mentions it | `all_page_help()` - which pages have help. The app asks once, at the start, so it knows where to show the panel before it draws a page |  |  |  |
| ➡ in | HTTP | `GET /page_help/<table>` | ⚠ no test mentions it | `page_help()` - a table's help text, and what this user may do |  |  |  |
| ➡ in | HTTP | `PUT /page_help/<table>` | ⚠ no test mentions it | `save_page_help()` - {"page": "list", "text": "Markdown", "version": as read} |  |  |  |
| ➡ in | HTTP | `GET /page_suggestions/<table>` | ⚠ no test mentions it | `page_suggestions()` - (no docstring) |  |  |  |
| ➡ in | HTTP | `POST /page_suggestions/<table>` | ⚠ no test mentions it | `add_page_suggestion()` - {"page": "record", "suggestion": "Markdown"} |  |  |  |
| ➡ in | HTTP | `PATCH /page_suggestions/<table>/<int:suggestion_id>` | ⚠ no test mentions it | `decide_page_suggestion()` - {"status": "Accepted", "response": "Markdown", "version": as read} |  |  |  |
| ➡ in | HTTP | `GET /tour` | ⚠ no test mentions it | `tour()` - the Live Demo page |  |  |  |
| ➡ in | HTTP | `GET /tour/agent-change.jpg` | ⚠ no test mentions it | `tour_agent()` - step 3's picture: a real business change, made in the Agent window |  |  |  |
| ➡ in | HTTP | `GET /tour/source` | ⚠ no test mentions it | `tour_source()` - the project's prompt and rules, for the demo to show |  |  |  |
| ➡ in | HTTP | `POST /tour/now` | ✅ | `tour_now()` - where the person is in the demo, for their AI partner: written to logs/demo_now.md, which demo_debrief.md tells it to read. Only a step number, a yes/no and an Order number are taken from the page, so no text can be passed to the AI. |  |  |  |
| ➡ in | HTTP | `GET /work_queues` | ⚠ no test mentions it | `work_queues()` - API service work_queues: the task tables' counts, as a page for the Admin App's home (ui/admin/home.js) |  |  |  |

_"Tests mention it" checks the test sources, not delivery._

<details markdown>
<summary>How to read this column</summary>

A passing scenario proves a message reached a topic or an endpoint only if its steps look for it there. A handler that ran (see the logic log) is weaker evidence than a step that consumes the message. Channels no test mentions are flagged.

</details>

<details markdown>
<summary>How to read this table</summary>

Topics and endpoints are read from the discovery folders. The condition that triggers an outbound message lives in Python (see the rules under each requirement); here it is described by the handler's docstring. "Tables created" lists rows the handler's code constructs, following its calls within the project; blank means none were found, not that none exist.

</details>


<details markdown>
<summary>Message shape: order_shipped</summary>

```json
{"id": 1}
```
</details>


&nbsp;
&nbsp;

## Tests and Results

**✅ 61 scenarios: 61 passed, 0 failed; took 2.1 s** (from the last run, `logs/behave.log`).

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

**1. Have AI create them.** This project's context tells your AI assistant how (`.github/copilot-instructions.md`, `docs/context/testing.md`). Just say:

```

create tests from rules

```

The assistant reads `database/models.py`, the logic files and the custom APIs, then writes `.feature` files and step implementations under `test/api_logic_server_behave/features/`. Then say `run the tests` and `run the requirements traceability report` and the assistant does both.

Or, to have each requirement's tests linked in the Tests column above (it matches on `Feature:` name), say which names to use:

```

create tests from rules, one Feature per requirement, named exactly:
- App Integration
- Check Credit
- Order Approval
- Order Fulfillment

```

_Tests with other names still run and appear below; they just aren't linked to a requirement._

**2. You can also define tests manually.** Add a `<name>.feature` file (Gherkin) under `test/api_logic_server_behave/features/` and its steps under `features/steps/`. The steps call the running API, so tests exercise the same rules as any client. See `docs/context/testing.md` for the patterns that keep tests repeatable.

**Or run them yourself** (server running, from `test/api_logic_server_behave`):

```

python behave_run.py --outfile=logs/behave.log
python requirements_traceability_report.py run

```

</details>

<details markdown>
<summary>Show the 61 scenarios, each with the rules it ran and its logic log</summary>


&nbsp;
&nbsp;

### Feature: App Integration  

&nbsp;
&nbsp;

#### Scenario: Shipping an Order sends its id to order_shipped ✅ (0.06 s)
&emsp;  Scenario: Shipping an Order sends its id to order_shipped  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    When wes presses ship on the fulfillment task  
&emsp;&emsp;    Then the order_shipped messages for the Order number 1  
&emsp;&emsp;    And the order_shipped message is the Order id only  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping an Order sends its id to order_shipped
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    20. RowEvent SysTaskOrderFulfillment._ship_the_order() name: ship_the_order  
```
**Logic Log** in Scenario: Shipping an Order sends its id to order_shipped (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e848770, at=22:54:27.953, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:27,953 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10f9a2490  session: 0x10e848770  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:27,953 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10f9a2490  session: 0x10e848770  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:27,953 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10f9a2490  session: 0x10e848770  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:27,954 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10f9a2490  session: 0x10e848770  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:27,955 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e848770, at=22:54:27.955, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:27,955 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e848770, at=22:54:27.955, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:27,955 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10f9a2490  session: 0x10e848770  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:27,956 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10f9a2490  session: 0x10e848770  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:27,956 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f9989e0, at=22:54:27.963, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:27,963 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 12, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10ef93a50  session: 0x10f9989e0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:27,963 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 12, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10ef93a50  session: 0x10f9989e0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:27,964 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 12, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10ef93a50  session: 0x10f9989e0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:27,964 - logic_logger - INFO
....Order[12] {Update - Adjusting order: item_count, amount_total} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fa0cd70  session: 0x10f9989e0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,964 - logic_logger - INFO
......Customer[6] {Update - Adjusting customer: balance} id: 6, name: Customer 225427942958, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10f97dad0  session: 0x10f9989e0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,964 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f9989e0, at=22:54:27.966, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:27,966 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f9989e0, at=22:54:27.967, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:27,967 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fa0cd70  session: 0x10f9989e0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,967 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fa0cd70  session: 0x10f9989e0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,967 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f998c00, at=22:54:27.971, user=sam, request=POST /api/Order/12/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:27,971 - logic_logger - INFO
..Order[12] {Update - client} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fa445f0  session: 0x10f998c00  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,972 - logic_logger - INFO
..Order[12] {State order_status: Started --submit--> Ready to Ship} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fa445f0  session: 0x10f998c00  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,972 - logic_logger - INFO
....Item[12] {Update - Cascading order.order_status (,...)} id: 12, order_id: 12, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fa410d0  session: 0x10f998c00  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,973 - logic_logger - INFO
....Item[12] {Prune Formula: amount [['quantity', 'unit_price']]} id: 12, order_id: 12, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fa410d0  session: 0x10f998c00  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,974 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 12 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 12 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 12 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 12 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:27.975218, reason: Order 12 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f998c00, at=22:54:27.975, user=sam, request=POST /api/Order/12/submit)   										 - 2026-12-27 22:54:27,975 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f998c00, at=22:54:27.976, user=sam, request=POST /api/Order/12/submit)   										 - 2026-12-27 22:54:27,976 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fa445f0  session: 0x10f998c00  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,976 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fa445f0  session: 0x10f998c00  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,976 - logic_logger - INFO
....SysTaskOrderFulfillment[3] {AfterFlush Event} id: 3, order_id: 12, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:27.975218, reason: Order 12 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f999d00, at=22:54:27.984, user=wes, request=POST /api/SysTaskOrderFulfillment/3/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:27,984 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[3] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+12 not shown)
..SysTaskOrderFulfillment[3] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[3] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:27.985328  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f999d00, at=22:54:27.985, user=wes, request=POST /api/SysTaskOrderFulfillment/3/claim)   										 - 2026-12-27 22:54:27,985 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999d00, at=22:54:27.985, user=wes, request=POST /api/SysTaskOrderFulfillment/3/claim)   										 - 2026-12-27 22:54:27,985 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:27.985328  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f999e10, at=22:54:27.991, user=wes, request=POST /api/SysTaskOrderFulfillment/3/ship) (sqlalchemy before_flush)			 - 2026-12-27 22:54:27,991 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[3] {State task_status: Claimed --ship--> Shipped} task_status:  [Claimed-->] Shipped  (+12 not shown)
..SysTaskOrderFulfillment[3] {Formula decided_by} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[3] {Formula decided_on} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-27 22:54:27.992220  (+10 not shown)
....Order[12] {Update - shipped by the warehouse} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Ready to Ship, item_count: 1, created_by: sam  row: 0x10fa7e030  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,992 - logic_logger - INFO
....Order[12] {State order_status: Ready to Ship --ship--> Shipped} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fa7e030  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,993 - logic_logger - INFO
....Order[12] {Formula date_shipped} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fa7e030  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,993 - logic_logger - INFO
......Customer[6] {Update - Adjusting customer: balance} id: 6, name: Customer 225427942958, balance:  [180.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fa8a8d0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,993 - logic_logger - INFO
......Item[12] {Update - Cascading order.order_status (,...)} id: 12, order_id: 12, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fa89dd0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,994 - logic_logger - INFO
......Item[12] {Prune Formula: amount [['quantity', 'unit_price']]} id: 12, order_id: 12, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fa89dd0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,994 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999e10, at=22:54:27.994, user=wes, request=POST /api/SysTaskOrderFulfillment/3/ship)   										 - 2026-12-27 22:54:27,994 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999e10, at=22:54:27.995, user=wes, request=POST /api/SysTaskOrderFulfillment/3/ship)   										 - 2026-12-27 22:54:27,995 - logic_logger - INFO
..SysTaskOrderFulfillment[3] {AfterFlush Event} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-27 22:54:27.992220  (+10 not shown)
....Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fa7e030  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,995 - logic_logger - INFO
....Order[12] {publish_kafka_message: topic='order_shipped', key={'id': 12}: saved in sys_outbox, not sent [Note: **Kafka not enabled**]} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fa7e030  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,995 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: behave test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fa7e030  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:27,995 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submitting an Order sends no message ✅ (0.03 s)
&emsp;  Scenario: Submitting an Order sends no message  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    When sam submits the Order  
&emsp;&emsp;    Then the order_shipped messages for the Order number 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submitting an Order sends no message
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
```
**Logic Log** in Scenario: Submitting an Order sends no message (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a690, at=22:54:28.009, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,009 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fa7ca50  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,009 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7ca50  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,009 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7ca50  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,009 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7ca50  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,010 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a690, at=22:54:28.010, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,010 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a690, at=22:54:28.011, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,011 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7ca50  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,011 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7ca50  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,011 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999e10, at=22:54:28.018, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,018 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 13, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10efc5c50  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,018 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 13, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10efc5c50  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,018 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 13, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10efc5c50  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,018 - logic_logger - INFO
....Order[13] {Update - Adjusting order: item_count, amount_total} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae4f50  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,018 - logic_logger - INFO
......Customer[7] {Update - Adjusting customer: balance} id: 7, name: Customer 225428004806, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fae1350  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,019 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999e10, at=22:54:28.020, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,020 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999e10, at=22:54:28.021, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,021 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae4f50  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,021 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae4f50  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,021 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a470, at=22:54:28.025, user=sam, request=POST /api/Order/13/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,025 - logic_logger - INFO
..Order[13] {Update - client} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fae5590  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,025 - logic_logger - INFO
..Order[13] {State order_status: Started --submit--> Ready to Ship} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fae5590  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,026 - logic_logger - INFO
....Item[13] {Update - Cascading order.order_status (,...)} id: 13, order_id: 13, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fae2f50  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,027 - logic_logger - INFO
....Item[13] {Prune Formula: amount [['quantity', 'unit_price']]} id: 13, order_id: 13, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fae2f50  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,027 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 13 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 13 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 13 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 13 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:28.028328, reason: Order 13 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a470, at=22:54:28.028, user=sam, request=POST /api/Order/13/submit)   										 - 2026-12-27 22:54:28,028 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a470, at=22:54:28.029, user=sam, request=POST /api/Order/13/submit)   										 - 2026-12-27 22:54:28,029 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fae5590  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,029 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: behave test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fae5590  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,029 - logic_logger - INFO
....SysTaskOrderFulfillment[4] {AfterFlush Event} id: 4, order_id: 13, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:28.028328, reason: Order 13 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing a shipped Order sends no second message ✅ (0.05 s)
&emsp;  Scenario: Changing a shipped Order sends no second message  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    And wes presses ship on the fulfillment task  
&emsp;&emsp;    When sam sets the Order notes to "delivered to the back door"  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the order_shipped messages for the Order number 1  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing a shipped Order sends no second message
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    20. RowEvent SysTaskOrderFulfillment._ship_the_order() name: ship_the_order  
```
**Logic Log** in Scenario: Changing a shipped Order sends no second message (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a580, at=22:54:28.039, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,039 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fa7d6d0  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,039 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7d6d0  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,039 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7d6d0  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,039 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7d6d0  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,039 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a580, at=22:54:28.040, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,040 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a580, at=22:54:28.040, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,040 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7d6d0  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,040 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7d6d0  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,040 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99aad0, at=22:54:28.045, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,045 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 14, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fa8b150  session: 0x10f99aad0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,045 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 14, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fa8b150  session: 0x10f99aad0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,046 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 14, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fa8b150  session: 0x10f99aad0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,046 - logic_logger - INFO
....Order[14] {Update - Adjusting order: item_count, amount_total} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae4c30  session: 0x10f99aad0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,046 - logic_logger - INFO
......Customer[8] {Update - Adjusting customer: balance} id: 8, name: Customer 225428034834, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fae24d0  session: 0x10f99aad0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,046 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99aad0, at=22:54:28.048, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,048 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99aad0, at=22:54:28.048, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,048 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae4c30  session: 0x10f99aad0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,048 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae4c30  session: 0x10f99aad0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,048 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b130, at=22:54:28.052, user=sam, request=POST /api/Order/14/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,052 - logic_logger - INFO
..Order[14] {Update - client} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fae42d0  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,052 - logic_logger - INFO
..Order[14] {State order_status: Started --submit--> Ready to Ship} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fae42d0  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,052 - logic_logger - INFO
....Item[14] {Update - Cascading order.order_status (,...)} id: 14, order_id: 14, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fae0c50  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,053 - logic_logger - INFO
....Item[14] {Prune Formula: amount [['quantity', 'unit_price']]} id: 14, order_id: 14, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fae0c50  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,053 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 14 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 14 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 14 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 14 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:28.054565, reason: Order 14 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b130, at=22:54:28.054, user=sam, request=POST /api/Order/14/submit)   										 - 2026-12-27 22:54:28,054 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b130, at=22:54:28.055, user=sam, request=POST /api/Order/14/submit)   										 - 2026-12-27 22:54:28,055 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fae42d0  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,055 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fae42d0  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,055 - logic_logger - INFO
....SysTaskOrderFulfillment[5] {AfterFlush Event} id: 5, order_id: 14, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:28.054565, reason: Order 14 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b350, at=22:54:28.061, user=wes, request=POST /api/SysTaskOrderFulfillment/5/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,061 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[5] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+12 not shown)
..SysTaskOrderFulfillment[5] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[5] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:28.061656  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b350, at=22:54:28.061, user=wes, request=POST /api/SysTaskOrderFulfillment/5/claim)   										 - 2026-12-27 22:54:28,061 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b350, at=22:54:28.062, user=wes, request=POST /api/SysTaskOrderFulfillment/5/claim)   										 - 2026-12-27 22:54:28,062 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:28.061656  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b020, at=22:54:28.067, user=wes, request=POST /api/SysTaskOrderFulfillment/5/ship) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,067 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[5] {State task_status: Claimed --ship--> Shipped} task_status:  [Claimed-->] Shipped  (+12 not shown)
..SysTaskOrderFulfillment[5] {Formula decided_by} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[5] {Formula decided_on} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-27 22:54:28.068042  (+10 not shown)
....Order[14] {Update - shipped by the warehouse} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Ready to Ship, item_count: 1, created_by: sam  row: 0x10fae6030  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,068 - logic_logger - INFO
....Order[14] {State order_status: Ready to Ship --ship--> Shipped} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fae6030  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,068 - logic_logger - INFO
....Order[14] {Formula date_shipped} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fae6030  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,068 - logic_logger - INFO
......Customer[8] {Update - Adjusting customer: balance} id: 8, name: Customer 225428034834, balance:  [180.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fb1cfd0  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,068 - logic_logger - INFO
......Item[14] {Update - Cascading order.order_status (,...)} id: 14, order_id: 14, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fb1c050  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,070 - logic_logger - INFO
......Item[14] {Prune Formula: amount [['quantity', 'unit_price']]} id: 14, order_id: 14, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fb1c050  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,070 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b020, at=22:54:28.070, user=wes, request=POST /api/SysTaskOrderFulfillment/5/ship)   										 - 2026-12-27 22:54:28,070 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b020, at=22:54:28.070, user=wes, request=POST /api/SysTaskOrderFulfillment/5/ship)   										 - 2026-12-27 22:54:28,070 - logic_logger - INFO
..SysTaskOrderFulfillment[5] {AfterFlush Event} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-27 22:54:28.068042  (+10 not shown)
....Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fae6030  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,070 - logic_logger - INFO
....Order[14] {publish_kafka_message: topic='order_shipped', key={'id': 14}: saved in sys_outbox, not sent [Note: **Kafka not enabled**]} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fae6030  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,071 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: behave test, customer_id: 8, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fae6030  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,071 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99af10, at=22:54:28.074, user=sam, request=PATCH /api/Order/14/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,074 - logic_logger - INFO
..Order[14] {Update - client} id: 14, notes:  [behave test-->] delivered to the back door, customer_id: 8, CreatedOn: None, date_shipped: 2026-12-27, amount_total: 180.0000000000, order_status: Shipped, item_count: 1, created_by: sam  row: 0x10fae5270  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,074 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99af10, at=22:54:28.075, user=sam, request=PATCH /api/Order/14/)   										 - 2026-12-27 22:54:28,075 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99af10, at=22:54:28.075, user=sam, request=PATCH /api/Order/14/)   										 - 2026-12-27 22:54:28,075 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes:  [behave test-->] delivered to the back door, customer_id: 8, CreatedOn: None, date_shipped: 2026-12-27, amount_total: 180.0000000000, order_status: Shipped, item_count: 1, created_by: sam  row: 0x10fae5270  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,075 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes:  [behave test-->] delivered to the back door, customer_id: 8, CreatedOn: None, date_shipped: 2026-12-27, amount_total: 180.0000000000, order_status: Shipped, item_count: 1, created_by: sam  row: 0x10fae5270  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,075 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Check Credit  

&nbsp;
&nbsp;

#### Scenario: Order within the credit limit is accepted ✅ (0.02 s)
&emsp;  Scenario: Order within the credit limit is accepted  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 1000  
&emsp;&emsp;    When sam places an Order of 5 Widget  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the Item unit_price is 90  
&emsp;&emsp;    And the Item amount is 450  
&emsp;&emsp;    And the Order amount_total is 450  
&emsp;&emsp;    And the Customer balance is 450  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order within the credit limit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order within the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99ae00, at=22:54:28.087, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,087 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fa7d450  session: 0x10f99ae00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,087 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7d450  session: 0x10f99ae00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,087 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7d450  session: 0x10f99ae00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,087 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7d450  session: 0x10f99ae00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,087 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99ae00, at=22:54:28.088, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,088 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99ae00, at=22:54:28.088, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,088 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7d450  session: 0x10f99ae00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,088 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7d450  session: 0x10f99ae00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,088 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b130, at=22:54:28.093, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,093 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 15, product_id: 2, quantity: 5, amount: None, unit_price: None  row: 0x10fae1e50  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,093 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 15, product_id: 2, quantity: 5, amount: None, unit_price: 90.0000000000  row: 0x10fae1e50  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,094 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 15, product_id: 2, quantity: 5, amount: 450.0000000000, unit_price: 90.0000000000  row: 0x10fae1e50  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,094 - logic_logger - INFO
....Order[15] {Update - Adjusting order: item_count, amount_total} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 450.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae4a50  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,094 - logic_logger - INFO
......Customer[9] {Update - Adjusting customer: balance} id: 9, name: Customer 225428083010, balance:  [0E-10-->] 450.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10fa89b50  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,094 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b130, at=22:54:28.096, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,096 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b130, at=22:54:28.096, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,096 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 450.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae4a50  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,096 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: behave test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 450.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae4a50  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,096 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order exactly at the credit limit is accepted ✅ (0.02 s)
&emsp;  Scenario: Order exactly at the credit limit is accepted  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 900  
&emsp;&emsp;    When sam places an Order of 10 Widget  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the Customer balance is 900  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order exactly at the credit limit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order exactly at the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b350, at=22:54:28.111, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,111 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fae6a30  session: 0x10f99b350  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,111 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fae6a30  session: 0x10f99b350  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,111 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fae6a30  session: 0x10f99b350  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,111 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae6a30  session: 0x10f99b350  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,111 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b350, at=22:54:28.112, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,112 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b350, at=22:54:28.112, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,112 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae6a30  session: 0x10f99b350  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,112 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae6a30  session: 0x10f99b350  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,112 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a9c0, at=22:54:28.117, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,117 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 16, product_id: 2, quantity: 10, amount: None, unit_price: None  row: 0x10fae03d0  session: 0x10f99a9c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,117 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 16, product_id: 2, quantity: 10, amount: None, unit_price: 90.0000000000  row: 0x10fae03d0  session: 0x10f99a9c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,118 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 16, product_id: 2, quantity: 10, amount: 900.0000000000, unit_price: 90.0000000000  row: 0x10fae03d0  session: 0x10f99a9c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,118 - logic_logger - INFO
....Order[16] {Update - Adjusting order: item_count, amount_total} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 900.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fb3c190  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,118 - logic_logger - INFO
......Customer[10] {Update - Adjusting customer: balance} id: 10, name: Customer 225428106971, balance:  [0E-10-->] 900.0000000000, credit_limit: 900.0000000000, email: None, email_opt_out: None  row: 0x10fb401d0  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,118 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a9c0, at=22:54:28.120, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,120 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a9c0, at=22:54:28.120, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,120 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 900.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fb3c190  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,120 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: behave test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 900.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fb3c190  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,120 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order over the credit limit is refused ✅ (0.02 s)
&emsp;  Scenario: Order over the credit limit is refused  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 500  
&emsp;&emsp;    And sam places an empty Order  
&emsp;&emsp;    When sam adds 6 Widget to the Order  
&emsp;&emsp;    Then the request is refused with "exceeds credit limit"  
&emsp;&emsp;    And the Customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order over the credit limit is refused
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
    2. Constraint Customer.credit_limit_check  
  Order  
    3. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    6. Derive Order.item_count as Count(Item Where  - None)  
    7. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    9. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order over the credit limit is refused (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b680, at=22:54:28.129, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,129 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fae7c50  session: 0x10f99b680  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,129 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fae7c50  session: 0x10f99b680  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,129 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fae7c50  session: 0x10f99b680  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,129 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae7c50  session: 0x10f99b680  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,130 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b680, at=22:54:28.130, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,130 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b680, at=22:54:28.130, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,130 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae7c50  session: 0x10f99b680  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,130 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae7c50  session: 0x10f99b680  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,130 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a690, at=22:54:28.136, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,136 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 17, product_id: 2, quantity: 6, amount: None, unit_price: None  row: 0x10fb1dbd0  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,136 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 17, product_id: 2, quantity: 6, amount: None, unit_price: 90.0000000000  row: 0x10fb1dbd0  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,136 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 17, product_id: 2, quantity: 6, amount: 540.0000000000, unit_price: 90.0000000000  row: 0x10fb1dbd0  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,136 - logic_logger - INFO
....Order[17] {Update - Adjusting order: item_count, amount_total} id: 17, notes: behave test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 540.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae51d0  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,137 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Customer 225428125617, balance:  [0E-10-->] 540.0000000000, credit_limit: 500.0000000000, email: None, email_opt_out: None  row: 0x10fa8b850  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,137 - logic_logger - INFO
......Customer[11] {Constraint Failure (Customer.credit_limit_check): Customer Customer 225428125617 balance (540.0000000000) exceeds credit limit (500.0000000000)} id: 11, name: Customer 225428125617, balance:  [0E-10-->] 540.0000000000, credit_limit: 500.0000000000, email: None, email_opt_out: None  row: 0x10fa8b850  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,137 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Raising a quantity over the credit limit is refused ✅ (0.02 s)
&emsp;  Scenario: Raising a quantity over the credit limit is refused  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 500  
&emsp;&emsp;    And sam places an Order of 5 Widget  
&emsp;&emsp;    When sam changes the Item quantity to 6  
&emsp;&emsp;    Then the request is refused with "exceeds credit limit"  
&emsp;&emsp;    And the Customer balance is 450  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Raising a quantity over the credit limit is refused
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
    2. Constraint Customer.credit_limit_check  
  Order  
    3. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    6. Derive Order.item_count as Count(Item Where  - None)  
    7. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    9. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Raising a quantity over the credit limit is refused (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99af10, at=22:54:28.147, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,147 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fb3cb90  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,147 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fb3cb90  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,147 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fb3cb90  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,147 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fb3cb90  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,148 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99af10, at=22:54:28.148, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,148 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99af10, at=22:54:28.148, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,149 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fb3cb90  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,149 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fb3cb90  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,149 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99abe0, at=22:54:28.154, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,154 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 18, product_id: 2, quantity: 5, amount: None, unit_price: None  row: 0x10fb1cad0  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,154 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 18, product_id: 2, quantity: 5, amount: None, unit_price: 90.0000000000  row: 0x10fb1cad0  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,154 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 18, product_id: 2, quantity: 5, amount: 450.0000000000, unit_price: 90.0000000000  row: 0x10fb1cad0  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,154 - logic_logger - INFO
....Order[18] {Update - Adjusting order: item_count, amount_total} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 450.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc31db0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,154 - logic_logger - INFO
......Customer[12] {Update - Adjusting customer: balance} id: 12, name: Customer 225428143766, balance:  [0E-10-->] 450.0000000000, credit_limit: 500.0000000000, email: None, email_opt_out: None  row: 0x10fc2b5d0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,155 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99abe0, at=22:54:28.156, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,156 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99abe0, at=22:54:28.156, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,156 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 450.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc31db0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,156 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 450.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc31db0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,156 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b460, at=22:54:28.160, user=sam, request=PATCH /api/Item/17/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,160 - logic_logger - INFO
..Item[17] {Update - client} id: 17, order_id: 18, product_id: 2, quantity:  [5-->] 6, amount: 450.0000000000, unit_price: 90.0000000000  row: 0x10fc2abd0  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,160 - logic_logger - INFO
..Item[17] {Formula amount} id: 17, order_id: 18, product_id: 2, quantity:  [5-->] 6, amount:  [450.0000000000-->] 540.0000000000, unit_price: 90.0000000000  row: 0x10fc2abd0  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,160 - logic_logger - INFO
....Order[18] {Update - Adjusting order: amount_total} id: 18, notes: behave test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [450.0000000000-->] 540.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc32a30  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,161 - logic_logger - INFO
......Customer[12] {Update - Adjusting customer: balance} id: 12, name: Customer 225428143766, balance:  [450.0000000000-->] 540.0000000000, credit_limit: 500.0000000000, email: None, email_opt_out: None  row: 0x10fc2b7d0  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,161 - logic_logger - INFO
......Customer[12] {Constraint Failure (Customer.credit_limit_check): Customer Customer 225428143766 balance (540.0000000000) exceeds credit limit (500.0000000000)} id: 12, name: Customer 225428143766, balance:  [450.0000000000-->] 540.0000000000, credit_limit: 500.0000000000, email: None, email_opt_out: None  row: 0x10fc2b7d0  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,161 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing a quantity adjusts the totals ✅ (0.03 s)
&emsp;  Scenario: Changing a quantity adjusts the totals  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Gadget  
&emsp;&emsp;    When sam changes the Item quantity to 3  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the Item amount is 450  
&emsp;&emsp;    And the Order amount_total is 450  
&emsp;&emsp;    And the Customer balance is 450  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing a quantity adjusts the totals
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Changing a quantity adjusts the totals (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a8b0, at=22:54:28.171, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,171 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fae5090  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,171 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fae5090  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,171 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fae5090  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,171 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae5090  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,172 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a8b0, at=22:54:28.172, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,172 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a8b0, at=22:54:28.172, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,172 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae5090  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,172 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae5090  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,172 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a9c0, at=22:54:28.178, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,178 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 19, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10fc29850  session: 0x10f99a9c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,178 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 19, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10fc29850  session: 0x10f99a9c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,178 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 19, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fc29850  session: 0x10f99a9c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,178 - logic_logger - INFO
....Order[19] {Update - Adjusting order: item_count, amount_total} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc30b90  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,178 - logic_logger - INFO
......Customer[13] {Update - Adjusting customer: balance} id: 13, name: Customer 225428167035, balance:  [0E-10-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fb1ff50  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,179 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a9c0, at=22:54:28.180, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,180 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a9c0, at=22:54:28.180, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,180 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc30b90  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,180 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc30b90  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,181 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b350, at=22:54:28.184, user=sam, request=PATCH /api/Item/18/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,184 - logic_logger - INFO
..Item[18] {Update - client} id: 18, order_id: 19, product_id: 1, quantity:  [2-->] 3, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fb1f650  session: 0x10f99b350  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,184 - logic_logger - INFO
..Item[18] {Formula amount} id: 18, order_id: 19, product_id: 1, quantity:  [2-->] 3, amount:  [300.0000000000-->] 450.0000000000, unit_price: 150.0000000000  row: 0x10fb1f650  session: 0x10f99b350  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,184 - logic_logger - INFO
....Order[19] {Update - Adjusting order: amount_total} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 450.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc31130  session: 0x10f99b350  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,185 - logic_logger - INFO
......Customer[13] {Update - Adjusting customer: balance} id: 13, name: Customer 225428167035, balance:  [300.0000000000-->] 450.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc492d0  session: 0x10f99b350  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,185 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b350, at=22:54:28.186, user=sam, request=PATCH /api/Item/18/)   										 - 2026-12-27 22:54:28,186 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b350, at=22:54:28.187, user=sam, request=PATCH /api/Item/18/)   										 - 2026-12-27 22:54:28,187 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 450.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc31130  session: 0x10f99b350  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,187 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: behave test, customer_id: 13, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 450.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc31130  session: 0x10f99b350  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,187 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting an Item adjusts the totals ✅ (0.04 s)
&emsp;  Scenario: Deleting an Item adjusts the totals  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Gadget  
&emsp;&emsp;    And sam adds 1 Widget to the Order  
&emsp;&emsp;    When sam deletes the Item  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the Order amount_total is 300  
&emsp;&emsp;    And the Customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting an Item adjusts the totals
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Deleting an Item adjusts the totals (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99bac0, at=22:54:28.200, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,200 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fa7fa70  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,200 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7fa70  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,200 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7fa70  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,200 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7fa70  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,202 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99bac0, at=22:54:28.202, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,202 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99bac0, at=22:54:28.203, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,203 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7fa70  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,203 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7fa70  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,203 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999bf0, at=22:54:28.208, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,208 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 20, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10fc48050  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,208 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 20, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10fc48050  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,209 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 20, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fc48050  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,209 - logic_logger - INFO
....Order[20] {Update - Adjusting order: item_count, amount_total} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae7ed0  session: 0x10f999bf0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,209 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Customer 225428196323, balance:  [0E-10-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc297d0  session: 0x10f999bf0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,209 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999bf0, at=22:54:28.211, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,211 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999bf0, at=22:54:28.211, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,211 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae7ed0  session: 0x10f999bf0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,211 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae7ed0  session: 0x10f999bf0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,211 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b570, at=22:54:28.216, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,216 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 20, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10fc486d0  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,216 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 20, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10fc486d0  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,217 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 20, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10fc486d0  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,217 - logic_logger - INFO
....Order[20] {Update - Adjusting order: item_count, amount_total} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, order_status: Started, item_count:  [1-->] 2, created_by: sam  row: 0x10fae7430  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,217 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Customer 225428196323, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc2b3d0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,217 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b570, at=22:54:28.219, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,219 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b570, at=22:54:28.219, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,219 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, order_status: Started, item_count:  [1-->] 2, created_by: sam  row: 0x10fae7430  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,219 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, order_status: Started, item_count:  [1-->] 2, created_by: sam  row: 0x10fae7430  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,219 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b130, at=22:54:28.222, user=sam, request=DELETE /api/Item/20/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,222 - logic_logger - INFO
..Item[20] {Delete - client} id: 20, order_id: 20, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10fc29550  session: 0x10f99b130  ins_upd_dlt: dlt, initial: dlt - 2026-12-27 22:54:28,222 - logic_logger - INFO
....Order[20] {Update - Adjusting order: item_count, amount_total} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, order_status: Started, item_count:  [2-->] 1, created_by: sam  row: 0x10fae67b0  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,223 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Customer 225428196323, balance:  [390.0000000000-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fae3750  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,223 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b130, at=22:54:28.224, user=sam, request=DELETE /api/Item/20/)   										 - 2026-12-27 22:54:28,224 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b130, at=22:54:28.225, user=sam, request=DELETE /api/Item/20/)   										 - 2026-12-27 22:54:28,225 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, order_status: Started, item_count:  [2-->] 1, created_by: sam  row: 0x10fae67b0  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,225 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, order_status: Started, item_count:  [2-->] 1, created_by: sam  row: 0x10fae67b0  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,225 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an Order to another Customer adjusts both balances ✅ (0.05 s)
&emsp;  Scenario: Moving an Order to another Customer adjusts both balances  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And a second new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Gadget  
&emsp;&emsp;    When sam moves the Order to the second Customer  
&emsp;&emsp;    Then the request is accepted  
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
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an Order to another Customer adjusts both balances (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b460, at=22:54:28.239, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,239 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fae7b10  session: 0x10f99b460  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,239 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fae7b10  session: 0x10f99b460  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,239 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fae7b10  session: 0x10f99b460  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,239 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae7b10  session: 0x10f99b460  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,239 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b460, at=22:54:28.239, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,240 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b460, at=22:54:28.240, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,240 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae7b10  session: 0x10f99b460  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,240 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae7b10  session: 0x10f99b460  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,240 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99af10, at=22:54:28.262, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,262 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 21, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10fae1150  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,262 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 21, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10fae1150  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,263 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 21, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fae1150  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,263 - logic_logger - INFO
....Order[21] {Update - Adjusting order: item_count, amount_total} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae45f0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,263 - logic_logger - INFO
......Customer[15] {Update - Adjusting customer: balance} id: 15, name: Customer 225428231715, balance:  [0E-10-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc4ab50  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,263 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99af10, at=22:54:28.265, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,265 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99af10, at=22:54:28.265, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,265 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae45f0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,265 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae45f0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,265 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99acf0, at=22:54:28.269, user=sam, request=PATCH /api/Order/21/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,269 - logic_logger - INFO
..Order[21] {Update - client} id: 21, notes: behave test, customer_id:  [15-->] 16, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fae4d70  session: 0x10f99acf0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,269 - logic_logger - INFO
....Customer[16] {Update - Adjusting customer: balance, balance} id: 16, name: Customer 225428234754, balance:  [0E-10-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc4b0d0  session: 0x10f99acf0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,270 - logic_logger - INFO
....Customer[15] {Update - Adjusting Old customer} id: 15, name: Customer 225428231715, balance:  [300.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc4bb50  session: 0x10f99acf0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,270 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99acf0, at=22:54:28.271, user=sam, request=PATCH /api/Order/21/)   										 - 2026-12-27 22:54:28,271 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99acf0, at=22:54:28.272, user=sam, request=PATCH /api/Order/21/)   										 - 2026-12-27 22:54:28,272 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id:  [15-->] 16, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fae4d70  session: 0x10f99acf0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,272 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: behave test, customer_id:  [15-->] 16, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fae4d70  session: 0x10f99acf0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,272 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an Item to another Order adjusts both Orders ✅ (0.03 s)
&emsp;  Scenario: Moving an Item to another Order adjusts both Orders  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Gadget  
&emsp;&emsp;    When sam moves the Item to a new Order  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the Order amount_total is 0  
&emsp;&emsp;    And the new Order amount_total is 300  
&emsp;&emsp;    And the Customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an Item to another Order adjusts both Orders
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an Item to another Order adjusts both Orders (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b130, at=22:54:28.283, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,283 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fae4410  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,283 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fae4410  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,283 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fae4410  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,283 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae4410  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,284 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b130, at=22:54:28.284, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,284 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b130, at=22:54:28.284, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,284 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae4410  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,284 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae4410  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,284 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b570, at=22:54:28.290, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,290 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 22, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10fc4bc50  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,290 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 22, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10fc4bc50  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,290 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 22, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fc4bc50  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,290 - logic_logger - INFO
....Order[22] {Update - Adjusting order: item_count, amount_total} id: 22, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc32fd0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,290 - logic_logger - INFO
......Customer[17] {Update - Adjusting customer: balance} id: 17, name: Customer 225428279416, balance:  [0E-10-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fa41b50  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,291 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b570, at=22:54:28.292, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,292 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b570, at=22:54:28.292, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,292 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc32fd0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,292 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc32fd0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,292 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999bf0, at=22:54:28.295, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,295 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fae4230  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,295 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fae4230  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,296 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fae4230  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,296 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae4230  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,296 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999bf0, at=22:54:28.296, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,296 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999bf0, at=22:54:28.297, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,297 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae4230  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,297 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae4230  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,297 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b570, at=22:54:28.300, user=sam, request=PATCH /api/Item/22/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,300 - logic_logger - INFO
..Item[22] {Update - client} id: 22, order_id:  [22-->] 23, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fc2a0d0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,300 - logic_logger - INFO
..Item[22] {Prune Formula: amount [['quantity', 'unit_price']]} id: 22, order_id:  [22-->] 23, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fc2a0d0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,300 - logic_logger - INFO
....Order[23] {Update - Adjusting order: item_count, item_count, amount_total, amount_total} id: 23, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae6fd0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,301 - logic_logger - INFO
......Customer[17] {Update - Adjusting customer: balance} id: 17, name: Customer 225428279416, balance:  [300.0000000000-->] 600.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ec5bad0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,301 - logic_logger - INFO
....Order[22] {Update - Adjusting Old order} id: 22, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, order_status: Started, item_count:  [1-->] 0, created_by: sam  row: 0x10fae6490  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,302 - logic_logger - INFO
......Customer[17] {Update - Adjusting customer: balance} id: 17, name: Customer 225428279416, balance:  [600.0000000000-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ec5bad0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,302 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b570, at=22:54:28.304, user=sam, request=PATCH /api/Item/22/)   										 - 2026-12-27 22:54:28,304 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b570, at=22:54:28.304, user=sam, request=PATCH /api/Item/22/)   										 - 2026-12-27 22:54:28,304 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae6fd0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,304 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae6fd0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,304 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, order_status: Started, item_count:  [1-->] 0, created_by: sam  row: 0x10fae6490  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,304 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: behave test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, order_status: Started, item_count:  [1-->] 0, created_by: sam  row: 0x10fae6490  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,304 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing the Product re-copies the price ✅ (0.03 s)
&emsp;  Scenario: Changing the Product re-copies the price  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    When sam changes the Item product to Gadget  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the Item unit_price is 150  
&emsp;&emsp;    And the Item amount is 300  
&emsp;&emsp;    And the Customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing the Product re-copies the price
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Changing the Product re-copies the price (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a580, at=22:54:28.317, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,317 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fa0ff70  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,317 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fa0ff70  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,317 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fa0ff70  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,317 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa0ff70  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,318 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a580, at=22:54:28.318, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,318 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a580, at=22:54:28.318, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,318 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa0ff70  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,318 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa0ff70  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,318 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b460, at=22:54:28.323, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,323 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 24, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fc49dd0  session: 0x10f99b460  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,323 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 24, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fc49dd0  session: 0x10f99b460  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,324 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 24, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fc49dd0  session: 0x10f99b460  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,324 - logic_logger - INFO
....Order[24] {Update - Adjusting order: item_count, amount_total} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc33c50  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,324 - logic_logger - INFO
......Customer[18] {Update - Adjusting customer: balance} id: 18, name: Customer 225428313395, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fa40cd0  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,324 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b460, at=22:54:28.326, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,326 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b460, at=22:54:28.326, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,326 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc33c50  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,326 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc33c50  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,326 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99af10, at=22:54:28.332, user=sam, request=PATCH /api/Item/23/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,332 - logic_logger - INFO
..Item[23] {Update - client} id: 23, order_id: 24, product_id:  [2-->] 1, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10ef0b0d0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,332 - logic_logger - INFO
..Item[23] {copy_rules for role: product - unit_price} id: 23, order_id: 24, product_id:  [2-->] 1, quantity: 2, amount: 180.0000000000, unit_price:  [90.0000000000-->] 150.0000000000  row: 0x10ef0b0d0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,332 - logic_logger - INFO
..Item[23] {Formula amount} id: 23, order_id: 24, product_id:  [2-->] 1, quantity: 2, amount:  [180.0000000000-->] 300.0000000000, unit_price:  [90.0000000000-->] 150.0000000000  row: 0x10ef0b0d0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,333 - logic_logger - INFO
....Order[24] {Update - Adjusting order: amount_total} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [180.0000000000-->] 300.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fae6f30  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,333 - logic_logger - INFO
......Customer[18] {Update - Adjusting customer: balance} id: 18, name: Customer 225428313395, balance:  [180.0000000000-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fa437d0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,333 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99af10, at=22:54:28.334, user=sam, request=PATCH /api/Item/23/)   										 - 2026-12-27 22:54:28,334 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99af10, at=22:54:28.335, user=sam, request=PATCH /api/Item/23/)   										 - 2026-12-27 22:54:28,335 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [180.0000000000-->] 300.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fae6f30  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,335 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: behave test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [180.0000000000-->] 300.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fae6f30  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,335 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing the price directly is refused ✅ (0.02 s)
&emsp;  Scenario: Changing the price directly is refused  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    When sam changes the Item unit_price to 1  
&emsp;&emsp;    Then the request is refused with "unit_price comes from the Product"  
&emsp;&emsp;    And the Item amount is 180  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing the price directly is refused
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
    9. Constraint Item.unit_price_from_product  
```
**Logic Log** in Scenario: Changing the price directly is refused (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a580, at=22:54:28.347, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,347 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fb3ff70  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,347 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fb3ff70  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,347 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fb3ff70  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,347 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fb3ff70  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,348 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a580, at=22:54:28.348, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,348 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a580, at=22:54:28.348, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,348 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fb3ff70  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,348 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fb3ff70  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,348 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b020, at=22:54:28.353, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,354 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 25, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10f97cf50  session: 0x10f99b020  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,354 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 25, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10f97cf50  session: 0x10f99b020  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,354 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 25, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10f97cf50  session: 0x10f99b020  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,354 - logic_logger - INFO
....Order[25] {Update - Adjusting order: item_count, amount_total} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc33110  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,354 - logic_logger - INFO
......Customer[19] {Update - Adjusting customer: balance} id: 19, name: Customer 225428343706, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc290d0  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,354 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b020, at=22:54:28.356, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,356 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b020, at=22:54:28.356, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,356 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc33110  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,356 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc33110  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,356 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999e10, at=22:54:28.360, user=sam, request=PATCH /api/Item/24/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,360 - logic_logger - INFO
..Item[24] {Update - client} id: 24, order_id: 25, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price:  [90.0000000000-->] 1  row: 0x10fa42b50  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,360 - logic_logger - INFO
..Item[24] {Formula amount} id: 24, order_id: 25, product_id: 2, quantity: 2, amount:  [180.0000000000-->] 2, unit_price:  [90.0000000000-->] 1  row: 0x10fa42b50  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,360 - logic_logger - INFO
....Order[25] {Update - Adjusting order: amount_total} id: 25, notes: behave test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [180.0000000000-->] 2.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc30ff0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,360 - logic_logger - INFO
......Customer[19] {Update - Adjusting customer: balance} id: 19, name: Customer 225428343706, balance:  [180.0000000000-->] 2.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc2b750  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,360 - logic_logger - INFO
..Item[24] {Constraint Failure (Item.unit_price_from_product): Item unit_price comes from the Product: it cannot be changed directly} id: 24, order_id: 25, product_id: 2, quantity: 2, amount:  [180.0000000000-->] 2, unit_price:  [90.0000000000-->] 1  row: 0x10fa42b50  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,362 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Shipping an Order takes it out of the balance ✅ (0.04 s)
&emsp;  Scenario: Shipping an Order takes it out of the balance  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    When wes presses ship on the fulfillment task  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the Customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping an Order takes it out of the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    20. RowEvent SysTaskOrderFulfillment._ship_the_order() name: ship_the_order  
```
**Logic Log** in Scenario: Shipping an Order takes it out of the balance (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b130, at=22:54:28.371, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,371 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fa7caf0  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,371 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7caf0  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,371 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7caf0  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,371 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7caf0  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,372 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b130, at=22:54:28.372, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,372 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b130, at=22:54:28.372, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,372 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7caf0  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,372 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7caf0  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,372 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a8b0, at=22:54:28.377, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,377 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 26, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ec5b350  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,377 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 26, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ec5b350  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,378 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 26, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ec5b350  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,378 - logic_logger - INFO
....Order[26] {Update - Adjusting order: item_count, amount_total} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae45f0  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,378 - logic_logger - INFO
......Customer[20] {Update - Adjusting customer: balance} id: 20, name: Customer 225428367139, balance:  [0E-10-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc480d0  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,378 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a8b0, at=22:54:28.380, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,380 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a8b0, at=22:54:28.380, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,380 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae45f0  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,380 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fae45f0  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,380 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b020, at=22:54:28.384, user=sam, request=POST /api/Order/26/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,384 - logic_logger - INFO
..Order[26] {Update - client} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc31bd0  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,384 - logic_logger - INFO
..Order[26] {State order_status: Started --submit--> Ready to Ship} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc31bd0  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,384 - logic_logger - INFO
....Item[25] {Update - Cascading order.order_status (,...)} id: 25, order_id: 26, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fae3e50  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,385 - logic_logger - INFO
....Item[25] {Prune Formula: amount [['quantity', 'unit_price']]} id: 25, order_id: 26, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fae3e50  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,385 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 26 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 26 is ready to ship, created_amount_total: 300.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 26 is ready to ship, created_amount_total: 300.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 26 is ready to ship, created_amount_total: 300.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:28.386670, reason: Order 26 is ready to ship, created_amount_total: 300.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b020, at=22:54:28.386, user=sam, request=POST /api/Order/26/submit)   										 - 2026-12-27 22:54:28,386 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b020, at=22:54:28.387, user=sam, request=POST /api/Order/26/submit)   										 - 2026-12-27 22:54:28,387 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc31bd0  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,387 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc31bd0  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,387 - logic_logger - INFO
....SysTaskOrderFulfillment[6] {AfterFlush Event} id: 6, order_id: 26, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:28.386670, reason: Order 26 is ready to ship, created_amount_total: 300.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a580, at=22:54:28.393, user=wes, request=POST /api/SysTaskOrderFulfillment/6/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,393 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[6] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+12 not shown)
..SysTaskOrderFulfillment[6] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[6] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:28.394028  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a580, at=22:54:28.394, user=wes, request=POST /api/SysTaskOrderFulfillment/6/claim)   										 - 2026-12-27 22:54:28,394 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a580, at=22:54:28.394, user=wes, request=POST /api/SysTaskOrderFulfillment/6/claim)   										 - 2026-12-27 22:54:28,394 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:28.394028  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b570, at=22:54:28.399, user=wes, request=POST /api/SysTaskOrderFulfillment/6/ship) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,399 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[6] {State task_status: Claimed --ship--> Shipped} task_status:  [Claimed-->] Shipped  (+12 not shown)
..SysTaskOrderFulfillment[6] {Formula decided_by} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[6] {Formula decided_on} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-27 22:54:28.400238  (+10 not shown)
....Order[26] {Update - shipped by the warehouse} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Ready to Ship, item_count: 1, created_by: sam  row: 0x10fb3fe30  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,400 - logic_logger - INFO
....Order[26] {State order_status: Ready to Ship --ship--> Shipped} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fb3fe30  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,400 - logic_logger - INFO
....Order[26] {Formula date_shipped} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fb3fe30  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,400 - logic_logger - INFO
......Customer[20] {Update - Adjusting customer: balance} id: 20, name: Customer 225428367139, balance:  [300.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc49850  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,401 - logic_logger - INFO
......Item[25] {Update - Cascading order.order_status (,...)} id: 25, order_id: 26, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fc49ed0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,402 - logic_logger - INFO
......Item[25] {Prune Formula: amount [['quantity', 'unit_price']]} id: 25, order_id: 26, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fc49ed0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,402 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b570, at=22:54:28.402, user=wes, request=POST /api/SysTaskOrderFulfillment/6/ship)   										 - 2026-12-27 22:54:28,402 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b570, at=22:54:28.403, user=wes, request=POST /api/SysTaskOrderFulfillment/6/ship)   										 - 2026-12-27 22:54:28,403 - logic_logger - INFO
..SysTaskOrderFulfillment[6] {AfterFlush Event} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-27 22:54:28.400238  (+10 not shown)
....Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fb3fe30  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,403 - logic_logger - INFO
....Order[26] {publish_kafka_message: topic='order_shipped', key={'id': 26}: saved in sys_outbox, not sent [Note: **Kafka not enabled**]} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fb3fe30  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,403 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: behave test, customer_id: 20, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 300.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fb3fe30  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,403 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancelling an Order takes it out of the balance ✅ (0.03 s)
&emsp;  Scenario: Cancelling an Order takes it out of the balance  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Gadget  
&emsp;&emsp;    When sam presses cancel on the Order  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the Order status is "Cancelled"  
&emsp;&emsp;    And the Customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Cancelling an Order takes it out of the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Cancelling an Order takes it out of the balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b130, at=22:54:28.412, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,412 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fa7d630  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,412 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7d630  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,412 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7d630  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,412 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7d630  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,412 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b130, at=22:54:28.413, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,413 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b130, at=22:54:28.413, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,413 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7d630  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,413 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7d630  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,413 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b460, at=22:54:28.418, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,418 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 27, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10fc4aed0  session: 0x10f99b460  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,418 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 27, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10fc4aed0  session: 0x10f99b460  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,419 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 27, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fc4aed0  session: 0x10f99b460  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,419 - logic_logger - INFO
....Order[27] {Update - Adjusting order: item_count, amount_total} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc302d0  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,419 - logic_logger - INFO
......Customer[21] {Update - Adjusting customer: balance} id: 21, name: Customer 225428408010, balance:  [0E-10-->] 300.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc2bed0  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,419 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b460, at=22:54:28.421, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,421 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b460, at=22:54:28.421, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,421 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc302d0  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,421 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc302d0  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,421 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b680, at=22:54:28.425, user=sam, request=POST /api/Order/27/cancel) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,425 - logic_logger - INFO
..Order[27] {Update - client} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10eb5f610  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,425 - logic_logger - INFO
..Order[27] {State order_status: Started --cancel--> Cancelled} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Cancelled, item_count: 1, created_by: sam  row: 0x10eb5f610  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,425 - logic_logger - INFO
....Customer[21] {Update - Adjusting customer: balance} id: 21, name: Customer 225428408010, balance:  [300.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc495d0  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,425 - logic_logger - INFO
....Item[26] {Update - Cascading order.order_status (,...)} id: 26, order_id: 27, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fc48250  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,427 - logic_logger - INFO
....Item[26] {Prune Formula: amount [['quantity', 'unit_price']]} id: 26, order_id: 27, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10fc48250  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,427 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b680, at=22:54:28.427, user=sam, request=POST /api/Order/27/cancel)   										 - 2026-12-27 22:54:28,427 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b680, at=22:54:28.428, user=sam, request=POST /api/Order/27/cancel)   										 - 2026-12-27 22:54:28,428 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Cancelled, item_count: 1, created_by: sam  row: 0x10eb5f610  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,428 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: behave test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, order_status:  [Started-->] Cancelled, item_count: 1, created_by: sam  row: 0x10eb5f610  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,428 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Order Approval  

&nbsp;
&nbsp;

#### Scenario: Submit over the threshold goes for approval ✅ (0.04 s)
&emsp;  Scenario: Submit over the threshold goes for approval  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    When sam submits the Order  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the Order status is "Awaiting Approval"  
&emsp;&emsp;    And the approval task is "Queued" for role "sales_manager"  
&emsp;&emsp;    And the approval task respond_by is 2 days from now  
&emsp;&emsp;    And the approval task created_by is "sam"  
&emsp;&emsp;    And the Order has no fulfillment task  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submit over the threshold goes for approval
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    16. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    20. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    21. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
```
**Logic Log** in Scenario: Submit over the threshold goes for approval (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99bac0, at=22:54:28.439, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,439 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10f97bf70  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,439 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10f97bf70  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,439 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10f97bf70  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,439 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10f97bf70  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,439 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99bac0, at=22:54:28.440, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,440 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99bac0, at=22:54:28.440, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,440 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10f97bf70  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,440 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10f97bf70  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,440 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999e10, at=22:54:28.445, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,445 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 28, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fae3e50  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,445 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 28, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fae3e50  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,446 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 28, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fae3e50  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,446 - logic_logger - INFO
....Order[28] {Update - Adjusting order: item_count, amount_total} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc31f90  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,446 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Customer 225428435054, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fa409d0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,446 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999e10, at=22:54:28.448, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,448 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999e10, at=22:54:28.448, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,448 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc31f90  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,448 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc31f90  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,448 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b020, at=22:54:28.452, user=sam, request=POST /api/Order/28/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,452 - logic_logger - INFO
..Order[28] {Update - client} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc33c50  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,452 - logic_logger - INFO
..Order[28] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc33c50  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,452 - logic_logger - INFO
....Item[27] {Update - Cascading order.order_status (,...)} id: 27, order_id: 28, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc28450  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,453 - logic_logger - INFO
....Item[27] {Prune Formula: amount [['quantity', 'unit_price']]} id: 27, order_id: 28, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc28450  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,453 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 28 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 28 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 28 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.455065, reason: Order 28 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.455065, created_by: sam, reason: Order 28 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.455065, created_by: sam, created_on: 2026-12-27 22:54:28.455265, reason: Order 28 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b020, at=22:54:28.455, user=sam, request=POST /api/Order/28/submit)   										 - 2026-12-27 22:54:28,455 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b020, at=22:54:28.456, user=sam, request=POST /api/Order/28/submit)   										 - 2026-12-27 22:54:28,456 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc33c50  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,456 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: behave test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc33c50  session: 0x10f99b020  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,456 - logic_logger - INFO
....SysTaskOrderApproval[4] {AfterFlush Event} id: 4, order_id: 28, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.455065, created_by: sam, created_on: 2026-12-27 22:54:28.455265, reason: Order 28 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Approve lets it ship ✅ (0.06 s)
&emsp;  Scenario: Approve lets it ship  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And joe presses claim on the approval task  
&emsp;&emsp;    When joe presses approve on the approval task  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the approval task is "Approved" for role "sales_manager"  
&emsp;&emsp;    And the approval task decided_by is "joe"  
&emsp;&emsp;    And the Order status is "Ready to Ship"  
&emsp;&emsp;    And the fulfillment task is "Queued" for role "warehouse"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Approve lets it ship
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
    9. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    12. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    17. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    18. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    20. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    21. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    22. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    23. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    24. RowEvent SysTaskOrderApproval._decide_the_order() name: decide_the_order  
  SysTaskOrderFulfillment  
    25. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    26. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    27. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    28. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    29. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    30. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    31. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    32. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: Approve lets it ship (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b570, at=22:54:28.482, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,482 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fae6210  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,482 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fae6210  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,482 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fae6210  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,482 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae6210  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,483 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b570, at=22:54:28.483, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,483 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b570, at=22:54:28.483, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,483 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae6210  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,483 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae6210  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,483 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a8b0, at=22:54:28.488, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,488 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 29, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fc298d0  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,488 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 29, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fc298d0  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,489 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 29, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc298d0  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,489 - logic_logger - INFO
....Order[29] {Update - Adjusting order: item_count, amount_total} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc5e990  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,489 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Customer 225428478573, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fb1dcd0  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,489 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a8b0, at=22:54:28.491, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,491 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a8b0, at=22:54:28.491, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,491 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc5e990  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,491 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc5e990  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,491 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99abe0, at=22:54:28.495, user=sam, request=POST /api/Order/29/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,495 - logic_logger - INFO
..Order[29] {Update - client} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc5efd0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,495 - logic_logger - INFO
..Order[29] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5efd0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,495 - logic_logger - INFO
....Item[28] {Update - Cascading order.order_status (,...)} id: 28, order_id: 29, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1dd50  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,496 - logic_logger - INFO
....Item[28] {Prune Formula: amount [['quantity', 'unit_price']]} id: 28, order_id: 29, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1dd50  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,496 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 29 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 29 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 29 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.497544, reason: Order 29 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.497544, created_by: sam, reason: Order 29 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.497544, created_by: sam, created_on: 2026-12-27 22:54:28.497721, reason: Order 29 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99abe0, at=22:54:28.498, user=sam, request=POST /api/Order/29/submit)   										 - 2026-12-27 22:54:28,498 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99abe0, at=22:54:28.498, user=sam, request=POST /api/Order/29/submit)   										 - 2026-12-27 22:54:28,498 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5efd0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,498 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5efd0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,498 - logic_logger - INFO
....SysTaskOrderApproval[5] {AfterFlush Event} id: 5, order_id: 29, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.497544, created_by: sam, created_on: 2026-12-27 22:54:28.497721, reason: Order 29 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b130, at=22:54:28.505, user=joe, request=POST /api/SysTaskOrderApproval/5/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,505 - logic_logger - INFO
..SysTaskOrderApproval[5] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[5] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[5] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[5] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.506362  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b130, at=22:54:28.507, user=joe, request=POST /api/SysTaskOrderApproval/5/claim)   										 - 2026-12-27 22:54:28,507 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b130, at=22:54:28.507, user=joe, request=POST /api/SysTaskOrderApproval/5/claim)   										 - 2026-12-27 22:54:28,507 - logic_logger - INFO
..SysTaskOrderApproval[5] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.506362  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99bac0, at=22:54:28.512, user=joe, request=POST /api/SysTaskOrderApproval/5/approve) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,512 - logic_logger - INFO
..SysTaskOrderApproval[5] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[5] {State task_status: Claimed --approve--> Approved} task_status:  [Claimed-->] Approved  (+15 not shown)
..SysTaskOrderApproval[5] {Formula decided_by} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[5] {Formula decided_on} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-27 22:54:28.513386  (+13 not shown)
..SysTaskOrderApproval[5] {Formula decided_amount_total} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-27 22:54:28.513386, decided_amount_total:  [None-->] 1200.0000000000  (+12 not shown)
....Order[29] {Update - approve by joe} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5d8b0  session: 0x10f99bac0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,513 - logic_logger - INFO
....Order[29] {State order_status: Awaiting Approval --approve--> Ready to Ship} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc5d8b0  session: 0x10f99bac0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,514 - logic_logger - INFO
......Item[28] {Update - Cascading order.order_status (,...)} id: 28, order_id: 29, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc29f50  session: 0x10f99bac0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,515 - logic_logger - INFO
......Item[28] {Prune Formula: amount [['quantity', 'unit_price']]} id: 28, order_id: 29, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc29f50  session: 0x10f99bac0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,515 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
......SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 29 is ready to ship  (+11 not shown)
......SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 29 is ready to ship, created_amount_total: 1200.0000000000  (+10 not shown)
......SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 29 is ready to ship, created_amount_total: 1200.0000000000  (+9 not shown)
......SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: joe, reason: Order 29 is ready to ship, created_amount_total: 1200.0000000000  (+8 not shown)
......SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: joe, created_on: 2026-12-27 22:54:28.516261, reason: Order 29 is ready to ship, created_amount_total: 1200.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99bac0, at=22:54:28.516, user=joe, request=POST /api/SysTaskOrderApproval/5/approve)   										 - 2026-12-27 22:54:28,516 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99bac0, at=22:54:28.517, user=joe, request=POST /api/SysTaskOrderApproval/5/approve)   										 - 2026-12-27 22:54:28,517 - logic_logger - INFO
..SysTaskOrderApproval[5] {AfterFlush Event} task_status:  [Claimed-->] Approved, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-27 22:54:28.513386, decided_amount_total:  [None-->] 1200.0000000000  (+12 not shown)
....Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc5d8b0  session: 0x10f99bac0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,517 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: behave test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc5d8b0  session: 0x10f99bac0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,517 - logic_logger - INFO
......SysTaskOrderFulfillment[7] {AfterFlush Event} id: 7, order_id: 29, task_status: Queued, assigned_role: warehouse, created_by: joe, created_on: 2026-12-27 22:54:28.516261, reason: Order 29 is ready to ship, created_amount_total: 1200.0000000000  (+5 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Reject without a reason is refused ✅ (0.04 s)
&emsp;  Scenario: Reject without a reason is refused  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And joe presses claim on the approval task  
&emsp;&emsp;    When joe presses reject on the approval task  
&emsp;&emsp;    Then the request is refused with "Reject requires a reason"  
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
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    16. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    20. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    21. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    23. Required SysTaskOrderApproval.reject_needs_reason decision_comment  
    24. RowEvent SysTaskOrderApproval._decide_the_order() name: decide_the_order  
```
**Logic Log** in Scenario: Reject without a reason is refused (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99abe0, at=22:54:28.540, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,540 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc325d0  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,540 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc325d0  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,540 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc325d0  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,540 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc325d0  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,541 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99abe0, at=22:54:28.541, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,541 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99abe0, at=22:54:28.541, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,541 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc325d0  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,541 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc325d0  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,542 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999e10, at=22:54:28.547, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,547 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 30, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fc973d0  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,547 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 30, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fc973d0  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,547 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 30, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc973d0  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,548 - logic_logger - INFO
....Order[30] {Update - Adjusting order: item_count, amount_total} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9c7d0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,548 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: Customer 225428536478, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fb1c7d0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,548 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999e10, at=22:54:28.549, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,549 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999e10, at=22:54:28.550, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,550 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9c7d0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,550 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9c7d0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,550 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b240, at=22:54:28.553, user=sam, request=POST /api/Order/30/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,553 - logic_logger - INFO
..Order[30] {Update - client} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc9d090  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,553 - logic_logger - INFO
..Order[30] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc9d090  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,554 - logic_logger - INFO
....Item[29] {Update - Cascading order.order_status (,...)} id: 29, order_id: 30, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc484d0  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,555 - logic_logger - INFO
....Item[29] {Prune Formula: amount [['quantity', 'unit_price']]} id: 29, order_id: 30, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc484d0  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,555 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 30 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 30 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 30 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.556301, reason: Order 30 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.556301, created_by: sam, reason: Order 30 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.556301, created_by: sam, created_on: 2026-12-27 22:54:28.556476, reason: Order 30 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b240, at=22:54:28.556, user=sam, request=POST /api/Order/30/submit)   										 - 2026-12-27 22:54:28,556 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b240, at=22:54:28.557, user=sam, request=POST /api/Order/30/submit)   										 - 2026-12-27 22:54:28,557 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc9d090  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,557 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc9d090  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,557 - logic_logger - INFO
....SysTaskOrderApproval[6] {AfterFlush Event} id: 6, order_id: 30, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.556301, created_by: sam, created_on: 2026-12-27 22:54:28.556476, reason: Order 30 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f999f20, at=22:54:28.563, user=joe, request=POST /api/SysTaskOrderApproval/6/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,563 - logic_logger - INFO
..SysTaskOrderApproval[6] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[6] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[6] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[6] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.564431  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f999f20, at=22:54:28.564, user=joe, request=POST /api/SysTaskOrderApproval/6/claim)   										 - 2026-12-27 22:54:28,564 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999f20, at=22:54:28.565, user=joe, request=POST /api/SysTaskOrderApproval/6/claim)   										 - 2026-12-27 22:54:28,565 - logic_logger - INFO
..SysTaskOrderApproval[6] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.564431  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a690, at=22:54:28.570, user=joe, request=POST /api/SysTaskOrderApproval/6/reject) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,570 - logic_logger - INFO
..SysTaskOrderApproval[6] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[6] {State task_status: Claimed --reject--> Rejected} task_status:  [Claimed-->] Rejected  (+15 not shown)
..SysTaskOrderApproval[6] {Formula decided_by} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[6] {Formula decided_on} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-27 22:54:28.571255  (+13 not shown)
..SysTaskOrderApproval[6] {Formula decided_amount_total} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-27 22:54:28.571255, decided_amount_total:  [None-->] 1200.0000000000  (+12 not shown)
..SysTaskOrderApproval[6] {Required Failure (collected) (SysTaskOrderApproval.reject_needs_reason): Reject requires a reason (decision_comment)} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-27 22:54:28.571255, decided_amount_total:  [None-->] 1200.0000000000  (+12 not shown)
....Order[30] {Update - reject by joe} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5e850  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,571 - logic_logger - INFO
....Order[30] {State order_status: Awaiting Approval --reject--> Cancelled} id: 30, notes: behave test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1, created_by: sam  row: 0x10fc5e850  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,572 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: Customer 225428536478, balance:  [1200.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fae0f50  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,572 - logic_logger - INFO
......Item[29] {Update - Cascading order.order_status (,...)} id: 29, order_id: 30, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10ec5a350  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,573 - logic_logger - INFO
......Item[29] {Prune Formula: amount [['quantity', 'unit_price']]} id: 29, order_id: 30, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10ec5a350  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,573 - logic_logger - INFO
..SysTaskOrderApproval[6] {Constraint Failures (collected): 1} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-27 22:54:28.571255, decided_amount_total:  [None-->] 1200.0000000000  (+12 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Reject with a reason cancels the Order ✅ (0.06 s)
&emsp;  Scenario: Reject with a reason cancels the Order  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And joe presses claim on the approval task  
&emsp;&emsp;    And joe sets the approval task decision_comment to "too large for a new customer"  
&emsp;&emsp;    When joe presses reject on the approval task  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the approval task is "Rejected" for role "sales_manager"  
&emsp;&emsp;    And the Order status is "Cancelled"  
&emsp;&emsp;    And the Customer balance is 0  
&emsp;&emsp;    And the Order has no fulfillment task  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Reject with a reason cancels the Order
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    16. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    20. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    21. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    23. RowEvent SysTaskOrderApproval._decide_the_order() name: decide_the_order  
```
**Logic Log** in Scenario: Reject with a reason cancels the Order (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a8b0, at=22:54:28.583, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,583 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc5f570  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,583 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f570  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,583 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f570  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,583 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f570  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,584 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a8b0, at=22:54:28.584, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,584 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a8b0, at=22:54:28.584, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,584 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f570  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,584 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f570  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,584 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999e10, at=22:54:28.590, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,590 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 31, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fa404d0  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,590 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 31, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fa404d0  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,590 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 31, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fa404d0  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,590 - logic_logger - INFO
....Order[31] {Update - Adjusting order: item_count, amount_total} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc5d950  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,590 - logic_logger - INFO
......Customer[25] {Update - Adjusting customer: balance} id: 25, name: Customer 225428579193, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc282d0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,591 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999e10, at=22:54:28.592, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,592 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999e10, at=22:54:28.593, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,593 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc5d950  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,593 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc5d950  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,593 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a250, at=22:54:28.596, user=sam, request=POST /api/Order/31/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,596 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc5fc50  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,596 - logic_logger - INFO
..Order[31] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5fc50  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,597 - logic_logger - INFO
....Item[30] {Update - Cascading order.order_status (,...)} id: 30, order_id: 31, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc976d0  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,598 - logic_logger - INFO
....Item[30] {Prune Formula: amount [['quantity', 'unit_price']]} id: 30, order_id: 31, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc976d0  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,598 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 31 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 31 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 31 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.599093, reason: Order 31 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.599093, created_by: sam, reason: Order 31 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.599093, created_by: sam, created_on: 2026-12-27 22:54:28.599273, reason: Order 31 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a250, at=22:54:28.599, user=sam, request=POST /api/Order/31/submit)   										 - 2026-12-27 22:54:28,599 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a250, at=22:54:28.600, user=sam, request=POST /api/Order/31/submit)   										 - 2026-12-27 22:54:28,600 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5fc50  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,600 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5fc50  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,600 - logic_logger - INFO
....SysTaskOrderApproval[7] {AfterFlush Event} id: 7, order_id: 31, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.599093, created_by: sam, created_on: 2026-12-27 22:54:28.599273, reason: Order 31 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a030, at=22:54:28.605, user=joe, request=POST /api/SysTaskOrderApproval/7/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,606 - logic_logger - INFO
..SysTaskOrderApproval[7] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[7] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[7] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[7] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.606556  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a030, at=22:54:28.607, user=joe, request=POST /api/SysTaskOrderApproval/7/claim)   										 - 2026-12-27 22:54:28,607 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a030, at=22:54:28.607, user=joe, request=POST /api/SysTaskOrderApproval/7/claim)   										 - 2026-12-27 22:54:28,607 - logic_logger - INFO
..SysTaskOrderApproval[7] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.606556  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f999f20, at=22:54:28.613, user=joe, request=PATCH /api/SysTaskOrderApproval/7/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,613 - logic_logger - INFO
..SysTaskOrderApproval[7] {Update - client} decision_comment:  [None-->] too large for a new customer  (+15 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f999f20, at=22:54:28.613, user=joe, request=PATCH /api/SysTaskOrderApproval/7/)   										 - 2026-12-27 22:54:28,613 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999f20, at=22:54:28.613, user=joe, request=PATCH /api/SysTaskOrderApproval/7/)   										 - 2026-12-27 22:54:28,613 - logic_logger - INFO
..SysTaskOrderApproval[7] {AfterFlush Event} decision_comment:  [None-->] too large for a new customer  (+15 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a690, at=22:54:28.621, user=joe, request=POST /api/SysTaskOrderApproval/7/reject) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,621 - logic_logger - INFO
..SysTaskOrderApproval[7] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[7] {State task_status: Claimed --reject--> Rejected} task_status:  [Claimed-->] Rejected  (+15 not shown)
..SysTaskOrderApproval[7] {Formula decided_by} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[7] {Formula decided_on} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-27 22:54:28.621645  (+13 not shown)
..SysTaskOrderApproval[7] {Formula decided_amount_total} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-27 22:54:28.621645, decided_amount_total:  [None-->] 1200.0000000000  (+12 not shown)
....Order[31] {Update - reject by joe} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc33e30  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,622 - logic_logger - INFO
....Order[31] {State order_status: Awaiting Approval --reject--> Cancelled} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1, created_by: sam  row: 0x10fc33e30  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,622 - logic_logger - INFO
......Customer[25] {Update - Adjusting customer: balance} id: 25, name: Customer 225428579193, balance:  [1200.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fae16d0  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,622 - logic_logger - INFO
......Item[30] {Update - Cascading order.order_status (,...)} id: 30, order_id: 31, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc4bdd0  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,623 - logic_logger - INFO
......Item[30] {Prune Formula: amount [['quantity', 'unit_price']]} id: 30, order_id: 31, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc4bdd0  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,624 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a690, at=22:54:28.624, user=joe, request=POST /api/SysTaskOrderApproval/7/reject)   										 - 2026-12-27 22:54:28,624 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a690, at=22:54:28.624, user=joe, request=POST /api/SysTaskOrderApproval/7/reject)   										 - 2026-12-27 22:54:28,624 - logic_logger - INFO
..SysTaskOrderApproval[7] {AfterFlush Event} task_status:  [Claimed-->] Rejected, decided_by:  [None-->] joe, decided_on:  [None-->] 2026-12-27 22:54:28.621645, decided_amount_total:  [None-->] 1200.0000000000  (+12 not shown)
....Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1, created_by: sam  row: 0x10fc33e30  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,624 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: behave test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1, created_by: sam  row: 0x10fc33e30  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,624 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A late approval is escalated to the sales director ✅ (0.08 s)
&emsp;  Scenario: A late approval is escalated to the sales director  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And joe presses claim on the approval task  
&emsp;&emsp;    When the approval deadline passes  
&emsp;&emsp;    Then the approval task is "Queued" for role "sales_director"  
&emsp;&emsp;    And the approval task claimed_by is "None"  
&emsp;&emsp;    And the approval task respond_by is 2 days from now  
&emsp;&emsp;    And the timer cannot escalate the approval task again  
&emsp;&emsp;    And joe cannot claim the approval task  
&emsp;&emsp;    And pat presses claim on the approval task  
&emsp;&emsp;    And pat presses approve on the approval task  
&emsp;&emsp;    And the Order status is "Ready to Ship"  

<details markdown>
<summary>Rules exercised and logic log (7 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A late approval is escalated to the sales director
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
    9. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    12. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    17. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    18. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    20. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    21. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    22. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    23. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    24. Constraint SysTaskOrderApproval.claim_by_team  
    25. RowEvent SysTaskOrderApproval._decide_the_order() name: decide_the_order  
  SysTaskOrderFulfillment  
    26. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    27. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    28. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    29. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    30. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    31. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    32. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    33. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
```
**Logic Log** in Scenario: A late approval is escalated to the sales director (7 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:28.642, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,642 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc30550  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,642 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc30550  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,642 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc30550  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,642 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc30550  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,643 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a7a0, at=22:54:28.643, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,643 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a7a0, at=22:54:28.643, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,643 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc30550  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,643 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc30550  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,643 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99bac0, at=22:54:28.648, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,648 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 32, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fc96fd0  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,648 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 32, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fc96fd0  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,649 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 32, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc96fd0  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,649 - logic_logger - INFO
....Order[32] {Update - Adjusting order: item_count, amount_total} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc5f890  session: 0x10f99bac0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,649 - logic_logger - INFO
......Customer[26] {Update - Adjusting customer: balance} id: 26, name: Customer 225428638089, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc2b450  session: 0x10f99bac0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,649 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99bac0, at=22:54:28.651, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,651 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99bac0, at=22:54:28.651, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,651 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc5f890  session: 0x10f99bac0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,651 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc5f890  session: 0x10f99bac0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,651 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99abe0, at=22:54:28.655, user=sam, request=POST /api/Order/32/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,655 - logic_logger - INFO
..Order[32] {Update - client} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc5d810  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,655 - logic_logger - INFO
..Order[32] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5d810  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,655 - logic_logger - INFO
....Item[31] {Update - Cascading order.order_status (,...)} id: 31, order_id: 32, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fa426d0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,656 - logic_logger - INFO
....Item[31] {Prune Formula: amount [['quantity', 'unit_price']]} id: 31, order_id: 32, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fa426d0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,657 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 32 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 32 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 32 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.657963, reason: Order 32 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.657963, created_by: sam, reason: Order 32 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.657963, created_by: sam, created_on: 2026-12-27 22:54:28.658145, reason: Order 32 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99abe0, at=22:54:28.658, user=sam, request=POST /api/Order/32/submit)   										 - 2026-12-27 22:54:28,658 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99abe0, at=22:54:28.658, user=sam, request=POST /api/Order/32/submit)   										 - 2026-12-27 22:54:28,658 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5d810  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,658 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5d810  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,659 - logic_logger - INFO
....SysTaskOrderApproval[8] {AfterFlush Event} id: 8, order_id: 32, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.657963, created_by: sam, created_on: 2026-12-27 22:54:28.658145, reason: Order 32 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b460, at=22:54:28.665, user=joe, request=POST /api/SysTaskOrderApproval/8/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,665 - logic_logger - INFO
..SysTaskOrderApproval[8] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[8] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[8] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[8] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.665737  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b460, at=22:54:28.666, user=joe, request=POST /api/SysTaskOrderApproval/8/claim)   										 - 2026-12-27 22:54:28,666 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b460, at=22:54:28.666, user=joe, request=POST /api/SysTaskOrderApproval/8/claim)   										 - 2026-12-27 22:54:28,666 - logic_logger - INFO
..SysTaskOrderApproval[8] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.665737  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b570, at=22:54:28.674, user=timer, run=approval_escalation@2026-12-27T22:54:28) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,674 - logic_logger - INFO
..SysTaskOrderApproval[8] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[8] {State task_status: Claimed --escalate--> Queued} task_status:  [Claimed-->] Queued  (+15 not shown)
..SysTaskOrderApproval[8] {Formula assigned_role} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director  (+14 not shown)
..SysTaskOrderApproval[8] {Formula respond_by} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-27 22:53:28.672172-->] 2026-12-29 22:54:28.674720  (+13 not shown)
..SysTaskOrderApproval[8] {Formula escalated_on} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-27 22:53:28.672172-->] 2026-12-29 22:54:28.674720, escalated_on:  [None-->] 2026-12-27 22:54:28.674848  (+12 not shown)
..SysTaskOrderApproval[8] {Formula claimed_by} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, claimed_by:  [joe-->] None, respond_by:  [2026-12-27 22:53:28.672172-->] 2026-12-29 22:54:28.674720, escalated_on:  [None-->] 2026-12-27 22:54:28.674848  (+11 not shown)
..SysTaskOrderApproval[8] {Formula claimed_on} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, claimed_by:  [joe-->] None, claimed_on:  [2026-12-27 22:54:28.665737-->] None, respond_by:  [2026-12-27 22:53:28.672172-->] 2026-12-29 22:54:28.674720, escalated_on:  [None-->] 2026-12-27 22:54:28.674848  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b570, at=22:54:28.675, user=timer, run=approval_escalation@2026-12-27T22:54:28)   										 - 2026-12-27 22:54:28,675 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b570, at=22:54:28.675, user=timer, run=approval_escalation@2026-12-27T22:54:28)   										 - 2026-12-27 22:54:28,675 - logic_logger - INFO
..SysTaskOrderApproval[8] {AfterFlush Event} task_status:  [Claimed-->] Queued, assigned_role:  [sales_manager-->] sales_director, claimed_by:  [joe-->] None, claimed_on:  [2026-12-27 22:54:28.665737-->] None, respond_by:  [2026-12-27 22:53:28.672172-->] 2026-12-29 22:54:28.674720, escalated_on:  [None-->] 2026-12-27 22:54:28.674848  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99bac0, at=22:54:28.697, user=joe, request=POST /api/SysTaskOrderApproval/8/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,697 - logic_logger - INFO
..SysTaskOrderApproval[8] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[8] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[8] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[8] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.697814  (+13 not shown)
..SysTaskOrderApproval[8] {Constraint Failure (SysTaskOrderApproval.claim_by_team): Task 8 is for the sales_director team} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.697814  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f999f20, at=22:54:28.712, user=pat, request=POST /api/SysTaskOrderApproval/8/approve) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,712 - logic_logger - INFO
..SysTaskOrderApproval[8] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[8] {State task_status: Claimed --approve--> Approved} task_status:  [Claimed-->] Approved  (+15 not shown)
..SysTaskOrderApproval[8] {Formula decided_by} task_status:  [Claimed-->] Approved, decided_by:  [None-->] pat  (+14 not shown)
..SysTaskOrderApproval[8] {Formula decided_on} task_status:  [Claimed-->] Approved, decided_by:  [None-->] pat, decided_on:  [None-->] 2026-12-27 22:54:28.712856  (+13 not shown)
..SysTaskOrderApproval[8] {Formula decided_amount_total} task_status:  [Claimed-->] Approved, decided_by:  [None-->] pat, decided_on:  [None-->] 2026-12-27 22:54:28.712856, decided_amount_total:  [None-->] 1200.0000000000  (+12 not shown)
....Order[32] {Update - approve by pat} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc9fa70  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,713 - logic_logger - INFO
....Order[32] {State order_status: Awaiting Approval --approve--> Ready to Ship} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9fa70  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,713 - logic_logger - INFO
......Item[31] {Update - Cascading order.order_status (,...)} id: 31, order_id: 32, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1fb50  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,714 - logic_logger - INFO
......Item[31] {Prune Formula: amount [['quantity', 'unit_price']]} id: 31, order_id: 32, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1fb50  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,714 - logic_logger - INFO
......SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
......SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 32 is ready to ship  (+11 not shown)
......SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 32 is ready to ship, created_amount_total: 1200.0000000000  (+10 not shown)
......SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 32 is ready to ship, created_amount_total: 1200.0000000000  (+9 not shown)
......SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: pat, reason: Order 32 is ready to ship, created_amount_total: 1200.0000000000  (+8 not shown)
......SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: pat, created_on: 2026-12-27 22:54:28.715724, reason: Order 32 is ready to ship, created_amount_total: 1200.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f999f20, at=22:54:28.715, user=pat, request=POST /api/SysTaskOrderApproval/8/approve)   										 - 2026-12-27 22:54:28,716 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999f20, at=22:54:28.716, user=pat, request=POST /api/SysTaskOrderApproval/8/approve)   										 - 2026-12-27 22:54:28,716 - logic_logger - INFO
..SysTaskOrderApproval[8] {AfterFlush Event} task_status:  [Claimed-->] Approved, decided_by:  [None-->] pat, decided_on:  [None-->] 2026-12-27 22:54:28.712856, decided_amount_total:  [None-->] 1200.0000000000  (+12 not shown)
....Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9fa70  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,716 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: behave test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9fa70  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,716 - logic_logger - INFO
......SysTaskOrderFulfillment[8] {AfterFlush Event} id: 8, order_id: 32, task_status: Queued, assigned_role: warehouse, created_by: pat, created_on: 2026-12-27 22:54:28.715724, reason: Order 32 is ready to ship, created_amount_total: 1200.0000000000  (+5 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancelling a Awaiting Approval Order withdraws its task ✅ (0.04 s)
&emsp;  Scenario: Cancelling a Awaiting Approval Order withdraws its task  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When sam presses cancel on the Order  
&emsp;&emsp;    Then the Order status is "Cancelled"  
&emsp;&emsp;    And the approval task is "Withdrawn" for role "sales_manager"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Cancelling a Awaiting Approval Order withdraws its task
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
    9. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    12. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    17. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    18. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    20. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    21. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    22. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    23. State Rule SysTaskOrderApproval.task_status (action: task_action)  
```
**Logic Log** in Scenario: Cancelling a Awaiting Approval Order withdraws its task (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a580, at=22:54:28.725, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,725 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc5f9d0  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,725 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f9d0  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,725 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f9d0  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,725 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f9d0  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,726 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a580, at=22:54:28.726, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,726 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a580, at=22:54:28.726, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,726 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f9d0  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,726 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f9d0  session: 0x10f99a580  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,726 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a9c0, at=22:54:28.731, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,731 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 33, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fc293d0  session: 0x10f99a9c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,731 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 33, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fc293d0  session: 0x10f99a9c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,732 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 33, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc293d0  session: 0x10f99a9c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,732 - logic_logger - INFO
....Order[33] {Update - Adjusting order: item_count, amount_total} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf8370  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,732 - logic_logger - INFO
......Customer[27] {Update - Adjusting customer: balance} id: 27, name: Customer 225428721645, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fcec5d0  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,732 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a9c0, at=22:54:28.734, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,734 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a9c0, at=22:54:28.734, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,734 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf8370  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,734 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf8370  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,734 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b790, at=22:54:28.738, user=sam, request=POST /api/Order/33/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,738 - logic_logger - INFO
..Order[33] {Update - client} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcf8f50  session: 0x10f99b790  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,738 - logic_logger - INFO
..Order[33] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf8f50  session: 0x10f99b790  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,738 - logic_logger - INFO
....Item[32] {Update - Cascading order.order_status (,...)} id: 32, order_id: 33, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fcef150  session: 0x10f99b790  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,739 - logic_logger - INFO
....Item[32] {Prune Formula: amount [['quantity', 'unit_price']]} id: 32, order_id: 33, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fcef150  session: 0x10f99b790  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,739 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 33 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 33 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 33 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.740678, reason: Order 33 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.740678, created_by: sam, reason: Order 33 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.740678, created_by: sam, created_on: 2026-12-27 22:54:28.740855, reason: Order 33 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b790, at=22:54:28.741, user=sam, request=POST /api/Order/33/submit)   										 - 2026-12-27 22:54:28,741 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b790, at=22:54:28.741, user=sam, request=POST /api/Order/33/submit)   										 - 2026-12-27 22:54:28,741 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf8f50  session: 0x10f99b790  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,741 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf8f50  session: 0x10f99b790  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,741 - logic_logger - INFO
....SysTaskOrderApproval[9] {AfterFlush Event} id: 9, order_id: 33, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.740678, created_by: sam, created_on: 2026-12-27 22:54:28.740855, reason: Order 33 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b9b0, at=22:54:28.744, user=sam, request=POST /api/Order/33/cancel) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,744 - logic_logger - INFO
..Order[33] {Update - client} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf9450  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,744 - logic_logger - INFO
..Order[33] {State order_status: Awaiting Approval --cancel--> Cancelled} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1, created_by: sam  row: 0x10fcf9450  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,745 - logic_logger - INFO
....Customer[27] {Update - Adjusting customer: balance} id: 27, name: Customer 225428721645, balance:  [1200.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fcee2d0  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,745 - logic_logger - INFO
....Item[32] {Update - Cascading order.order_status (,...)} id: 32, order_id: 33, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fcec250  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,746 - logic_logger - INFO
....Item[32] {Prune Formula: amount [['quantity', 'unit_price']]} id: 32, order_id: 33, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fcec250  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,746 - logic_logger - INFO
....SysTaskOrderApproval[9] {Update - Order cancelled}   (+16 not shown)
....SysTaskOrderApproval[9] {State task_status: Queued --withdraw--> Withdrawn} task_status:  [Queued-->] Withdrawn  (+15 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b9b0, at=22:54:28.747, user=sam, request=POST /api/Order/33/cancel)   										 - 2026-12-27 22:54:28,747 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b9b0, at=22:54:28.748, user=sam, request=POST /api/Order/33/cancel)   										 - 2026-12-27 22:54:28,748 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1, created_by: sam  row: 0x10fcf9450  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,748 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: behave test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Cancelled, item_count: 1, created_by: sam  row: 0x10fcf9450  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,748 - logic_logger - INFO
....SysTaskOrderApproval[9] {AfterFlush Event} task_status:  [Queued-->] Withdrawn  (+15 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: An approval task cannot be posted directly ✅ (0.02 s)
&emsp;  Scenario: An approval task cannot be posted directly  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    When joe posts an approval task for the Order  
&emsp;&emsp;    Then the request is refused with "created by the rules"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: An approval task cannot be posted directly
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    16. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    20. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    21. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    23. Constraint SysTaskOrderApproval.withdraw_on_cancel  
```
**Logic Log** in Scenario: An approval task cannot be posted directly (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f998c00, at=22:54:28.979, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,979 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc5f930  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,979 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f930  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,979 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f930  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,979 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f930  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,979 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f998c00, at=22:54:28.979, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,979 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f998c00, at=22:54:28.980, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,980 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f930  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,980 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f930  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,980 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999e10, at=22:54:28.985, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,985 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 41, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fcec8d0  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,985 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 41, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fcec8d0  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,986 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 41, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fcec8d0  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,986 - logic_logger - INFO
....Order[41] {Update - Adjusting order: item_count, amount_total} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9e350  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,986 - logic_logger - INFO
......Customer[35] {Update - Adjusting customer: balance} id: 35, name: Customer 225428974357, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc95bd0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,986 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999e10, at=22:54:28.987, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,987 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999e10, at=22:54:28.988, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,988 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9e350  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,988 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9e350  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,988 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99abe0, at=22:54:28.991, user=sam, request=POST /api/Order/41/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,991 - logic_logger - INFO
..Order[41] {Update - client} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcf8eb0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,991 - logic_logger - INFO
..Order[41] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf8eb0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,992 - logic_logger - INFO
....Item[40] {Update - Cascading order.order_status (,...)} id: 40, order_id: 41, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1c8d0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,993 - logic_logger - INFO
....Item[40] {Prune Formula: amount [['quantity', 'unit_price']]} id: 40, order_id: 41, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1c8d0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,993 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 41 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 41 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 41 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.994465, reason: Order 41 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.994465, created_by: sam, reason: Order 41 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.994465, created_by: sam, created_on: 2026-12-27 22:54:28.994651, reason: Order 41 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99abe0, at=22:54:28.994, user=sam, request=POST /api/Order/41/submit)   										 - 2026-12-27 22:54:28,995 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99abe0, at=22:54:28.995, user=sam, request=POST /api/Order/41/submit)   										 - 2026-12-27 22:54:28,995 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf8eb0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,995 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf8eb0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,995 - logic_logger - INFO
....SysTaskOrderApproval[16] {AfterFlush Event} id: 16, order_id: 41, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.994465, created_by: sam, created_on: 2026-12-27 22:54:28.994651, reason: Order 41 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a580, at=22:54:29.003, user=joe, request=PATCH /api/SysTaskOrderApproval/16/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,003 - logic_logger - INFO
..SysTaskOrderApproval[16] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[16] {State task_status: Queued --withdraw--> Withdrawn} task_status:  [Queued-->] Withdrawn  (+15 not shown)
..SysTaskOrderApproval[16] {Constraint Failure (SysTaskOrderApproval.withdraw_on_cancel): Task 16 is withdrawn only by cancelling its Order} task_status:  [Queued-->] Withdrawn  (+15 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only the sales managers can claim an approval ✅ (0.03 s)
&emsp;  Scenario: Only the sales managers can claim an approval  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When wes presses claim on the approval task  
&emsp;&emsp;    Then the request is refused with "is for the sales_manager team"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Only the sales managers can claim an approval
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    16. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    20. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    21. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    22. Constraint SysTaskOrderApproval.claim_by_team  
    23. State Rule SysTaskOrderApproval.task_status (action: task_action)  
```
**Logic Log** in Scenario: Only the sales managers can claim an approval (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99acf0, at=22:54:28.783, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,783 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc5d1d0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,783 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5d1d0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,783 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5d1d0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,783 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5d1d0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,784 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99acf0, at=22:54:28.784, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,784 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99acf0, at=22:54:28.784, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,784 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5d1d0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,784 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5d1d0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,784 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999f20, at=22:54:28.790, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,790 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 35, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fa43dd0  session: 0x10f999f20  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,790 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 35, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fa43dd0  session: 0x10f999f20  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,790 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 35, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fa43dd0  session: 0x10f999f20  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,790 - logic_logger - INFO
....Order[35] {Update - Adjusting order: item_count, amount_total} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9f4d0  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,790 - logic_logger - INFO
......Customer[29] {Update - Adjusting customer: balance} id: 29, name: Customer 225428779013, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fcee6d0  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,790 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999f20, at=22:54:28.792, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,792 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999f20, at=22:54:28.792, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,792 - logic_logger - INFO
....Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9f4d0  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,792 - logic_logger - INFO
....Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9f4d0  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,792 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:28.796, user=sam, request=POST /api/Order/35/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,796 - logic_logger - INFO
..Order[35] {Update - client} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcf9bd0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,796 - logic_logger - INFO
..Order[35] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf9bd0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,796 - logic_logger - INFO
....Item[34] {Update - Cascading order.order_status (,...)} id: 34, order_id: 35, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fcec7d0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,797 - logic_logger - INFO
....Item[34] {Prune Formula: amount [['quantity', 'unit_price']]} id: 34, order_id: 35, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fcec7d0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,797 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 35 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 35 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 35 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.798857, reason: Order 35 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.798857, created_by: sam, reason: Order 35 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.798857, created_by: sam, created_on: 2026-12-27 22:54:28.799054, reason: Order 35 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a7a0, at=22:54:28.799, user=sam, request=POST /api/Order/35/submit)   										 - 2026-12-27 22:54:28,799 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a7a0, at=22:54:28.799, user=sam, request=POST /api/Order/35/submit)   										 - 2026-12-27 22:54:28,799 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf9bd0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,799 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: behave test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf9bd0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,799 - logic_logger - INFO
....SysTaskOrderApproval[10] {AfterFlush Event} id: 10, order_id: 35, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.798857, created_by: sam, created_on: 2026-12-27 22:54:28.799054, reason: Order 35 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a580, at=22:54:28.806, user=wes, request=POST /api/SysTaskOrderApproval/10/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,806 - logic_logger - INFO
..SysTaskOrderApproval[10] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[10] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[10] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+14 not shown)
..SysTaskOrderApproval[10] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:28.807239  (+13 not shown)
..SysTaskOrderApproval[10] {Constraint Failure (SysTaskOrderApproval.claim_by_team): Task 10 is for the sales_manager team} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:28.807239  (+13 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: You cannot approve your own request ✅ (0.03 s)
&emsp;  Scenario: You cannot approve your own request  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And joe places an Order of 8 Gadget  
&emsp;&emsp;    And joe submits the Order  
&emsp;&emsp;    When joe presses claim on the approval task  
&emsp;&emsp;    Then the request is refused with "you cannot approve your own request"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: You cannot approve your own request
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    16. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    20. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    21. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    23. Constraint SysTaskOrderApproval.not_own_request  
```
**Logic Log** in Scenario: You cannot approve your own request (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99acf0, at=22:54:28.814, user=joe, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,814 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc5f250  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,814 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f250  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,814 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f250  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,815 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: joe  row: 0x10fc5f250  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,815 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99acf0, at=22:54:28.815, user=joe, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,815 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99acf0, at=22:54:28.816, user=joe, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,816 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: joe  row: 0x10fc5f250  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,816 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: joe  row: 0x10fc5f250  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,816 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99abe0, at=22:54:28.821, user=joe, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,821 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 36, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fceeb50  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,821 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 36, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fceeb50  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,821 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 36, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fceeb50  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,821 - logic_logger - INFO
....Order[36] {Update - Adjusting order: item_count, amount_total} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: joe  row: 0x10fc9d310  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,821 - logic_logger - INFO
......Customer[30] {Update - Adjusting customer: balance} id: 30, name: Customer 225428810713, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fb1eb50  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,822 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99abe0, at=22:54:28.823, user=joe, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,823 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99abe0, at=22:54:28.823, user=joe, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,823 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: joe  row: 0x10fc9d310  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,823 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: joe  row: 0x10fc9d310  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,824 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b9b0, at=22:54:28.827, user=joe, request=POST /api/Order/36/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,827 - logic_logger - INFO
..Order[36] {Update - client} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: joe  row: 0x10fc9e210  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,827 - logic_logger - INFO
..Order[36] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: joe  row: 0x10fc9e210  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,827 - logic_logger - INFO
....Item[35] {Update - Cascading order.order_status (,...)} id: 35, order_id: 36, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1fc50  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,828 - logic_logger - INFO
....Item[35] {Prune Formula: amount [['quantity', 'unit_price']]} id: 35, order_id: 36, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1fc50  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,828 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 36 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 36 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 36 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.829839, reason: Order 36 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.829839, created_by: joe, reason: Order 36 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.829839, created_by: joe, created_on: 2026-12-27 22:54:28.830014, reason: Order 36 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b9b0, at=22:54:28.830, user=joe, request=POST /api/Order/36/submit)   										 - 2026-12-27 22:54:28,830 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b9b0, at=22:54:28.830, user=joe, request=POST /api/Order/36/submit)   										 - 2026-12-27 22:54:28,830 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: joe  row: 0x10fc9e210  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,830 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: behave test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: joe  row: 0x10fc9e210  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,830 - logic_logger - INFO
....SysTaskOrderApproval[11] {AfterFlush Event} id: 11, order_id: 36, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.829839, created_by: joe, created_on: 2026-12-27 22:54:28.830014, reason: Order 36 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b460, at=22:54:28.836, user=joe, request=POST /api/SysTaskOrderApproval/11/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,836 - logic_logger - INFO
..SysTaskOrderApproval[11] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[11] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[11] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[11] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.837369  (+13 not shown)
..SysTaskOrderApproval[11] {Constraint Failure (SysTaskOrderApproval.not_own_request): Task 11: you cannot approve your own request} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.837369  (+13 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: You cannot approve an Order you placed, even if someone else submitted it ✅ (0.03 s)
&emsp;  Scenario: You cannot approve an Order you placed, even if someone else submitted it  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And joe places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When joe presses claim on the approval task  
&emsp;&emsp;    Then the request is refused with "you cannot approve your own request"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: You cannot approve an Order you placed, even if someone else submitted it
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    16. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    20. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    21. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    23. Constraint SysTaskOrderApproval.not_own_request  
```
**Logic Log** in Scenario: You cannot approve an Order you placed, even if someone else submitted it (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99bac0, at=22:54:28.845, user=joe, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,845 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc5d630  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,845 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5d630  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,845 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5d630  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,845 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: joe  row: 0x10fc5d630  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,845 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99bac0, at=22:54:28.846, user=joe, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,846 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99bac0, at=22:54:28.846, user=joe, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,846 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: joe  row: 0x10fc5d630  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,846 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: joe  row: 0x10fc5d630  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,846 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999f20, at=22:54:28.851, user=joe, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,851 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 37, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fb1c850  session: 0x10f999f20  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,851 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 37, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fb1c850  session: 0x10f999f20  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,852 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 37, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1c850  session: 0x10f999f20  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,852 - logic_logger - INFO
....Order[37] {Update - Adjusting order: item_count, amount_total} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: joe  row: 0x10fc9f7f0  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,852 - logic_logger - INFO
......Customer[31] {Update - Adjusting customer: balance} id: 31, name: Customer 225428841015, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fcecad0  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,852 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999f20, at=22:54:28.853, user=joe, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,853 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999f20, at=22:54:28.854, user=joe, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,854 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: joe  row: 0x10fc9f7f0  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,854 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: joe  row: 0x10fc9f7f0  session: 0x10f999f20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,854 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a9c0, at=22:54:28.857, user=sam, request=POST /api/Order/37/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,857 - logic_logger - INFO
..Order[37] {Update - client} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: joe  row: 0x10fc9e030  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,857 - logic_logger - INFO
..Order[37] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: joe  row: 0x10fc9e030  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,858 - logic_logger - INFO
....Item[36] {Update - Cascading order.order_status (,...)} id: 36, order_id: 37, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc2aed0  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,859 - logic_logger - INFO
....Item[36] {Prune Formula: amount [['quantity', 'unit_price']]} id: 36, order_id: 37, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc2aed0  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,859 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 37 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 37 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 37 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.860162, reason: Order 37 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.860162, created_by: sam, reason: Order 37 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.860162, created_by: sam, created_on: 2026-12-27 22:54:28.860340, reason: Order 37 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a9c0, at=22:54:28.860, user=sam, request=POST /api/Order/37/submit)   										 - 2026-12-27 22:54:28,860 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a9c0, at=22:54:28.861, user=sam, request=POST /api/Order/37/submit)   										 - 2026-12-27 22:54:28,861 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: joe  row: 0x10fc9e030  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,861 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: behave test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: joe  row: 0x10fc9e030  session: 0x10f99a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,861 - logic_logger - INFO
....SysTaskOrderApproval[12] {AfterFlush Event} id: 12, order_id: 37, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.860162, created_by: sam, created_on: 2026-12-27 22:54:28.860340, reason: Order 37 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:28.867, user=joe, request=POST /api/SysTaskOrderApproval/12/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,867 - logic_logger - INFO
..SysTaskOrderApproval[12] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[12] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[12] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[12] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.867893  (+13 not shown)
..SysTaskOrderApproval[12] {Constraint Failure (SysTaskOrderApproval.not_own_request): Task 12: you cannot approve your own request} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.867893  (+13 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only the holder can approve ✅ (0.04 s)
&emsp;  Scenario: Only the holder can approve  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And joe presses claim on the approval task  
&emsp;&emsp;    When ann presses approve on the approval task  
&emsp;&emsp;    Then the request is refused with "only the person who claimed it"  
&emsp;&emsp;    And the Order status is "Awaiting Approval"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Only the holder can approve
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    16. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    20. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    21. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    23. Constraint SysTaskOrderApproval.act_by_holder  
```
**Logic Log** in Scenario: Only the holder can approve (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99bac0, at=22:54:28.875, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,875 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc9f430  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,875 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9f430  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,875 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9f430  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,875 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9f430  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,876 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99bac0, at=22:54:28.876, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,876 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99bac0, at=22:54:28.876, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,876 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9f430  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,876 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9f430  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,876 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99abe0, at=22:54:28.881, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,881 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 38, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fcef550  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,881 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 38, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fcef550  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,882 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 38, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fcef550  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,882 - logic_logger - INFO
....Order[38] {Update - Adjusting order: item_count, amount_total} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc5d1d0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,882 - logic_logger - INFO
......Customer[32] {Update - Adjusting customer: balance} id: 32, name: Customer 225428871493, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc29f50  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,882 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99abe0, at=22:54:28.884, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,884 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99abe0, at=22:54:28.884, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,884 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc5d1d0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,884 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc5d1d0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,884 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b130, at=22:54:28.887, user=sam, request=POST /api/Order/38/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,887 - logic_logger - INFO
..Order[38] {Update - client} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fa7f890  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,888 - logic_logger - INFO
..Order[38] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fa7f890  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,888 - logic_logger - INFO
....Item[37] {Update - Cascading order.order_status (,...)} id: 37, order_id: 38, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc949d0  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,889 - logic_logger - INFO
....Item[37] {Prune Formula: amount [['quantity', 'unit_price']]} id: 37, order_id: 38, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc949d0  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,889 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 38 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 38 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 38 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.890476, reason: Order 38 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.890476, created_by: sam, reason: Order 38 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.890476, created_by: sam, created_on: 2026-12-27 22:54:28.890651, reason: Order 38 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b130, at=22:54:28.890, user=sam, request=POST /api/Order/38/submit)   										 - 2026-12-27 22:54:28,890 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b130, at=22:54:28.891, user=sam, request=POST /api/Order/38/submit)   										 - 2026-12-27 22:54:28,891 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fa7f890  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,891 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: behave test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fa7f890  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,891 - logic_logger - INFO
....SysTaskOrderApproval[13] {AfterFlush Event} id: 13, order_id: 38, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.890476, created_by: sam, created_on: 2026-12-27 22:54:28.890651, reason: Order 38 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99af10, at=22:54:28.897, user=joe, request=POST /api/SysTaskOrderApproval/13/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,897 - logic_logger - INFO
..SysTaskOrderApproval[13] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[13] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+15 not shown)
..SysTaskOrderApproval[13] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe  (+14 not shown)
..SysTaskOrderApproval[13] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.897919  (+13 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99af10, at=22:54:28.898, user=joe, request=POST /api/SysTaskOrderApproval/13/claim)   										 - 2026-12-27 22:54:28,898 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99af10, at=22:54:28.898, user=joe, request=POST /api/SysTaskOrderApproval/13/claim)   										 - 2026-12-27 22:54:28,898 - logic_logger - INFO
..SysTaskOrderApproval[13] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] joe, claimed_on:  [None-->] 2026-12-27 22:54:28.897919  (+13 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b130, at=22:54:28.905, user=ann, request=POST /api/SysTaskOrderApproval/13/approve) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,905 - logic_logger - INFO
..SysTaskOrderApproval[13] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[13] {State task_status: Claimed --approve--> Approved} task_status:  [Claimed-->] Approved  (+15 not shown)
..SysTaskOrderApproval[13] {Formula decided_by} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann  (+14 not shown)
..SysTaskOrderApproval[13] {Formula decided_on} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann, decided_on:  [None-->] 2026-12-27 22:54:28.905660  (+13 not shown)
..SysTaskOrderApproval[13] {Formula decided_amount_total} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann, decided_on:  [None-->] 2026-12-27 22:54:28.905660, decided_amount_total:  [None-->] 1200.0000000000  (+12 not shown)
..SysTaskOrderApproval[13] {Constraint Failure (SysTaskOrderApproval.act_by_holder): Task 13: only the person who claimed it can approve it} task_status:  [Claimed-->] Approved, decided_by:  [None-->] ann, decided_on:  [None-->] 2026-12-27 22:54:28.905660, decided_amount_total:  [None-->] 1200.0000000000  (+12 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: The deadline cannot be changed directly ✅ (0.03 s)
&emsp;  Scenario: The deadline cannot be changed directly  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When joe sets the approval task respond_by to "2030-01-01 00:00:00"  
&emsp;&emsp;    Then the request is refused with "change only by Claim, Release and the escalation timer"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: The deadline cannot be changed directly
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    16. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    20. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    21. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    22. Constraint SysTaskOrderApproval.holder_by_action  
```
**Logic Log** in Scenario: The deadline cannot be changed directly (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99acf0, at=22:54:28.915, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,915 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fa47ed0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,915 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fa47ed0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,915 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fa47ed0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,915 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa47ed0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,916 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99acf0, at=22:54:28.916, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,916 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99acf0, at=22:54:28.916, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,916 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa47ed0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,916 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa47ed0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,916 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99abe0, at=22:54:28.921, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,921 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 39, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fc4b550  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,922 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 39, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fc4b550  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,922 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 39, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc4b550  session: 0x10f99abe0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,922 - logic_logger - INFO
....Order[39] {Update - Adjusting order: item_count, amount_total} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9ca50  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,922 - logic_logger - INFO
......Customer[33] {Update - Adjusting customer: balance} id: 33, name: Customer 225428910926, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fcefa50  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,922 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99abe0, at=22:54:28.924, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,924 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99abe0, at=22:54:28.924, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,924 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9ca50  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,924 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9ca50  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,924 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b460, at=22:54:28.928, user=sam, request=POST /api/Order/39/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,928 - logic_logger - INFO
..Order[39] {Update - client} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc9ec10  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,928 - logic_logger - INFO
..Order[39] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc9ec10  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,928 - logic_logger - INFO
....Item[38] {Update - Cascading order.order_status (,...)} id: 38, order_id: 39, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1c150  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,929 - logic_logger - INFO
....Item[38] {Prune Formula: amount [['quantity', 'unit_price']]} id: 38, order_id: 39, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1c150  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,929 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 39 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 39 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 39 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.930792, reason: Order 39 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.930792, created_by: sam, reason: Order 39 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.930792, created_by: sam, created_on: 2026-12-27 22:54:28.930970, reason: Order 39 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b460, at=22:54:28.931, user=sam, request=POST /api/Order/39/submit)   										 - 2026-12-27 22:54:28,931 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b460, at=22:54:28.931, user=sam, request=POST /api/Order/39/submit)   										 - 2026-12-27 22:54:28,931 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc9ec10  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,931 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: behave test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc9ec10  session: 0x10f99b460  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,931 - logic_logger - INFO
....SysTaskOrderApproval[14] {AfterFlush Event} id: 14, order_id: 39, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.930792, created_by: sam, created_on: 2026-12-27 22:54:28.930970, reason: Order 39 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f999bf0, at=22:54:28.938, user=joe, request=PATCH /api/SysTaskOrderApproval/14/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,938 - logic_logger - INFO
..SysTaskOrderApproval[14] {Update - client} respond_by:  [2026-12-29 22:54:28.930792-->] 2030-01-01 00:00:00  (+15 not shown)
..SysTaskOrderApproval[14] {Constraint Failure (SysTaskOrderApproval.holder_by_action): Task 14: who holds it, its team and its deadline change only by Claim, Release and the escalation timer} respond_by:  [2026-12-29 22:54:28.930792-->] 2030-01-01 00:00:00  (+15 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Escalation is only by the timer ✅ (0.03 s)
&emsp;  Scenario: Escalation is only by the timer  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When joe sets the approval task task_action to "escalate"  
&emsp;&emsp;    Then the request is refused with "escalation is done by the timer"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Escalation is only by the timer
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    16. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    20. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    21. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    23. Constraint SysTaskOrderApproval.escalate_by_timer  
```
**Logic Log** in Scenario: Escalation is only by the timer (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:28.946, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,946 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fa47ed0  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,946 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fa47ed0  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,946 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fa47ed0  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,946 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa47ed0  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,947 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a7a0, at=22:54:28.947, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,947 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a7a0, at=22:54:28.947, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,947 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa47ed0  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,947 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa47ed0  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,947 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b240, at=22:54:28.953, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,953 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 40, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fc96550  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,953 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 40, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fc96550  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,953 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 40, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc96550  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,953 - logic_logger - INFO
....Order[40] {Update - Adjusting order: item_count, amount_total} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9e5d0  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,953 - logic_logger - INFO
......Customer[34] {Update - Adjusting customer: balance} id: 34, name: Customer 225428942523, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fb1f3d0  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,954 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b240, at=22:54:28.955, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,955 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b240, at=22:54:28.955, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,955 - logic_logger - INFO
....Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9e5d0  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,956 - logic_logger - INFO
....Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9e5d0  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,956 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a250, at=22:54:28.959, user=sam, request=POST /api/Order/40/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,959 - logic_logger - INFO
..Order[40] {Update - client} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcf9270  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,959 - logic_logger - INFO
..Order[40] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf9270  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,960 - logic_logger - INFO
....Item[39] {Update - Cascading order.order_status (,...)} id: 39, order_id: 40, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fcec350  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,961 - logic_logger - INFO
....Item[39] {Prune Formula: amount [['quantity', 'unit_price']]} id: 39, order_id: 40, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fcec350  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,961 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 40 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 40 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 40 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.962063, reason: Order 40 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.962063, created_by: sam, reason: Order 40 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.962063, created_by: sam, created_on: 2026-12-27 22:54:28.962239, reason: Order 40 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a250, at=22:54:28.962, user=sam, request=POST /api/Order/40/submit)   										 - 2026-12-27 22:54:28,962 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a250, at=22:54:28.962, user=sam, request=POST /api/Order/40/submit)   										 - 2026-12-27 22:54:28,962 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf9270  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,963 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: behave test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf9270  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,963 - logic_logger - INFO
....SysTaskOrderApproval[15] {AfterFlush Event} id: 15, order_id: 40, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.962063, created_by: sam, created_on: 2026-12-27 22:54:28.962239, reason: Order 40 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a8b0, at=22:54:28.969, user=joe, request=PATCH /api/SysTaskOrderApproval/15/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,969 - logic_logger - INFO
..SysTaskOrderApproval[15] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[15] {State task_status: Queued --escalate--> Queued}   (+16 not shown)
..SysTaskOrderApproval[15] {Formula assigned_role} assigned_role:  [sales_manager-->] sales_director  (+15 not shown)
..SysTaskOrderApproval[15] {Formula respond_by} assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-29 22:54:28.962063-->] 2026-12-29 22:54:28.969824  (+14 not shown)
..SysTaskOrderApproval[15] {Formula escalated_on} assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-29 22:54:28.962063-->] 2026-12-29 22:54:28.969824, escalated_on:  [None-->] 2026-12-27 22:54:28.969942  (+13 not shown)
..SysTaskOrderApproval[15] {Constraint Failure (SysTaskOrderApproval.escalate_by_timer): Task 15: escalation is done by the timer, when the deadline passes} assigned_role:  [sales_manager-->] sales_director, respond_by:  [2026-12-29 22:54:28.962063-->] 2026-12-29 22:54:28.969824, escalated_on:  [None-->] 2026-12-27 22:54:28.969942  (+13 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: An approval task cannot be withdrawn directly ✅ (0.03 s)
&emsp;  Scenario: An approval task cannot be withdrawn directly  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When joe sets the approval task task_action to "withdraw"  
&emsp;&emsp;    Then the request is refused with "withdrawn only by cancelling"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: An approval task cannot be withdrawn directly
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    16. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    20. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    21. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    22. State Rule SysTaskOrderApproval.task_status (action: task_action)  
    23. Constraint SysTaskOrderApproval.withdraw_on_cancel  
```
**Logic Log** in Scenario: An approval task cannot be withdrawn directly (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f998c00, at=22:54:28.979, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,979 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc5f930  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,979 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f930  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,979 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f930  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,979 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f930  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,979 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f998c00, at=22:54:28.979, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,979 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f998c00, at=22:54:28.980, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:28,980 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f930  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,980 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f930  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,980 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999e10, at=22:54:28.985, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,985 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 41, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fcec8d0  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,985 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 41, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fcec8d0  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,986 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 41, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fcec8d0  session: 0x10f999e10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:28,986 - logic_logger - INFO
....Order[41] {Update - Adjusting order: item_count, amount_total} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9e350  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,986 - logic_logger - INFO
......Customer[35] {Update - Adjusting customer: balance} id: 35, name: Customer 225428974357, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc95bd0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,986 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999e10, at=22:54:28.987, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,987 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999e10, at=22:54:28.988, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:28,988 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9e350  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,988 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9e350  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,988 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99abe0, at=22:54:28.991, user=sam, request=POST /api/Order/41/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:28,991 - logic_logger - INFO
..Order[41] {Update - client} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcf8eb0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,991 - logic_logger - INFO
..Order[41] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf8eb0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,992 - logic_logger - INFO
....Item[40] {Update - Cascading order.order_status (,...)} id: 40, order_id: 41, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1c8d0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,993 - logic_logger - INFO
....Item[40] {Prune Formula: amount [['quantity', 'unit_price']]} id: 40, order_id: 41, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1c8d0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,993 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 41 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 41 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 41 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.994465, reason: Order 41 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.994465, created_by: sam, reason: Order 41 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.994465, created_by: sam, created_on: 2026-12-27 22:54:28.994651, reason: Order 41 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99abe0, at=22:54:28.994, user=sam, request=POST /api/Order/41/submit)   										 - 2026-12-27 22:54:28,995 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99abe0, at=22:54:28.995, user=sam, request=POST /api/Order/41/submit)   										 - 2026-12-27 22:54:28,995 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf8eb0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,995 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: behave test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf8eb0  session: 0x10f99abe0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:28,995 - logic_logger - INFO
....SysTaskOrderApproval[16] {AfterFlush Event} id: 16, order_id: 41, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:28.994465, created_by: sam, created_on: 2026-12-27 22:54:28.994651, reason: Order 41 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a580, at=22:54:29.003, user=joe, request=PATCH /api/SysTaskOrderApproval/16/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,003 - logic_logger - INFO
..SysTaskOrderApproval[16] {Update - client}   (+16 not shown)
..SysTaskOrderApproval[16] {State task_status: Queued --withdraw--> Withdrawn} task_status:  [Queued-->] Withdrawn  (+15 not shown)
..SysTaskOrderApproval[16] {Constraint Failure (SysTaskOrderApproval.withdraw_on_cancel): Task 16 is withdrawn only by cancelling its Order} task_status:  [Queued-->] Withdrawn  (+15 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: An approval task's record is kept ✅ (0.03 s)
&emsp;  Scenario: An approval task's record is kept  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When joe sets the approval task created_by to "joe"  
&emsp;&emsp;    Then the request is refused with "record"  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: Who decided cannot be set directly ✅ (0.03 s)
&emsp;  Scenario: Who decided cannot be set directly  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When joe sets the approval task decided_by to "joe"  
&emsp;&emsp;    Then the request is refused with "set only by Approve or Reject"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Who decided cannot be set directly
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    11. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    15. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    16. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    18. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    19. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    20. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    21. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
    22. Constraint SysTaskOrderApproval.decision_by_action  
```
**Logic Log** in Scenario: Who decided cannot be set directly (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b130, at=22:54:29.042, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,042 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc33e30  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,042 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc33e30  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,042 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc33e30  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,042 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc33e30  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,042 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b130, at=22:54:29.042, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,042 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b130, at=22:54:29.043, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,043 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc33e30  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,043 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc33e30  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,043 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b9b0, at=22:54:29.048, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,048 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 43, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fb1fe50  session: 0x10f99b9b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,048 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 43, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fb1fe50  session: 0x10f99b9b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,048 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 43, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1fe50  session: 0x10f99b9b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,048 - logic_logger - INFO
....Order[43] {Update - Adjusting order: item_count, amount_total} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfa850  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,049 - logic_logger - INFO
......Customer[37] {Update - Adjusting customer: balance} id: 37, name: Customer 225429037690, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fccb350  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,049 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b9b0, at=22:54:29.050, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,050 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b9b0, at=22:54:29.051, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,051 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfa850  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,051 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfa850  session: 0x10f99b9b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,051 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a580, at=22:54:29.054, user=sam, request=POST /api/Order/43/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,054 - logic_logger - INFO
..Order[43] {Update - client} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcf8e10  session: 0x10f99a580  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,054 - logic_logger - INFO
..Order[43] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf8e10  session: 0x10f99a580  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,055 - logic_logger - INFO
....Item[42] {Update - Cascading order.order_status (,...)} id: 42, order_id: 43, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fcc8dd0  session: 0x10f99a580  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,056 - logic_logger - INFO
....Item[42] {Prune Formula: amount [['quantity', 'unit_price']]} id: 42, order_id: 43, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fcc8dd0  session: 0x10f99a580  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,056 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 43 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 43 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 43 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:29.057209, reason: Order 43 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:29.057209, created_by: sam, reason: Order 43 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:29.057209, created_by: sam, created_on: 2026-12-27 22:54:29.057385, reason: Order 43 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a580, at=22:54:29.057, user=sam, request=POST /api/Order/43/submit)   										 - 2026-12-27 22:54:29,057 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a580, at=22:54:29.058, user=sam, request=POST /api/Order/43/submit)   										 - 2026-12-27 22:54:29,058 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf8e10  session: 0x10f99a580  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,058 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: behave test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fcf8e10  session: 0x10f99a580  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,058 - logic_logger - INFO
....SysTaskOrderApproval[18] {AfterFlush Event} id: 18, order_id: 43, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:29.057209, created_by: sam, created_on: 2026-12-27 22:54:29.057385, reason: Order 43 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f999bf0, at=22:54:29.064, user=joe, request=PATCH /api/SysTaskOrderApproval/18/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,064 - logic_logger - INFO
..SysTaskOrderApproval[18] {Update - client} decided_by:  [None-->] joe  (+15 not shown)
..SysTaskOrderApproval[18] {Constraint Failure (SysTaskOrderApproval.decision_by_action): Task 18: the decision (who, when, what) is set only by Approve or Reject} decided_by:  [None-->] joe  (+15 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only the holder writes the comment on an approval ✅ (0.04 s)
&emsp;  Scenario: Only the holder writes the comment on an approval  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And joe presses claim on the approval task  
&emsp;&emsp;    When ann sets the approval task decision_comment to "approve it"  
&emsp;&emsp;    Then the request is refused with "only the person holding it"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Only the holder writes the comment on an approval
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    20. Constraint SysTaskOrderFulfillment.comment_by_holder  
```
**Logic Log** in Scenario: Only the holder writes the comment on an approval (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b240, at=22:54:29.879, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,879 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc5f250  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,880 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f250  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,880 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f250  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,880 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f250  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,880 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b240, at=22:54:29.880, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,880 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b240, at=22:54:29.881, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,881 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f250  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,881 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f250  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,881 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f998af0, at=22:54:29.886, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,886 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 69, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fc97c50  session: 0x10f998af0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,886 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 69, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fc97c50  session: 0x10f998af0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,886 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 69, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fc97c50  session: 0x10f998af0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,886 - logic_logger - INFO
....Order[69] {Update - Adjusting order: item_count, amount_total} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf8870  session: 0x10f998af0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,886 - logic_logger - INFO
......Customer[66] {Update - Adjusting customer: balance} id: 66, name: Customer 225429875662, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc294d0  session: 0x10f998af0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,887 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f998af0, at=22:54:29.888, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,888 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f998af0, at=22:54:29.889, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,889 - logic_logger - INFO
....Order[69] {AfterFlush Event} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf8870  session: 0x10f998af0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,889 - logic_logger - INFO
....Order[69] {AfterFlush Event} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf8870  session: 0x10f998af0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,889 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999e10, at=22:54:29.892, user=sam, request=POST /api/Order/69/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,892 - logic_logger - INFO
..Order[69] {Update - client} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcf8410  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,892 - logic_logger - INFO
..Order[69] {State order_status: Started --submit--> Ready to Ship} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcf8410  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,893 - logic_logger - INFO
....Item[67] {Update - Cascading order.order_status (,...)} id: 67, order_id: 69, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fb1fc50  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,894 - logic_logger - INFO
....Item[67] {Prune Formula: amount [['quantity', 'unit_price']]} id: 67, order_id: 69, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fb1fc50  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,894 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 69 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 69 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 69 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 69 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.895111, reason: Order 69 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f999e10, at=22:54:29.895, user=sam, request=POST /api/Order/69/submit)   										 - 2026-12-27 22:54:29,895 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999e10, at=22:54:29.895, user=sam, request=POST /api/Order/69/submit)   										 - 2026-12-27 22:54:29,895 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcf8410  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,895 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcf8410  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,895 - logic_logger - INFO
....SysTaskOrderFulfillment[26] {AfterFlush Event} id: 26, order_id: 69, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.895111, reason: Order 69 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:29.901, user=wes, request=POST /api/SysTaskOrderFulfillment/26/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,901 - logic_logger - INFO
..SysTaskOrderFulfillment[26] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[26] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+12 not shown)
..SysTaskOrderFulfillment[26] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[26] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.902061  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a7a0, at=22:54:29.902, user=wes, request=POST /api/SysTaskOrderFulfillment/26/claim)   										 - 2026-12-27 22:54:29,902 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a7a0, at=22:54:29.902, user=wes, request=POST /api/SysTaskOrderFulfillment/26/claim)   										 - 2026-12-27 22:54:29,902 - logic_logger - INFO
..SysTaskOrderFulfillment[26] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.902061  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f9998c0, at=22:54:29.908, user=kim, request=PATCH /api/SysTaskOrderFulfillment/26/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,908 - logic_logger - INFO
..SysTaskOrderFulfillment[26] {Update - client} decision_comment:  [None-->] mine now  (+12 not shown)
..SysTaskOrderFulfillment[26] {Constraint Failure (SysTaskOrderFulfillment.comment_by_holder): Task 26: only the person holding it can write its comment} decision_comment:  [None-->] mine now  (+12 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only an admin changes the settings ✅ (0.01 s)
&emsp;  Scenario: Only an admin changes the settings  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    When joe sets the approval_threshold to 999999  
&emsp;&emsp;    Then the request is refused with "Only an admin"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Only an admin changes the settings
```
  SysOrderTransition  
    1. Constraint SysOrderTransition.controls_by_admin  
```
**Logic Log** in Scenario: Only an admin changes the settings (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:29.113, user=joe, request=PATCH /api/SysOrderTransition/2/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,113 - logic_logger - INFO
..SysOrderTransition[2] {Update - client} id: 2, from_state: Started, action: submit, to_state: Awaiting Approval, condition:  [needs_approval-->] never  row: 0x10fb1e0d0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,113 - logic_logger - INFO
..SysOrderTransition[2] {Constraint Failure (SysOrderTransition.controls_by_admin): Only an admin changes the process controls (settings, states, transitions)} id: 2, from_state: Started, action: submit, to_state: Awaiting Approval, condition:  [needs_approval-->] never  row: 0x10fb1e0d0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,114 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only an admin changes the transitions ✅ (0.01 s)
&emsp;  Scenario: Only an admin changes the transitions  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    When joe sets the condition of the submit transition to "never"  
&emsp;&emsp;    Then the request is refused with "Only an admin"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Only an admin changes the transitions
```
  SysOrderTransition  
    1. Constraint SysOrderTransition.controls_by_admin  
```
**Logic Log** in Scenario: Only an admin changes the transitions (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:29.113, user=joe, request=PATCH /api/SysOrderTransition/2/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,113 - logic_logger - INFO
..SysOrderTransition[2] {Update - client} id: 2, from_state: Started, action: submit, to_state: Awaiting Approval, condition:  [needs_approval-->] never  row: 0x10fb1e0d0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,113 - logic_logger - INFO
..SysOrderTransition[2] {Constraint Failure (SysOrderTransition.controls_by_admin): Only an admin changes the process controls (settings, states, transitions)} id: 2, from_state: Started, action: submit, to_state: Awaiting Approval, condition:  [needs_approval-->] never  row: 0x10fb1e0d0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,114 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only an admin changes a credit limit ✅ (0.01 s)
&emsp;  Scenario: Only an admin changes a credit limit  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 1000  
&emsp;&emsp;    When sam sets the Customer credit limit to 999999  
&emsp;&emsp;    Then the request is refused with "Only an admin sets a Customer's credit limit"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Only an admin changes a credit limit
```
  Customer  
    1. Constraint Customer.credit_limit_by_admin  
```
**Logic Log** in Scenario: Only an admin changes a credit limit (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a580, at=22:54:29.120, user=sam, request=PATCH /api/Customer/39/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,120 - logic_logger - INFO
..Customer[39] {Update - client} id: 39, name: Customer 225429116594, balance: 0E-10, credit_limit:  [1000.0000000000-->] 999999, email: None, email_opt_out: None  row: 0x10fcc80d0  session: 0x10f99a580  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,120 - logic_logger - INFO
..Customer[39] {Constraint Failure (Customer.credit_limit_by_admin): Only an admin sets a Customer's credit limit} id: 39, name: Customer 225429116594, balance: 0E-10, credit_limit:  [1000.0000000000-->] 999999, email: None, email_opt_out: None  row: 0x10fcc80d0  session: 0x10f99a580  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,121 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: An admin changes a credit limit ✅ (0.01 s)
&emsp;  Scenario: An admin changes a credit limit  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 1000  
&emsp;&emsp;    When admin sets the Customer credit limit to 2000  
&emsp;&emsp;    Then the request is accepted  

_No rules fired in this scenario's logic log._

&nbsp;
&nbsp;

### Feature: Order Fulfillment  

&nbsp;
&nbsp;

#### Scenario: A new Order is Started ✅ (0.02 s)
&emsp;  Scenario: A new Order is Started  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    When sam places an Order of 1 Widget  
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
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: A new Order is Started (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f998c00, at=22:54:29.136, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,136 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fa7fb10  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,136 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7fb10  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,136 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fa7fb10  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,136 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7fb10  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,136 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f998c00, at=22:54:29.136, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,136 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f998c00, at=22:54:29.137, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,137 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7fb10  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,137 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fa7fb10  session: 0x10f998c00  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,137 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99af10, at=22:54:29.142, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,142 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 45, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10fc969d0  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,142 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 45, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10fc969d0  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,142 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 45, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10fc969d0  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,142 - logic_logger - INFO
....Order[45] {Update - Adjusting order: item_count, amount_total} id: 45, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf87d0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,143 - logic_logger - INFO
......Customer[41] {Update - Adjusting customer: balance} id: 41, name: Customer 225429132129, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fced550  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,143 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99af10, at=22:54:29.144, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,144 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99af10, at=22:54:29.145, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,145 - logic_logger - INFO
....Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf87d0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,145 - logic_logger - INFO
....Order[45] {AfterFlush Event} id: 45, notes: behave test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf87d0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,145 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Item count follows the Items ✅ (0.03 s)
&emsp;  Scenario: Item count follows the Items  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 1 Widget  
&emsp;&emsp;    And sam adds 1 Gadget to the Order  
&emsp;&emsp;    And the Order item_count is 2  
&emsp;&emsp;    When sam deletes the Item  
&emsp;&emsp;    Then the Order item_count is 1  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Item count follows the Items
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Item count follows the Items (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b240, at=22:54:29.157, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,157 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc9edf0  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,157 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9edf0  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,157 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9edf0  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,157 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9edf0  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,157 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b240, at=22:54:29.158, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,158 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b240, at=22:54:29.158, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,158 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9edf0  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,158 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9edf0  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,158 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b680, at=22:54:29.163, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,163 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 46, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10fc29f50  session: 0x10f99b680  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,163 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 46, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10fc29f50  session: 0x10f99b680  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,164 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 46, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10fc29f50  session: 0x10f99b680  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,164 - logic_logger - INFO
....Order[46] {Update - Adjusting order: item_count, amount_total} id: 46, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfad50  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,164 - logic_logger - INFO
......Customer[42] {Update - Adjusting customer: balance} id: 42, name: Customer 225429153225, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fa42ad0  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,164 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b680, at=22:54:29.165, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,165 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b680, at=22:54:29.166, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,166 - logic_logger - INFO
....Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfad50  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,166 - logic_logger - INFO
....Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfad50  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,166 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a250, at=22:54:29.171, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,171 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 46, product_id: 1, quantity: 1, amount: None, unit_price: None  row: 0x10f97dfd0  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,171 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 46, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000  row: 0x10f97dfd0  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,171 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 46, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000  row: 0x10f97dfd0  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,171 - logic_logger - INFO
....Order[46] {Update - Adjusting order: item_count, amount_total} id: 46, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [90.0000000000-->] 240.0000000000, order_status: Started, item_count:  [1-->] 2, created_by: sam  row: 0x10fcf8690  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,171 - logic_logger - INFO
......Customer[42] {Update - Adjusting customer: balance} id: 42, name: Customer 225429153225, balance:  [90.0000000000-->] 240.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fcefcd0  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,172 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a250, at=22:54:29.173, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,173 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a250, at=22:54:29.174, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,174 - logic_logger - INFO
....Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [90.0000000000-->] 240.0000000000, order_status: Started, item_count:  [1-->] 2, created_by: sam  row: 0x10fcf8690  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,174 - logic_logger - INFO
....Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [90.0000000000-->] 240.0000000000, order_status: Started, item_count:  [1-->] 2, created_by: sam  row: 0x10fcf8690  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,174 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a8b0, at=22:54:29.179, user=sam, request=DELETE /api/Item/46/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,179 - logic_logger - INFO
..Item[46] {Delete - client} id: 46, order_id: 46, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000  row: 0x10fced1d0  session: 0x10f99a8b0  ins_upd_dlt: dlt, initial: dlt - 2026-12-27 22:54:29,179 - logic_logger - INFO
....Order[46] {Update - Adjusting order: item_count, amount_total} id: 46, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [240.0000000000-->] 90.0000000000, order_status: Started, item_count:  [2-->] 1, created_by: sam  row: 0x10fcfa210  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,179 - logic_logger - INFO
......Customer[42] {Update - Adjusting customer: balance} id: 42, name: Customer 225429153225, balance:  [240.0000000000-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc485d0  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,179 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a8b0, at=22:54:29.180, user=sam, request=DELETE /api/Item/46/)   										 - 2026-12-27 22:54:29,180 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a8b0, at=22:54:29.181, user=sam, request=DELETE /api/Item/46/)   										 - 2026-12-27 22:54:29,181 - logic_logger - INFO
....Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [240.0000000000-->] 90.0000000000, order_status: Started, item_count:  [2-->] 1, created_by: sam  row: 0x10fcfa210  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,181 - logic_logger - INFO
....Order[46] {AfterFlush Event} id: 46, notes: behave test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [240.0000000000-->] 90.0000000000, order_status: Started, item_count:  [2-->] 1, created_by: sam  row: 0x10fcfa210  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,181 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submitting an empty Order is refused ✅ (0.02 s)
&emsp;  Scenario: Submitting an empty Order is refused  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an empty Order  
&emsp;&emsp;    When sam submits the Order  
&emsp;&emsp;    Then the request is refused with "needs at least one Item"  
&emsp;&emsp;    And the Order status is "Started"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submitting an empty Order is refused
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Constraint Order.at_least_one_item  
    6. State Rule Order.order_status (action: order_action)  
    7. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  SysTaskOrderFulfillment  
    8. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    9. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    10. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    11. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    12. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    14. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    15. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
```
**Logic Log** in Scenario: Submitting an empty Order is refused (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b570, at=22:54:29.189, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,189 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10ec2b6b0  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,189 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10ec2b6b0  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,189 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10ec2b6b0  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,189 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10ec2b6b0  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,190 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b570, at=22:54:29.190, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,190 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b570, at=22:54:29.190, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,190 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10ec2b6b0  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,190 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10ec2b6b0  session: 0x10f99b570  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,190 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a690, at=22:54:29.194, user=sam, request=POST /api/Order/47/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,194 - logic_logger - INFO
..Order[47] {Update - client} id: 47, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9ff70  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,194 - logic_logger - INFO
..Order[47] {State order_status: Started --submit--> Ready to Ship} id: 47, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status:  [Started-->] Ready to Ship, item_count: 0, created_by: sam  row: 0x10fc9ff70  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,194 - logic_logger - INFO
..Order[47] {Constraint Failure (collected) (Order.at_least_one_item): Order 47 needs at least one Item to be submitted} id: 47, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status:  [Started-->] Ready to Ship, item_count: 0, created_by: sam  row: 0x10fc9ff70  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,194 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 47 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 47 is ready to ship, created_amount_total: 0E-10  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 47 is ready to ship, created_amount_total: 0E-10  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 47 is ready to ship, created_amount_total: 0E-10  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.196638, reason: Order 47 is ready to ship, created_amount_total: 0E-10  (+7 not shown)
..Order[47] {Constraint Failures (collected): 1} id: 47, notes: behave test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status:  [Started-->] Ready to Ship, item_count: 0, created_by: sam  row: 0x10fc9ff70  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,196 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submit under the threshold goes to the warehouse ✅ (0.04 s)
&emsp;  Scenario: Submit under the threshold goes to the warehouse  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    When sam submits the Order  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the Order status is "Ready to Ship"  
&emsp;&emsp;    And the Order has no approval task  
&emsp;&emsp;    And the fulfillment task is "Queued" for role "warehouse"  
&emsp;&emsp;    And the fulfillment task created_by is "sam"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submit under the threshold goes to the warehouse
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
```
**Logic Log** in Scenario: Submit under the threshold goes to the warehouse (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a8b0, at=22:54:29.205, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,205 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc9f750  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,205 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9f750  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,205 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9f750  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,205 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9f750  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,206 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a8b0, at=22:54:29.206, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,206 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a8b0, at=22:54:29.206, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,206 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9f750  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,206 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9f750  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,206 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b240, at=22:54:29.211, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,211 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 48, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fcec350  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,211 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 48, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fcec350  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,212 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 48, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fcec350  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,212 - logic_logger - INFO
....Order[48] {Update - Adjusting order: item_count, amount_total} id: 48, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfacb0  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,212 - logic_logger - INFO
......Customer[44] {Update - Adjusting customer: balance} id: 44, name: Customer 225429201666, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc2b850  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,212 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b240, at=22:54:29.214, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,214 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b240, at=22:54:29.214, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,214 - logic_logger - INFO
....Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfacb0  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,214 - logic_logger - INFO
....Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfacb0  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,214 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a470, at=22:54:29.217, user=sam, request=POST /api/Order/48/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,217 - logic_logger - INFO
..Order[48] {Update - client} id: 48, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcfa990  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,217 - logic_logger - INFO
..Order[48] {State order_status: Started --submit--> Ready to Ship} id: 48, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfa990  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,218 - logic_logger - INFO
....Item[47] {Update - Cascading order.order_status (,...)} id: 47, order_id: 48, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fb1e750  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,219 - logic_logger - INFO
....Item[47] {Prune Formula: amount [['quantity', 'unit_price']]} id: 47, order_id: 48, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fb1e750  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,219 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 48 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 48 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 48 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 48 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.220354, reason: Order 48 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a470, at=22:54:29.220, user=sam, request=POST /api/Order/48/submit)   										 - 2026-12-27 22:54:29,220 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a470, at=22:54:29.221, user=sam, request=POST /api/Order/48/submit)   										 - 2026-12-27 22:54:29,221 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfa990  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,221 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: behave test, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfa990  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,221 - logic_logger - INFO
....SysTaskOrderFulfillment[9] {AfterFlush Event} id: 9, order_id: 48, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.220354, reason: Order 48 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submit at exactly the threshold goes to the warehouse ✅ (0.03 s)
&emsp;  Scenario: Submit at exactly the threshold goes to the warehouse  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 5 Egyptian Cotton Sheets  
&emsp;&emsp;    When sam submits the Order  
&emsp;&emsp;    Then the Order amount_total is 1000  
&emsp;&emsp;    And the Order status is "Ready to Ship"  
&emsp;&emsp;    And the Order has no approval task  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submit at exactly the threshold goes to the warehouse
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
```
**Logic Log** in Scenario: Submit at exactly the threshold goes to the warehouse (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a8b0, at=22:54:29.242, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,242 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fcf8b90  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,242 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fcf8b90  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,242 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fcf8b90  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,242 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcf8b90  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,242 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a8b0, at=22:54:29.243, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,243 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a8b0, at=22:54:29.243, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,243 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcf8b90  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,243 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcf8b90  session: 0x10f99a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,243 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a250, at=22:54:29.248, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,248 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 49, product_id: 6, quantity: 5, amount: None, unit_price: None  row: 0x10fc48d50  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,248 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 49, product_id: 6, quantity: 5, amount: None, unit_price: 200.0000000000  row: 0x10fc48d50  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,248 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 49, product_id: 6, quantity: 5, amount: 1000.0000000000, unit_price: 200.0000000000  row: 0x10fc48d50  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,249 - logic_logger - INFO
....Order[49] {Update - Adjusting order: item_count, amount_total} id: 49, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9f390  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,249 - logic_logger - INFO
......Customer[45] {Update - Adjusting customer: balance} id: 45, name: Customer 225429237960, balance:  [0E-10-->] 1000.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc946d0  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,249 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a250, at=22:54:29.250, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,250 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a250, at=22:54:29.251, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,251 - logic_logger - INFO
....Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9f390  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,251 - logic_logger - INFO
....Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9f390  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,251 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f998c00, at=22:54:29.254, user=sam, request=POST /api/Order/49/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,254 - logic_logger - INFO
..Order[49] {Update - client} id: 49, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc9f570  session: 0x10f998c00  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,254 - logic_logger - INFO
..Order[49] {State order_status: Started --submit--> Ready to Ship} id: 49, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9f570  session: 0x10f998c00  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,255 - logic_logger - INFO
....Item[48] {Update - Cascading order.order_status (,...)} id: 48, order_id: 49, product_id: 6, quantity: 5, amount: 1000.0000000000, unit_price: 200.0000000000  row: 0x10fb1d9d0  session: 0x10f998c00  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,256 - logic_logger - INFO
....Item[48] {Prune Formula: amount [['quantity', 'unit_price']]} id: 48, order_id: 49, product_id: 6, quantity: 5, amount: 1000.0000000000, unit_price: 200.0000000000  row: 0x10fb1d9d0  session: 0x10f998c00  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,256 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 49 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 49 is ready to ship, created_amount_total: 1000.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 49 is ready to ship, created_amount_total: 1000.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 49 is ready to ship, created_amount_total: 1000.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.257285, reason: Order 49 is ready to ship, created_amount_total: 1000.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f998c00, at=22:54:29.257, user=sam, request=POST /api/Order/49/submit)   										 - 2026-12-27 22:54:29,257 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f998c00, at=22:54:29.258, user=sam, request=POST /api/Order/49/submit)   										 - 2026-12-27 22:54:29,258 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9f570  session: 0x10f998c00  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,258 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: behave test, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 1000.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9f570  session: 0x10f998c00  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,258 - logic_logger - INFO
....SysTaskOrderFulfillment[10] {AfterFlush Event} id: 10, order_id: 49, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.257285, reason: Order 49 is ready to ship, created_amount_total: 1000.0000000000  (+5 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: The warehouse ships the Order ✅ (0.05 s)
&emsp;  Scenario: The warehouse ships the Order  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    When wes presses ship on the fulfillment task  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the fulfillment task is "Shipped" for role "warehouse"  
&emsp;&emsp;    And the fulfillment task decided_by is "wes"  
&emsp;&emsp;    And the Order status is "Shipped"  
&emsp;&emsp;    And the Order date_shipped is today  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: The warehouse ships the Order
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    20. RowEvent SysTaskOrderFulfillment._ship_the_order() name: ship_the_order  
```
**Logic Log** in Scenario: The warehouse ships the Order (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f999bf0, at=22:54:29.271, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,271 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10f9da990  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,271 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10f9da990  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,271 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10f9da990  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,271 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10f9da990  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,272 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999bf0, at=22:54:29.272, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,272 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999bf0, at=22:54:29.273, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,273 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10f9da990  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,273 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10f9da990  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,273 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b790, at=22:54:29.278, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,278 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 50, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fb1dc50  session: 0x10f99b790  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,278 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 50, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fb1dc50  session: 0x10f99b790  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,278 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 50, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fb1dc50  session: 0x10f99b790  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,278 - logic_logger - INFO
....Order[50] {Update - Adjusting order: item_count, amount_total} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9f4d0  session: 0x10f99b790  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,278 - logic_logger - INFO
......Customer[46] {Update - Adjusting customer: balance} id: 46, name: Customer 225429267656, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc960d0  session: 0x10f99b790  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,279 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b790, at=22:54:29.280, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,280 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b790, at=22:54:29.281, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,281 - logic_logger - INFO
....Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9f4d0  session: 0x10f99b790  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,281 - logic_logger - INFO
....Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9f4d0  session: 0x10f99b790  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,281 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:29.284, user=sam, request=POST /api/Order/50/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,284 - logic_logger - INFO
..Order[50] {Update - client} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcfaad0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,284 - logic_logger - INFO
..Order[50] {State order_status: Started --submit--> Ready to Ship} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfaad0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,285 - logic_logger - INFO
....Item[49] {Update - Cascading order.order_status (,...)} id: 49, order_id: 50, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fcecb50  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,286 - logic_logger - INFO
....Item[49] {Prune Formula: amount [['quantity', 'unit_price']]} id: 49, order_id: 50, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fcecb50  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,286 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 50 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 50 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 50 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 50 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.286999, reason: Order 50 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a7a0, at=22:54:29.287, user=sam, request=POST /api/Order/50/submit)   										 - 2026-12-27 22:54:29,287 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a7a0, at=22:54:29.287, user=sam, request=POST /api/Order/50/submit)   										 - 2026-12-27 22:54:29,287 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfaad0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,287 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfaad0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,287 - logic_logger - INFO
....SysTaskOrderFulfillment[11] {AfterFlush Event} id: 11, order_id: 50, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.286999, reason: Order 50 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99af10, at=22:54:29.293, user=wes, request=POST /api/SysTaskOrderFulfillment/11/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,293 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[11] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+12 not shown)
..SysTaskOrderFulfillment[11] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[11] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.293710  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99af10, at=22:54:29.293, user=wes, request=POST /api/SysTaskOrderFulfillment/11/claim)   										 - 2026-12-27 22:54:29,293 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99af10, at=22:54:29.294, user=wes, request=POST /api/SysTaskOrderFulfillment/11/claim)   										 - 2026-12-27 22:54:29,294 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.293710  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a8b0, at=22:54:29.299, user=wes, request=POST /api/SysTaskOrderFulfillment/11/ship) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,299 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[11] {State task_status: Claimed --ship--> Shipped} task_status:  [Claimed-->] Shipped  (+12 not shown)
..SysTaskOrderFulfillment[11] {Formula decided_by} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[11] {Formula decided_on} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-27 22:54:29.300095  (+10 not shown)
....Order[50] {Update - shipped by the warehouse} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9d8b0  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,300 - logic_logger - INFO
....Order[50] {State order_status: Ready to Ship --ship--> Shipped} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fc9d8b0  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,300 - logic_logger - INFO
....Order[50] {Formula date_shipped} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fc9d8b0  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,300 - logic_logger - INFO
......Customer[46] {Update - Adjusting customer: balance} id: 46, name: Customer 225429267656, balance:  [180.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc975d0  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,301 - logic_logger - INFO
......Item[49] {Update - Cascading order.order_status (,...)} id: 49, order_id: 50, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10f97fa50  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,302 - logic_logger - INFO
......Item[49] {Prune Formula: amount [['quantity', 'unit_price']]} id: 49, order_id: 50, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10f97fa50  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,302 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a8b0, at=22:54:29.302, user=wes, request=POST /api/SysTaskOrderFulfillment/11/ship)   										 - 2026-12-27 22:54:29,302 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a8b0, at=22:54:29.302, user=wes, request=POST /api/SysTaskOrderFulfillment/11/ship)   										 - 2026-12-27 22:54:29,302 - logic_logger - INFO
..SysTaskOrderFulfillment[11] {AfterFlush Event} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-27 22:54:29.300095  (+10 not shown)
....Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fc9d8b0  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,303 - logic_logger - INFO
....Order[50] {publish_kafka_message: topic='order_shipped', key={'id': 50}: saved in sys_outbox, not sent [Note: **Kafka not enabled**]} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fc9d8b0  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,303 - logic_logger - INFO
....Order[50] {AfterFlush Event} id: 50, notes: behave test, customer_id: 46, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fc9d8b0  session: 0x10f99a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,303 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Releasing a warehouse task puts it back in the queue ✅ (0.05 s)
&emsp;  Scenario: Releasing a warehouse task puts it back in the queue  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    And the fulfillment task claimed_by is "wes"  
&emsp;&emsp;    When wes presses release on the fulfillment task  
&emsp;&emsp;    Then the fulfillment task is "Queued" for role "warehouse"  
&emsp;&emsp;    And the fulfillment task claimed_by is "None"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Releasing a warehouse task puts it back in the queue
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
```
**Logic Log** in Scenario: Releasing a warehouse task puts it back in the queue (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b790, at=22:54:29.322, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,322 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc9f1b0  session: 0x10f99b790  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,322 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9f1b0  session: 0x10f99b790  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,322 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9f1b0  session: 0x10f99b790  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,322 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9f1b0  session: 0x10f99b790  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,323 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b790, at=22:54:29.323, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,323 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b790, at=22:54:29.323, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,323 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9f1b0  session: 0x10f99b790  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,323 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9f1b0  session: 0x10f99b790  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,323 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99af10, at=22:54:29.328, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,328 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 51, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fc94c50  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,328 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 51, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fc94c50  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,329 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 51, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fc94c50  session: 0x10f99af10  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,329 - logic_logger - INFO
....Order[51] {Update - Adjusting order: item_count, amount_total} id: 51, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf99f0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,329 - logic_logger - INFO
......Customer[47] {Update - Adjusting customer: balance} id: 47, name: Customer 225429318337, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fcef8d0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,329 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99af10, at=22:54:29.330, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,330 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99af10, at=22:54:29.331, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,331 - logic_logger - INFO
....Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf99f0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,331 - logic_logger - INFO
....Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf99f0  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,331 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a470, at=22:54:29.334, user=sam, request=POST /api/Order/51/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,334 - logic_logger - INFO
..Order[51] {Update - client} id: 51, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcfbb10  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,334 - logic_logger - INFO
..Order[51] {State order_status: Started --submit--> Ready to Ship} id: 51, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfbb10  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,335 - logic_logger - INFO
....Item[50] {Update - Cascading order.order_status (,...)} id: 50, order_id: 51, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fcef9d0  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,336 - logic_logger - INFO
....Item[50] {Prune Formula: amount [['quantity', 'unit_price']]} id: 50, order_id: 51, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fcef9d0  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,336 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 51 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 51 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 51 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 51 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.337248, reason: Order 51 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a470, at=22:54:29.337, user=sam, request=POST /api/Order/51/submit)   										 - 2026-12-27 22:54:29,337 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a470, at=22:54:29.337, user=sam, request=POST /api/Order/51/submit)   										 - 2026-12-27 22:54:29,337 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfbb10  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,337 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: behave test, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfbb10  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,337 - logic_logger - INFO
....SysTaskOrderFulfillment[12] {AfterFlush Event} id: 12, order_id: 51, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.337248, reason: Order 51 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b240, at=22:54:29.343, user=wes, request=POST /api/SysTaskOrderFulfillment/12/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,343 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[12] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+12 not shown)
..SysTaskOrderFulfillment[12] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[12] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.344003  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b240, at=22:54:29.344, user=wes, request=POST /api/SysTaskOrderFulfillment/12/claim)   										 - 2026-12-27 22:54:29,344 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b240, at=22:54:29.344, user=wes, request=POST /api/SysTaskOrderFulfillment/12/claim)   										 - 2026-12-27 22:54:29,344 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.344003  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a690, at=22:54:29.353, user=wes, request=POST /api/SysTaskOrderFulfillment/12/release) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,353 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[12] {State task_status: Claimed --release--> Queued} task_status:  [Claimed-->] Queued  (+12 not shown)
..SysTaskOrderFulfillment[12] {Formula claimed_by} task_status:  [Claimed-->] Queued, claimed_by:  [wes-->] None  (+11 not shown)
..SysTaskOrderFulfillment[12] {Formula claimed_on} task_status:  [Claimed-->] Queued, claimed_by:  [wes-->] None, claimed_on:  [2026-12-27 22:54:29.344003-->] None  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a690, at=22:54:29.354, user=wes, request=POST /api/SysTaskOrderFulfillment/12/release)   										 - 2026-12-27 22:54:29,354 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a690, at=22:54:29.354, user=wes, request=POST /api/SysTaskOrderFulfillment/12/release)   										 - 2026-12-27 22:54:29,354 - logic_logger - INFO
..SysTaskOrderFulfillment[12] {AfterFlush Event} task_status:  [Claimed-->] Queued, claimed_by:  [wes-->] None, claimed_on:  [2026-12-27 22:54:29.344003-->] None  (+10 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancelling a Ready to Ship Order withdraws its warehouse task ✅ (0.04 s)
&emsp;  Scenario: Cancelling a Ready to Ship Order withdraws its warehouse task  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When sam presses cancel on the Order  
&emsp;&emsp;    Then the Order status is "Cancelled"  
&emsp;&emsp;    And the fulfillment task is "Withdrawn" for role "warehouse"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Cancelling a Ready to Ship Order withdraws its warehouse task
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
    9. RowEvent Order._withdraw_open_tasks() name: withdraw_open_tasks  
  Item  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    12. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    15. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    18. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    19. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    20. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
```
**Logic Log** in Scenario: Cancelling a Ready to Ship Order withdraws its warehouse task (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99acf0, at=22:54:29.369, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,369 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc9f2f0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,369 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9f2f0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,369 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9f2f0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,369 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9f2f0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,370 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99acf0, at=22:54:29.370, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,370 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99acf0, at=22:54:29.370, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,370 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9f2f0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,370 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9f2f0  session: 0x10f99acf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,370 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:29.376, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,376 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 52, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fb1d8d0  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,376 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 52, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fb1d8d0  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,376 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 52, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fb1d8d0  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,376 - logic_logger - INFO
....Order[52] {Update - Adjusting order: item_count, amount_total} id: 52, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd50cd0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,376 - logic_logger - INFO
......Customer[48] {Update - Adjusting customer: balance} id: 48, name: Customer 225429365650, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fd29950  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,377 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a7a0, at=22:54:29.378, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,378 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a7a0, at=22:54:29.378, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,378 - logic_logger - INFO
....Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd50cd0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,378 - logic_logger - INFO
....Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd50cd0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,378 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b130, at=22:54:29.382, user=sam, request=POST /api/Order/52/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,382 - logic_logger - INFO
..Order[52] {Update - client} id: 52, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc9f930  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,382 - logic_logger - INFO
..Order[52] {State order_status: Started --submit--> Ready to Ship} id: 52, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9f930  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,383 - logic_logger - INFO
....Item[51] {Update - Cascading order.order_status (,...)} id: 51, order_id: 52, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fccb3d0  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,384 - logic_logger - INFO
....Item[51] {Prune Formula: amount [['quantity', 'unit_price']]} id: 51, order_id: 52, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fccb3d0  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,384 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 52 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 52 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 52 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 52 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.384990, reason: Order 52 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b130, at=22:54:29.385, user=sam, request=POST /api/Order/52/submit)   										 - 2026-12-27 22:54:29,385 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b130, at=22:54:29.385, user=sam, request=POST /api/Order/52/submit)   										 - 2026-12-27 22:54:29,385 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9f930  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,385 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9f930  session: 0x10f99b130  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,385 - logic_logger - INFO
....SysTaskOrderFulfillment[13] {AfterFlush Event} id: 13, order_id: 52, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.384990, reason: Order 52 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99af10, at=22:54:29.388, user=sam, request=POST /api/Order/52/cancel) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,388 - logic_logger - INFO
..Order[52] {Update - client} id: 52, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcf9770  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,388 - logic_logger - INFO
..Order[52] {State order_status: Ready to Ship --cancel--> Cancelled} id: 52, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Cancelled, item_count: 1, created_by: sam  row: 0x10fcf9770  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,389 - logic_logger - INFO
....Customer[48] {Update - Adjusting customer: balance} id: 48, name: Customer 225429365650, balance:  [180.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc28550  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,389 - logic_logger - INFO
....Item[51] {Update - Cascading order.order_status (,...)} id: 51, order_id: 52, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fcef550  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,390 - logic_logger - INFO
....Item[51] {Prune Formula: amount [['quantity', 'unit_price']]} id: 51, order_id: 52, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fcef550  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,390 - logic_logger - INFO
....SysTaskOrderFulfillment[13] {Update - Order cancelled}   (+13 not shown)
....SysTaskOrderFulfillment[13] {State task_status: Queued --withdraw--> Withdrawn} task_status:  [Queued-->] Withdrawn  (+12 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99af10, at=22:54:29.391, user=sam, request=POST /api/Order/52/cancel)   										 - 2026-12-27 22:54:29,391 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99af10, at=22:54:29.391, user=sam, request=POST /api/Order/52/cancel)   										 - 2026-12-27 22:54:29,391 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Cancelled, item_count: 1, created_by: sam  row: 0x10fcf9770  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,391 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: behave test, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Cancelled, item_count: 1, created_by: sam  row: 0x10fcf9770  session: 0x10f99af10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,392 - logic_logger - INFO
....SysTaskOrderFulfillment[13] {AfterFlush Event} task_status:  [Queued-->] Withdrawn  (+12 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: A shipped Order cannot be cancelled ✅ (0.05 s)
&emsp;  Scenario: A shipped Order cannot be cancelled  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    And wes presses ship on the fulfillment task  
&emsp;&emsp;    When sam presses cancel on the Order  
&emsp;&emsp;    Then the request is refused  
&emsp;&emsp;    And the Order status is "Shipped"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A shipped Order cannot be cancelled
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    20. RowEvent SysTaskOrderFulfillment._ship_the_order() name: ship_the_order  
```
**Logic Log** in Scenario: A shipped Order cannot be cancelled (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a470, at=22:54:29.404, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,404 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fcfadf0  session: 0x10f99a470  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,405 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fcfadf0  session: 0x10f99a470  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,405 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fcfadf0  session: 0x10f99a470  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,405 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfadf0  session: 0x10f99a470  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,405 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a470, at=22:54:29.405, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,405 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a470, at=22:54:29.406, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,406 - logic_logger - INFO
..Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfadf0  session: 0x10f99a470  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,406 - logic_logger - INFO
..Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfadf0  session: 0x10f99a470  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,406 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f9998c0, at=22:54:29.411, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,411 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 53, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fc2b8d0  session: 0x10f9998c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,411 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 53, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fc2b8d0  session: 0x10f9998c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,412 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 53, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fc2b8d0  session: 0x10f9998c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,412 - logic_logger - INFO
....Order[53] {Update - Adjusting order: item_count, amount_total} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd52170  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,412 - logic_logger - INFO
......Customer[49] {Update - Adjusting customer: balance} id: 49, name: Customer 225429400842, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fd2ac50  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,412 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f9998c0, at=22:54:29.413, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,413 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f9998c0, at=22:54:29.414, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,414 - logic_logger - INFO
....Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd52170  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,414 - logic_logger - INFO
....Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd52170  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,414 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f998d10, at=22:54:29.418, user=sam, request=POST /api/Order/53/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,418 - logic_logger - INFO
..Order[53] {Update - client} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc9d3b0  session: 0x10f998d10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,418 - logic_logger - INFO
..Order[53] {State order_status: Started --submit--> Ready to Ship} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9d3b0  session: 0x10f998d10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,419 - logic_logger - INFO
....Item[52] {Update - Cascading order.order_status (,...)} id: 52, order_id: 53, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd2bad0  session: 0x10f998d10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,420 - logic_logger - INFO
....Item[52] {Prune Formula: amount [['quantity', 'unit_price']]} id: 52, order_id: 53, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd2bad0  session: 0x10f998d10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,420 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 53 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 53 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 53 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 53 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.420981, reason: Order 53 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f998d10, at=22:54:29.421, user=sam, request=POST /api/Order/53/submit)   										 - 2026-12-27 22:54:29,421 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f998d10, at=22:54:29.421, user=sam, request=POST /api/Order/53/submit)   										 - 2026-12-27 22:54:29,421 - logic_logger - INFO
..Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9d3b0  session: 0x10f998d10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,421 - logic_logger - INFO
..Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9d3b0  session: 0x10f998d10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,421 - logic_logger - INFO
....SysTaskOrderFulfillment[14] {AfterFlush Event} id: 14, order_id: 53, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.420981, reason: Order 53 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b790, at=22:54:29.427, user=wes, request=POST /api/SysTaskOrderFulfillment/14/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,427 - logic_logger - INFO
..SysTaskOrderFulfillment[14] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[14] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+12 not shown)
..SysTaskOrderFulfillment[14] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[14] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.428045  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b790, at=22:54:29.428, user=wes, request=POST /api/SysTaskOrderFulfillment/14/claim)   										 - 2026-12-27 22:54:29,428 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b790, at=22:54:29.428, user=wes, request=POST /api/SysTaskOrderFulfillment/14/claim)   										 - 2026-12-27 22:54:29,428 - logic_logger - INFO
..SysTaskOrderFulfillment[14] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.428045  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a470, at=22:54:29.434, user=wes, request=POST /api/SysTaskOrderFulfillment/14/ship) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,434 - logic_logger - INFO
..SysTaskOrderFulfillment[14] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[14] {State task_status: Claimed --ship--> Shipped} task_status:  [Claimed-->] Shipped  (+12 not shown)
..SysTaskOrderFulfillment[14] {Formula decided_by} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[14] {Formula decided_on} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-27 22:54:29.434732  (+10 not shown)
....Order[53] {Update - shipped by the warehouse} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Ready to Ship, item_count: 1, created_by: sam  row: 0x10fd527b0  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,435 - logic_logger - INFO
....Order[53] {State order_status: Ready to Ship --ship--> Shipped} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fd527b0  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,436 - logic_logger - INFO
....Order[53] {Formula date_shipped} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fd527b0  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,436 - logic_logger - INFO
......Customer[49] {Update - Adjusting customer: balance} id: 49, name: Customer 225429400842, balance:  [180.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fd2b0d0  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,436 - logic_logger - INFO
......Item[52] {Update - Cascading order.order_status (,...)} id: 52, order_id: 53, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd28ad0  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,437 - logic_logger - INFO
......Item[52] {Prune Formula: amount [['quantity', 'unit_price']]} id: 52, order_id: 53, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd28ad0  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,437 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a470, at=22:54:29.437, user=wes, request=POST /api/SysTaskOrderFulfillment/14/ship)   										 - 2026-12-27 22:54:29,437 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a470, at=22:54:29.438, user=wes, request=POST /api/SysTaskOrderFulfillment/14/ship)   										 - 2026-12-27 22:54:29,438 - logic_logger - INFO
..SysTaskOrderFulfillment[14] {AfterFlush Event} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] wes, decided_on:  [None-->] 2026-12-27 22:54:29.434732  (+10 not shown)
....Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fd527b0  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,438 - logic_logger - INFO
....Order[53] {publish_kafka_message: topic='order_shipped', key={'id': 53}: saved in sys_outbox, not sent [Note: **Kafka not enabled**]} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fd527b0  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,438 - logic_logger - INFO
....Order[53] {AfterFlush Event} id: 53, notes: behave test, customer_id: 49, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fd527b0  session: 0x10f99a470  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,438 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A submitted Order's Items cannot change ✅ (0.03 s)
&emsp;  Scenario: A submitted Order's Items cannot change  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When sam changes the Item quantity to 3  
&emsp;&emsp;    Then the request is refused with "cannot change"  
&emsp;&emsp;    And the Order amount_total is 180  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: A submitted Order's Items cannot be swapped for the same total ✅ (0.03 s)
&emsp;  Scenario: A submitted Order's Items cannot be swapped for the same total  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 3 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When sam swaps the Item for 5 Widget  
&emsp;&emsp;    Then the request is refused with "its Items cannot change"  
&emsp;&emsp;    And the Order amount_total is 450  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: A submitted Order's Customer cannot change ✅ (0.03 s)
&emsp;  Scenario: A submitted Order's Customer cannot change  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And a second new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When sam moves the Order to the second Customer  
&emsp;&emsp;    Then the request is refused with "cannot change"  
&emsp;&emsp;    And the second Customer balance is 0  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: A submitted Order cannot be deleted ✅ (0.03 s)
&emsp;  Scenario: A submitted Order cannot be deleted  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When sam deletes the Order  
&emsp;&emsp;    Then the request is refused with "cannot change"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A submitted Order cannot be deleted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
    9. Constraint Order.locked_after_submit  
  Item  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    12. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    15. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    18. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    19. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
```
**Logic Log** in Scenario: A submitted Order cannot be deleted (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b130, at=22:54:29.543, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,543 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fcfb250  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,543 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fcfb250  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,543 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fcfb250  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,543 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfb250  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,544 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b130, at=22:54:29.544, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,544 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b130, at=22:54:29.544, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,544 - logic_logger - INFO
..Order[57] {AfterFlush Event} id: 57, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfb250  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,544 - logic_logger - INFO
..Order[57] {AfterFlush Event} id: 57, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfb250  session: 0x10f99b130  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,544 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b680, at=22:54:29.549, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,549 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 57, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fae0f50  session: 0x10f99b680  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,550 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 57, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fae0f50  session: 0x10f99b680  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,550 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 57, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fae0f50  session: 0x10f99b680  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,550 - logic_logger - INFO
....Order[57] {Update - Adjusting order: item_count, amount_total} id: 57, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf8870  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,550 - logic_logger - INFO
......Customer[54] {Update - Adjusting customer: balance} id: 54, name: Customer 225429539335, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fb1dd50  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,550 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b680, at=22:54:29.552, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,552 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b680, at=22:54:29.552, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,552 - logic_logger - INFO
....Order[57] {AfterFlush Event} id: 57, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf8870  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,552 - logic_logger - INFO
....Order[57] {AfterFlush Event} id: 57, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf8870  session: 0x10f99b680  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,552 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f998e20, at=22:54:29.556, user=sam, request=POST /api/Order/57/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,556 - logic_logger - INFO
..Order[57] {Update - client} id: 57, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcfaad0  session: 0x10f998e20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,556 - logic_logger - INFO
..Order[57] {State order_status: Started --submit--> Ready to Ship} id: 57, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfaad0  session: 0x10f998e20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,556 - logic_logger - INFO
....Item[56] {Update - Cascading order.order_status (,...)} id: 56, order_id: 57, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd28750  session: 0x10f998e20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,557 - logic_logger - INFO
....Item[56] {Prune Formula: amount [['quantity', 'unit_price']]} id: 56, order_id: 57, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd28750  session: 0x10f998e20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,557 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 57 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 57 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 57 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 57 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.558721, reason: Order 57 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f998e20, at=22:54:29.558, user=sam, request=POST /api/Order/57/submit)   										 - 2026-12-27 22:54:29,559 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f998e20, at=22:54:29.559, user=sam, request=POST /api/Order/57/submit)   										 - 2026-12-27 22:54:29,559 - logic_logger - INFO
..Order[57] {AfterFlush Event} id: 57, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfaad0  session: 0x10f998e20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,559 - logic_logger - INFO
..Order[57] {AfterFlush Event} id: 57, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfaad0  session: 0x10f998e20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,559 - logic_logger - INFO
....SysTaskOrderFulfillment[18] {AfterFlush Event} id: 18, order_id: 57, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.558721, reason: Order 57 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f999370, at=22:54:29.562, user=sam, request=DELETE /api/Order/57/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,562 - logic_logger - INFO
..Order[57] {Delete - client} id: 57, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc5dd10  session: 0x10f999370  ins_upd_dlt: dlt, initial: dlt - 2026-12-27 22:54:29,562 - logic_logger - INFO
....Customer[54] {Update - Adjusting customer: balance} id: 54, name: Customer 225429539335, balance:  [180.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fd2aed0  session: 0x10f999370  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,562 - logic_logger - INFO
..Order[57] {Constraint Failure (Order.locked_after_submit): Order 57 is Ready to Ship: what was submitted (customer, items, total) cannot change} id: 57, notes: behave test, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc5dd10  session: 0x10f999370  ins_upd_dlt: dlt, initial: dlt - 2026-12-27 22:54:29,563 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A Started Order can be deleted ✅ (0.01 s)
&emsp;  Scenario: A Started Order can be deleted  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an empty Order  
&emsp;&emsp;    When sam deletes the Order  
&emsp;&emsp;    Then the request is accepted  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A Started Order can be deleted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
```
**Logic Log** in Scenario: A Started Order can be deleted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b8a0, at=22:54:29.569, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,569 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc5f430  session: 0x10f99b8a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,569 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f430  session: 0x10f99b8a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,570 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f430  session: 0x10f99b8a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,570 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f430  session: 0x10f99b8a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,570 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b8a0, at=22:54:29.570, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,570 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b8a0, at=22:54:29.570, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,570 - logic_logger - INFO
..Order[58] {AfterFlush Event} id: 58, notes: behave test, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f430  session: 0x10f99b8a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,571 - logic_logger - INFO
..Order[58] {AfterFlush Event} id: 58, notes: behave test, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f430  session: 0x10f99b8a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,571 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b460, at=22:54:29.574, user=sam, request=DELETE /api/Order/58/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,574 - logic_logger - INFO
..Order[58] {Delete - client} id: 58, notes: behave test, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae6210  session: 0x10f99b460  ins_upd_dlt: dlt, initial: dlt - 2026-12-27 22:54:29,574 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b460, at=22:54:29.574, user=sam, request=DELETE /api/Order/58/)   										 - 2026-12-27 22:54:29,574 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b460, at=22:54:29.575, user=sam, request=DELETE /api/Order/58/)   										 - 2026-12-27 22:54:29,575 - logic_logger - INFO
..Order[58] {AfterFlush Event} id: 58, notes: behave test, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae6210  session: 0x10f99b460  ins_upd_dlt: dlt, initial: dlt - 2026-12-27 22:54:29,575 - logic_logger - INFO
..Order[58] {AfterFlush Event} id: 58, notes: behave test, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: 0E-10, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae6210  session: 0x10f99b460  ins_upd_dlt: dlt, initial: dlt - 2026-12-27 22:54:29,575 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Approving on the Order is refused ✅ (0.03 s)
&emsp;  Scenario: Approving on the Order is refused  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 8 Gadget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When sam sets the Order order_action to "approve"  
&emsp;&emsp;    Then the request is refused with "is done on its task"  
&emsp;&emsp;    And the Order status is "Awaiting Approval"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Approving on the Order is refused
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._request_approval() name: request_approval  
    9. Constraint Order.decided_on_task  
  Item  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderApproval  
    12. Derive SysTaskOrderApproval.created_on as Formula (set on when_condition) (5): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderApproval.claimed_on as Formula (set on when_condition) (7): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderApproval.claimed_by as Formula (set on when_condition) (6): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderApproval.escalated_on as Formula (set on when_condition) (3): escalating = lambda row: row.task_action == 'esca [...]  
    16. Derive SysTaskOrderApproval.decided_on as Formula (set on when_condition) (9): deciding = lambda row: row.task_action in ('appro [...]  
    17. Derive SysTaskOrderApproval.created_by as Formula (set on when_condition) (4): inserting = lambda row, logic_row: logic_row.is_i [...]  
    18. Derive SysTaskOrderApproval.assigned_role as Formula (set on when_condition) (1): routing = lambda row, logic_row: logic_row.is_ins [...]  
    19. Derive SysTaskOrderApproval.decided_amount_total as Formula (set on when_condition) (10): deciding = lambda row: row.task_action in ('appro [...]  
    20. Derive SysTaskOrderApproval.respond_by as Formula (set on when_condition) (2): routing = lambda row, logic_row: logic_row.is_ins [...]  
    21. Derive SysTaskOrderApproval.decided_by as Formula (set on when_condition) (8): deciding = lambda row: row.task_action in ('appro [...]  
    22. Derive SysTaskOrderApproval.created_amount_total as Copy(order.amount_total)  
```
**Logic Log** in Scenario: Approving on the Order is refused (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99bce0, at=22:54:29.581, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,581 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fae7570  session: 0x10f99bce0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,581 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fae7570  session: 0x10f99bce0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,581 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fae7570  session: 0x10f99bce0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,581 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae7570  session: 0x10f99bce0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,582 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99bce0, at=22:54:29.582, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,582 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99bce0, at=22:54:29.582, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,582 - logic_logger - INFO
..Order[59] {AfterFlush Event} id: 59, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae7570  session: 0x10f99bce0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,582 - logic_logger - INFO
..Order[59] {AfterFlush Event} id: 59, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fae7570  session: 0x10f99bce0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,582 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99bbd0, at=22:54:29.589, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,589 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 59, product_id: 1, quantity: 8, amount: None, unit_price: None  row: 0x10fc2add0  session: 0x10f99bbd0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,589 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 59, product_id: 1, quantity: 8, amount: None, unit_price: 150.0000000000  row: 0x10fc2add0  session: 0x10f99bbd0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,589 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 59, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fc2add0  session: 0x10f99bbd0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,589 - logic_logger - INFO
....Order[59] {Update - Adjusting order: item_count, amount_total} id: 59, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9fc50  session: 0x10f99bbd0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,589 - logic_logger - INFO
......Customer[56] {Update - Adjusting customer: balance} id: 56, name: Customer 225429577455, balance:  [0E-10-->] 1200.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fb1c1d0  session: 0x10f99bbd0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,590 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99bbd0, at=22:54:29.591, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,591 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99bbd0, at=22:54:29.592, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,592 - logic_logger - INFO
....Order[59] {AfterFlush Event} id: 59, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9fc50  session: 0x10f99bbd0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,592 - logic_logger - INFO
....Order[59] {AfterFlush Event} id: 59, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1200.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9fc50  session: 0x10f99bbd0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,592 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b240, at=22:54:29.595, user=sam, request=POST /api/Order/59/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,595 - logic_logger - INFO
..Order[59] {Update - client} id: 59, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc5ecb0  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,596 - logic_logger - INFO
..Order[59] {State order_status: Started --submit [needs_approval]--> Awaiting Approval} id: 59, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5ecb0  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,596 - logic_logger - INFO
....Item[57] {Update - Cascading order.order_status (,...)} id: 57, order_id: 59, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1ec50  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,597 - logic_logger - INFO
....Item[57] {Prune Formula: amount [['quantity', 'unit_price']]} id: 57, order_id: 59, product_id: 1, quantity: 8, amount: 1200.0000000000, unit_price: 150.0000000000  row: 0x10fb1ec50  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,597 - logic_logger - INFO
....SysTaskOrderApproval[None] {server_defaults: task_status } task_status: Queued  (+15 not shown)
....SysTaskOrderApproval[None] {Insert - approval requested} task_status: Queued, reason: Order 59 for 1,200.00 is over the approval threshold  (+14 not shown)
....SysTaskOrderApproval[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 59 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+13 not shown)
....SysTaskOrderApproval[None] {Formula assigned_role} task_status: Queued, assigned_role: sales_manager, reason: Order 59 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+12 not shown)
....SysTaskOrderApproval[None] {Formula respond_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:29.598569, reason: Order 59 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+11 not shown)
....SysTaskOrderApproval[None] {Formula created_by} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:29.598569, created_by: sam, reason: Order 59 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+10 not shown)
....SysTaskOrderApproval[None] {Formula created_on} task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:29.598569, created_by: sam, created_on: 2026-12-27 22:54:29.598759, reason: Order 59 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+9 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b240, at=22:54:29.599, user=sam, request=POST /api/Order/59/submit)   										 - 2026-12-27 22:54:29,599 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b240, at=22:54:29.599, user=sam, request=POST /api/Order/59/submit)   										 - 2026-12-27 22:54:29,599 - logic_logger - INFO
..Order[59] {AfterFlush Event} id: 59, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5ecb0  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,599 - logic_logger - INFO
..Order[59] {AfterFlush Event} id: 59, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Started-->] Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5ecb0  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,599 - logic_logger - INFO
....SysTaskOrderApproval[20] {AfterFlush Event} id: 20, order_id: 59, task_status: Queued, assigned_role: sales_manager, respond_by: 2026-12-29 22:54:29.598569, created_by: sam, created_on: 2026-12-27 22:54:29.598759, reason: Order 59 for 1,200.00 is over the approval threshold, created_amount_total: 1200.0000000000  (+7 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f999bf0, at=22:54:29.602, user=sam, request=PATCH /api/Order/59/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,602 - logic_logger - INFO
..Order[59] {Update - client} id: 59, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status: Awaiting Approval, item_count: 1, created_by: sam  row: 0x10fc5d1d0  session: 0x10f999bf0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,602 - logic_logger - INFO
..Order[59] {State order_status: Awaiting Approval --approve--> Ready to Ship} id: 59, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc5d1d0  session: 0x10f999bf0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,603 - logic_logger - INFO
..Order[59] {Constraint Failure (Order.decided_on_task): Order 59: approve is done on its task, not on the Order} id: 59, notes: behave test, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 1200.0000000000, order_status:  [Awaiting Approval-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc5d1d0  session: 0x10f999bf0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,603 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Shipping on the Order is refused ✅ (0.03 s)
&emsp;  Scenario: Shipping on the Order is refused  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When wes sets the Order order_action to "ship"  
&emsp;&emsp;    Then the request is refused with "is done on its task"  
&emsp;&emsp;    And the Order status is "Ready to Ship"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping on the Order is refused
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
    9. Constraint Order.decided_on_task  
  Item  
    10. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    12. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    13. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    14. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    15. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    16. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    18. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    19. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
```
**Logic Log** in Scenario: Shipping on the Order is refused (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a690, at=22:54:29.612, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,612 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fcf8370  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,612 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fcf8370  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,612 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fcf8370  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,612 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcf8370  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,612 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a690, at=22:54:29.612, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,612 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a690, at=22:54:29.613, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,613 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcf8370  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,613 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcf8370  session: 0x10f99a690  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,613 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999370, at=22:54:29.618, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,618 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 60, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fc969d0  session: 0x10f999370  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,618 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 60, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fc969d0  session: 0x10f999370  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,618 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 60, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fc969d0  session: 0x10f999370  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,619 - logic_logger - INFO
....Order[60] {Update - Adjusting order: item_count, amount_total} id: 60, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd525d0  session: 0x10f999370  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,619 - logic_logger - INFO
......Customer[57] {Update - Adjusting customer: balance} id: 57, name: Customer 225429608050, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fd2b3d0  session: 0x10f999370  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,619 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999370, at=22:54:29.620, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,620 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999370, at=22:54:29.621, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,621 - logic_logger - INFO
....Order[60] {AfterFlush Event} id: 60, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd525d0  session: 0x10f999370  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,621 - logic_logger - INFO
....Order[60] {AfterFlush Event} id: 60, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd525d0  session: 0x10f999370  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,621 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f998e20, at=22:54:29.624, user=sam, request=POST /api/Order/60/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,624 - logic_logger - INFO
..Order[60] {Update - client} id: 60, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcfadf0  session: 0x10f998e20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,625 - logic_logger - INFO
..Order[60] {State order_status: Started --submit--> Ready to Ship} id: 60, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfadf0  session: 0x10f998e20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,625 - logic_logger - INFO
....Item[58] {Update - Cascading order.order_status (,...)} id: 58, order_id: 60, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd2b4d0  session: 0x10f998e20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,626 - logic_logger - INFO
....Item[58] {Prune Formula: amount [['quantity', 'unit_price']]} id: 58, order_id: 60, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd2b4d0  session: 0x10f998e20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,626 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 60 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 60 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 60 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 60 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.627512, reason: Order 60 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f998e20, at=22:54:29.627, user=sam, request=POST /api/Order/60/submit)   										 - 2026-12-27 22:54:29,627 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f998e20, at=22:54:29.628, user=sam, request=POST /api/Order/60/submit)   										 - 2026-12-27 22:54:29,628 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfadf0  session: 0x10f998e20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,628 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfadf0  session: 0x10f998e20  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,628 - logic_logger - INFO
....SysTaskOrderFulfillment[19] {AfterFlush Event} id: 19, order_id: 60, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.627512, reason: Order 60 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:29.631, user=wes, request=PATCH /api/Order/60/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,631 - logic_logger - INFO
..Order[60] {Update - client} id: 60, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcfbf70  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,631 - logic_logger - INFO
..Order[60] {State order_status: Ready to Ship --ship--> Shipped} id: 60, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fcfbf70  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,631 - logic_logger - INFO
..Order[60] {Formula date_shipped} id: 60, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fcfbf70  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,631 - logic_logger - INFO
....Customer[57] {Update - Adjusting customer: balance} id: 57, name: Customer 225429608050, balance:  [180.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc96ad0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,631 - logic_logger - INFO
..Order[60] {Constraint Failure (Order.decided_on_task): Order 60: ship is done on its task, not on the Order} id: 60, notes: behave test, customer_id: 57, CreatedOn: None, date_shipped:  [None-->] 2026-12-27, amount_total: 180.0000000000, order_status:  [Ready to Ship-->] Shipped, item_count: 1, created_by: sam  row: 0x10fcfbf70  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,632 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Setting date_shipped directly is refused ✅ (0.02 s)
&emsp;  Scenario: Setting date_shipped directly is refused  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    When sam sets the Order date_shipped to "2026-12-01"  
&emsp;&emsp;    Then the request is refused with "set only by Ship"  
&emsp;&emsp;    And the Customer balance is 180  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Setting date_shipped directly is refused
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Constraint Order.date_shipped_by_ship  
  Item  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    9. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Setting date_shipped directly is refused (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f999bf0, at=22:54:29.640, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,641 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fcf9770  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,641 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fcf9770  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,641 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fcf9770  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,641 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcf9770  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,641 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999bf0, at=22:54:29.641, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,641 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999bf0, at=22:54:29.642, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,642 - logic_logger - INFO
..Order[61] {AfterFlush Event} id: 61, notes: behave test, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcf9770  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,642 - logic_logger - INFO
..Order[61] {AfterFlush Event} id: 61, notes: behave test, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcf9770  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,642 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a250, at=22:54:29.647, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,647 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 61, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fd298d0  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,647 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 61, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fd298d0  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,647 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 61, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd298d0  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,647 - logic_logger - INFO
....Order[61] {Update - Adjusting order: item_count, amount_total} id: 61, notes: behave test, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9ea30  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,648 - logic_logger - INFO
......Customer[58] {Update - Adjusting customer: balance} id: 58, name: Customer 225429636971, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fb1d8d0  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,648 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a250, at=22:54:29.649, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,649 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a250, at=22:54:29.650, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,650 - logic_logger - INFO
....Order[61] {AfterFlush Event} id: 61, notes: behave test, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9ea30  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,650 - logic_logger - INFO
....Order[61] {AfterFlush Event} id: 61, notes: behave test, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9ea30  session: 0x10f99a250  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,650 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b240, at=22:54:29.654, user=sam, request=PATCH /api/Order/61/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,654 - logic_logger - INFO
..Order[61] {Update - client} id: 61, notes: behave test, customer_id: 58, CreatedOn: None, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc9d590  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,654 - logic_logger - INFO
....Customer[58] {Update - Adjusting customer: balance} id: 58, name: Customer 225429636971, balance:  [180.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc28850  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,654 - logic_logger - INFO
..Order[61] {Constraint Failure (Order.date_shipped_by_ship): Order 61: date_shipped is set only by Ship} id: 61, notes: behave test, customer_id: 58, CreatedOn: None, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc9d590  session: 0x10f99b240  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,655 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A warehouse task cannot be posted directly ✅ (0.02 s)
&emsp;  Scenario: A warehouse task cannot be posted directly  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    When wes posts a fulfillment task for the Order  
&emsp;&emsp;    Then the request is refused with "created by the rules"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A warehouse task cannot be posted directly
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. Constraint SysTaskOrderFulfillment.withdraw_on_cancel  
    20. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
```
**Logic Log** in Scenario: A warehouse task cannot be posted directly (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99bac0, at=22:54:29.790, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,790 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc9ea30  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,791 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9ea30  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,791 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9ea30  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,791 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9ea30  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,791 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99bac0, at=22:54:29.791, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,791 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99bac0, at=22:54:29.792, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,792 - logic_logger - INFO
..Order[66] {AfterFlush Event} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9ea30  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,792 - logic_logger - INFO
..Order[66] {AfterFlush Event} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9ea30  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,792 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:29.797, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,797 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 66, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fc94f50  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,797 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 66, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fc94f50  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,797 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 66, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fc94f50  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,797 - logic_logger - INFO
....Order[66] {Update - Adjusting order: item_count, amount_total} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd50c30  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,797 - logic_logger - INFO
......Customer[63] {Update - Adjusting customer: balance} id: 63, name: Customer 225429786697, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10f97d350  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,798 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a7a0, at=22:54:29.799, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,799 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a7a0, at=22:54:29.800, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,800 - logic_logger - INFO
....Order[66] {AfterFlush Event} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd50c30  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,800 - logic_logger - INFO
....Order[66] {AfterFlush Event} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd50c30  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,800 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f9998c0, at=22:54:29.803, user=sam, request=POST /api/Order/66/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,803 - logic_logger - INFO
..Order[66] {Update - client} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc9f2f0  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,803 - logic_logger - INFO
..Order[66] {State order_status: Started --submit--> Ready to Ship} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9f2f0  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,804 - logic_logger - INFO
....Item[64] {Update - Cascading order.order_status (,...)} id: 64, order_id: 66, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd28550  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,805 - logic_logger - INFO
....Item[64] {Prune Formula: amount [['quantity', 'unit_price']]} id: 64, order_id: 66, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd28550  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,805 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 66 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 66 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 66 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 66 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.806379, reason: Order 66 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f9998c0, at=22:54:29.806, user=sam, request=POST /api/Order/66/submit)   										 - 2026-12-27 22:54:29,806 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f9998c0, at=22:54:29.807, user=sam, request=POST /api/Order/66/submit)   										 - 2026-12-27 22:54:29,807 - logic_logger - INFO
..Order[66] {AfterFlush Event} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9f2f0  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,807 - logic_logger - INFO
..Order[66] {AfterFlush Event} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9f2f0  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,807 - logic_logger - INFO
....SysTaskOrderFulfillment[23] {AfterFlush Event} id: 23, order_id: 66, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.806379, reason: Order 66 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a8b0, at=22:54:29.813, user=wes, request=PATCH /api/SysTaskOrderFulfillment/23/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,813 - logic_logger - INFO
..SysTaskOrderFulfillment[23] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[23] {State task_status: Queued --withdraw--> Withdrawn} task_status:  [Queued-->] Withdrawn  (+12 not shown)
..SysTaskOrderFulfillment[23] {Constraint Failure (SysTaskOrderFulfillment.withdraw_on_cancel): Task 23 is withdrawn only by cancelling its Order} task_status:  [Queued-->] Withdrawn  (+12 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only the warehouse can claim a warehouse task ✅ (0.03 s)
&emsp;  Scenario: Only the warehouse can claim a warehouse task  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When sam presses claim on the fulfillment task  
&emsp;&emsp;    Then the request is refused with "is for the warehouse team"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Only the warehouse can claim a warehouse task
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    20. Constraint SysTaskOrderFulfillment.claim_by_team  
```
**Logic Log** in Scenario: Only the warehouse can claim a warehouse task (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99a250, at=22:54:29.685, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,685 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fcfb9d0  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,685 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fcfb9d0  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,685 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fcfb9d0  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,685 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfb9d0  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,686 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a250, at=22:54:29.686, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,686 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a250, at=22:54:29.686, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,686 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: behave test, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfb9d0  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,686 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: behave test, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfb9d0  session: 0x10f99a250  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,686 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b8a0, at=22:54:29.692, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,692 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 63, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fb1d5d0  session: 0x10f99b8a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,692 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 63, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fb1d5d0  session: 0x10f99b8a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,692 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 63, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fb1d5d0  session: 0x10f99b8a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,692 - logic_logger - INFO
....Order[63] {Update - Adjusting order: item_count, amount_total} id: 63, notes: behave test, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd52350  session: 0x10f99b8a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,692 - logic_logger - INFO
......Customer[60] {Update - Adjusting customer: balance} id: 60, name: Customer 225429681499, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fd28050  session: 0x10f99b8a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,693 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b8a0, at=22:54:29.694, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,694 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b8a0, at=22:54:29.694, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,694 - logic_logger - INFO
....Order[63] {AfterFlush Event} id: 63, notes: behave test, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd52350  session: 0x10f99b8a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,694 - logic_logger - INFO
....Order[63] {AfterFlush Event} id: 63, notes: behave test, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd52350  session: 0x10f99b8a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,694 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a690, at=22:54:29.698, user=sam, request=POST /api/Order/63/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,698 - logic_logger - INFO
..Order[63] {Update - client} id: 63, notes: behave test, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fd50f50  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,698 - logic_logger - INFO
..Order[63] {State order_status: Started --submit--> Ready to Ship} id: 63, notes: behave test, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fd50f50  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,698 - logic_logger - INFO
....Item[61] {Update - Cascading order.order_status (,...)} id: 61, order_id: 63, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd2bcd0  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,699 - logic_logger - INFO
....Item[61] {Prune Formula: amount [['quantity', 'unit_price']]} id: 61, order_id: 63, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd2bcd0  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,699 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 63 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 63 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 63 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 63 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.700973, reason: Order 63 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a690, at=22:54:29.701, user=sam, request=POST /api/Order/63/submit)   										 - 2026-12-27 22:54:29,701 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a690, at=22:54:29.701, user=sam, request=POST /api/Order/63/submit)   										 - 2026-12-27 22:54:29,701 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: behave test, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fd50f50  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,701 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: behave test, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fd50f50  session: 0x10f99a690  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,701 - logic_logger - INFO
....SysTaskOrderFulfillment[20] {AfterFlush Event} id: 20, order_id: 63, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.700973, reason: Order 63 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b8a0, at=22:54:29.707, user=sam, request=POST /api/SysTaskOrderFulfillment/20/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,707 - logic_logger - INFO
..SysTaskOrderFulfillment[20] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[20] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+12 not shown)
..SysTaskOrderFulfillment[20] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] sam  (+11 not shown)
..SysTaskOrderFulfillment[20] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] sam, claimed_on:  [None-->] 2026-12-27 22:54:29.708055  (+10 not shown)
..SysTaskOrderFulfillment[20] {Constraint Failure (SysTaskOrderFulfillment.claim_by_team): Task 20 is for the warehouse team} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] sam, claimed_on:  [None-->] 2026-12-27 22:54:29.708055  (+10 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only the holder can ship ✅ (0.04 s)
&emsp;  Scenario: Only the holder can ship  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    When kim presses ship on the fulfillment task  
&emsp;&emsp;    Then the request is refused with "only the person who claimed it"  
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
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    20. Constraint SysTaskOrderFulfillment.act_by_holder  
```
**Logic Log** in Scenario: Only the holder can ship (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f9998c0, at=22:54:29.715, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,715 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fcfa350  session: 0x10f9998c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,715 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fcfa350  session: 0x10f9998c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,715 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fcfa350  session: 0x10f9998c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,715 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfa350  session: 0x10f9998c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,716 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f9998c0, at=22:54:29.716, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,716 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f9998c0, at=22:54:29.716, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,716 - logic_logger - INFO
..Order[64] {AfterFlush Event} id: 64, notes: behave test, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfa350  session: 0x10f9998c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,716 - logic_logger - INFO
..Order[64] {AfterFlush Event} id: 64, notes: behave test, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfa350  session: 0x10f9998c0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,716 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99bbd0, at=22:54:29.721, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,721 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 64, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fc978d0  session: 0x10f99bbd0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,721 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 64, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fc978d0  session: 0x10f99bbd0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,722 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 64, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fc978d0  session: 0x10f99bbd0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,722 - logic_logger - INFO
....Order[64] {Update - Adjusting order: item_count, amount_total} id: 64, notes: behave test, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9edf0  session: 0x10f99bbd0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,722 - logic_logger - INFO
......Customer[61] {Update - Adjusting customer: balance} id: 61, name: Customer 225429711254, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fd29ad0  session: 0x10f99bbd0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,722 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99bbd0, at=22:54:29.723, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,723 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99bbd0, at=22:54:29.724, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,724 - logic_logger - INFO
....Order[64] {AfterFlush Event} id: 64, notes: behave test, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9edf0  session: 0x10f99bbd0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,724 - logic_logger - INFO
....Order[64] {AfterFlush Event} id: 64, notes: behave test, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fc9edf0  session: 0x10f99bbd0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,724 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99b570, at=22:54:29.727, user=sam, request=POST /api/Order/64/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,727 - logic_logger - INFO
..Order[64] {Update - client} id: 64, notes: behave test, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fd504b0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,727 - logic_logger - INFO
..Order[64] {State order_status: Started --submit--> Ready to Ship} id: 64, notes: behave test, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fd504b0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,728 - logic_logger - INFO
....Item[62] {Update - Cascading order.order_status (,...)} id: 62, order_id: 64, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd2aad0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,729 - logic_logger - INFO
....Item[62] {Prune Formula: amount [['quantity', 'unit_price']]} id: 62, order_id: 64, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd2aad0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,729 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 64 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 64 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 64 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 64 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.730647, reason: Order 64 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b570, at=22:54:29.730, user=sam, request=POST /api/Order/64/submit)   										 - 2026-12-27 22:54:29,730 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b570, at=22:54:29.731, user=sam, request=POST /api/Order/64/submit)   										 - 2026-12-27 22:54:29,731 - logic_logger - INFO
..Order[64] {AfterFlush Event} id: 64, notes: behave test, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fd504b0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,731 - logic_logger - INFO
..Order[64] {AfterFlush Event} id: 64, notes: behave test, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fd504b0  session: 0x10f99b570  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,731 - logic_logger - INFO
....SysTaskOrderFulfillment[21] {AfterFlush Event} id: 21, order_id: 64, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.730647, reason: Order 64 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99bbd0, at=22:54:29.736, user=wes, request=POST /api/SysTaskOrderFulfillment/21/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,736 - logic_logger - INFO
..SysTaskOrderFulfillment[21] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[21] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+12 not shown)
..SysTaskOrderFulfillment[21] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[21] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.737452  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99bbd0, at=22:54:29.737, user=wes, request=POST /api/SysTaskOrderFulfillment/21/claim)   										 - 2026-12-27 22:54:29,737 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99bbd0, at=22:54:29.738, user=wes, request=POST /api/SysTaskOrderFulfillment/21/claim)   										 - 2026-12-27 22:54:29,738 - logic_logger - INFO
..SysTaskOrderFulfillment[21] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.737452  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b680, at=22:54:29.744, user=kim, request=POST /api/SysTaskOrderFulfillment/21/ship) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,744 - logic_logger - INFO
..SysTaskOrderFulfillment[21] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[21] {State task_status: Claimed --ship--> Shipped} task_status:  [Claimed-->] Shipped  (+12 not shown)
..SysTaskOrderFulfillment[21] {Formula decided_by} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] kim  (+11 not shown)
..SysTaskOrderFulfillment[21] {Formula decided_on} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] kim, decided_on:  [None-->] 2026-12-27 22:54:29.745214  (+10 not shown)
..SysTaskOrderFulfillment[21] {Constraint Failure (SysTaskOrderFulfillment.act_by_holder): Task 21: only the person who claimed it can ship it} task_status:  [Claimed-->] Shipped, decided_by:  [None-->] kim, decided_on:  [None-->] 2026-12-27 22:54:29.745214  (+10 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: The holder cannot be changed directly ✅ (0.04 s)
&emsp;  Scenario: The holder cannot be changed directly  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    When kim sets the fulfillment task claimed_by to "kim"  
&emsp;&emsp;    Then the request is refused with "change only by Claim and Release"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: The holder cannot be changed directly
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    20. Constraint SysTaskOrderFulfillment.holder_by_action  
```
**Logic Log** in Scenario: The holder cannot be changed directly (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b240, at=22:54:29.754, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,754 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc5c050  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,754 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5c050  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,754 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5c050  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,754 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5c050  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,755 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b240, at=22:54:29.755, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,755 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b240, at=22:54:29.755, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,755 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: behave test, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5c050  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,755 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: behave test, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5c050  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,755 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f998af0, at=22:54:29.761, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,761 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 65, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fa426d0  session: 0x10f998af0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,761 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 65, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fa426d0  session: 0x10f998af0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,761 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 65, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fa426d0  session: 0x10f998af0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,761 - logic_logger - INFO
....Order[65] {Update - Adjusting order: item_count, amount_total} id: 65, notes: behave test, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfbbb0  session: 0x10f998af0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,761 - logic_logger - INFO
......Customer[62] {Update - Adjusting customer: balance} id: 62, name: Customer 225429750526, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fd2b150  session: 0x10f998af0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,762 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f998af0, at=22:54:29.763, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,763 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f998af0, at=22:54:29.763, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,763 - logic_logger - INFO
....Order[65] {AfterFlush Event} id: 65, notes: behave test, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfbbb0  session: 0x10f998af0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,763 - logic_logger - INFO
....Order[65] {AfterFlush Event} id: 65, notes: behave test, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfbbb0  session: 0x10f998af0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,763 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99bce0, at=22:54:29.767, user=sam, request=POST /api/Order/65/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,767 - logic_logger - INFO
..Order[65] {Update - client} id: 65, notes: behave test, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcf85f0  session: 0x10f99bce0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,767 - logic_logger - INFO
..Order[65] {State order_status: Started --submit--> Ready to Ship} id: 65, notes: behave test, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcf85f0  session: 0x10f99bce0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,767 - logic_logger - INFO
....Item[63] {Update - Cascading order.order_status (,...)} id: 63, order_id: 65, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fb1fed0  session: 0x10f99bce0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,768 - logic_logger - INFO
....Item[63] {Prune Formula: amount [['quantity', 'unit_price']]} id: 63, order_id: 65, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fb1fed0  session: 0x10f99bce0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,769 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 65 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 65 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 65 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 65 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.769945, reason: Order 65 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99bce0, at=22:54:29.770, user=sam, request=POST /api/Order/65/submit)   										 - 2026-12-27 22:54:29,770 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99bce0, at=22:54:29.770, user=sam, request=POST /api/Order/65/submit)   										 - 2026-12-27 22:54:29,770 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: behave test, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcf85f0  session: 0x10f99bce0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,770 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: behave test, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcf85f0  session: 0x10f99bce0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,770 - logic_logger - INFO
....SysTaskOrderFulfillment[22] {AfterFlush Event} id: 22, order_id: 65, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.769945, reason: Order 65 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b8a0, at=22:54:29.776, user=wes, request=POST /api/SysTaskOrderFulfillment/22/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,776 - logic_logger - INFO
..SysTaskOrderFulfillment[22] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[22] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+12 not shown)
..SysTaskOrderFulfillment[22] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[22] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.777269  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99b8a0, at=22:54:29.777, user=wes, request=POST /api/SysTaskOrderFulfillment/22/claim)   										 - 2026-12-27 22:54:29,777 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b8a0, at=22:54:29.777, user=wes, request=POST /api/SysTaskOrderFulfillment/22/claim)   										 - 2026-12-27 22:54:29,777 - logic_logger - INFO
..SysTaskOrderFulfillment[22] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.777269  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f999e10, at=22:54:29.783, user=kim, request=PATCH /api/SysTaskOrderFulfillment/22/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,783 - logic_logger - INFO
..SysTaskOrderFulfillment[22] {Update - client} claimed_by:  [wes-->] kim  (+12 not shown)
..SysTaskOrderFulfillment[22] {Constraint Failure (SysTaskOrderFulfillment.holder_by_action): Task 22: who holds it and its team change only by Claim and Release} claimed_by:  [wes-->] kim  (+12 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: A warehouse task cannot be withdrawn directly ✅ (0.03 s)
&emsp;  Scenario: A warehouse task cannot be withdrawn directly  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When wes sets the fulfillment task task_action to "withdraw"  
&emsp;&emsp;    Then the request is refused with "withdrawn only by cancelling"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A warehouse task cannot be withdrawn directly
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. Constraint SysTaskOrderFulfillment.withdraw_on_cancel  
    20. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
```
**Logic Log** in Scenario: A warehouse task cannot be withdrawn directly (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99bac0, at=22:54:29.790, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,790 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc9ea30  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,791 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9ea30  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,791 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc9ea30  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,791 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9ea30  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,791 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99bac0, at=22:54:29.791, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,791 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99bac0, at=22:54:29.792, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,792 - logic_logger - INFO
..Order[66] {AfterFlush Event} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9ea30  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,792 - logic_logger - INFO
..Order[66] {AfterFlush Event} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc9ea30  session: 0x10f99bac0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,792 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:29.797, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,797 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 66, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fc94f50  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,797 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 66, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fc94f50  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,797 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 66, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fc94f50  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,797 - logic_logger - INFO
....Order[66] {Update - Adjusting order: item_count, amount_total} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd50c30  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,797 - logic_logger - INFO
......Customer[63] {Update - Adjusting customer: balance} id: 63, name: Customer 225429786697, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10f97d350  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,798 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a7a0, at=22:54:29.799, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,799 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a7a0, at=22:54:29.800, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,800 - logic_logger - INFO
....Order[66] {AfterFlush Event} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd50c30  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,800 - logic_logger - INFO
....Order[66] {AfterFlush Event} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fd50c30  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,800 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f9998c0, at=22:54:29.803, user=sam, request=POST /api/Order/66/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,803 - logic_logger - INFO
..Order[66] {Update - client} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fc9f2f0  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,803 - logic_logger - INFO
..Order[66] {State order_status: Started --submit--> Ready to Ship} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9f2f0  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,804 - logic_logger - INFO
....Item[64] {Update - Cascading order.order_status (,...)} id: 64, order_id: 66, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd28550  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,805 - logic_logger - INFO
....Item[64] {Prune Formula: amount [['quantity', 'unit_price']]} id: 64, order_id: 66, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fd28550  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,805 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 66 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 66 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 66 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 66 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.806379, reason: Order 66 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f9998c0, at=22:54:29.806, user=sam, request=POST /api/Order/66/submit)   										 - 2026-12-27 22:54:29,806 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f9998c0, at=22:54:29.807, user=sam, request=POST /api/Order/66/submit)   										 - 2026-12-27 22:54:29,807 - logic_logger - INFO
..Order[66] {AfterFlush Event} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9f2f0  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,807 - logic_logger - INFO
..Order[66] {AfterFlush Event} id: 66, notes: behave test, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fc9f2f0  session: 0x10f9998c0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,807 - logic_logger - INFO
....SysTaskOrderFulfillment[23] {AfterFlush Event} id: 23, order_id: 66, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.806379, reason: Order 66 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a8b0, at=22:54:29.813, user=wes, request=PATCH /api/SysTaskOrderFulfillment/23/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,813 - logic_logger - INFO
..SysTaskOrderFulfillment[23] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[23] {State task_status: Queued --withdraw--> Withdrawn} task_status:  [Queued-->] Withdrawn  (+12 not shown)
..SysTaskOrderFulfillment[23] {Constraint Failure (SysTaskOrderFulfillment.withdraw_on_cancel): Task 23 is withdrawn only by cancelling its Order} task_status:  [Queued-->] Withdrawn  (+12 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: A warehouse task's record is kept ✅ (0.03 s)
&emsp;  Scenario: A warehouse task's record is kept  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When wes sets the fulfillment task created_by to "wes"  
&emsp;&emsp;    Then the request is refused with "record"  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: Who shipped cannot be set directly ✅ (0.03 s)
&emsp;  Scenario: Who shipped cannot be set directly  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    When wes sets the fulfillment task decided_by to "wes"  
&emsp;&emsp;    Then the request is refused with "set only by Ship"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Who shipped cannot be set directly
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. Constraint SysTaskOrderFulfillment.decision_by_action  
```
**Logic Log** in Scenario: Who shipped cannot be set directly (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f999bf0, at=22:54:29.850, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,850 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fcfacb0  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,850 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fcfacb0  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,850 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fcfacb0  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,850 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfacb0  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,851 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f999bf0, at=22:54:29.851, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,851 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999bf0, at=22:54:29.851, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,851 - logic_logger - INFO
..Order[68] {AfterFlush Event} id: 68, notes: behave test, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfacb0  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,852 - logic_logger - INFO
..Order[68] {AfterFlush Event} id: 68, notes: behave test, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fcfacb0  session: 0x10f999bf0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,852 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:29.857, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,857 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 68, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fc2b3d0  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,857 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 68, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fc2b3d0  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,857 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 68, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fc2b3d0  session: 0x10f99a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,857 - logic_logger - INFO
....Order[68] {Update - Adjusting order: item_count, amount_total} id: 68, notes: behave test, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfaad0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,857 - logic_logger - INFO
......Customer[65] {Update - Adjusting customer: balance} id: 65, name: Customer 225429846352, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fb1e5d0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,858 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99a7a0, at=22:54:29.859, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,859 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a7a0, at=22:54:29.859, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,859 - logic_logger - INFO
....Order[68] {AfterFlush Event} id: 68, notes: behave test, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfaad0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,859 - logic_logger - INFO
....Order[68] {AfterFlush Event} id: 68, notes: behave test, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcfaad0  session: 0x10f99a7a0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,859 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999e10, at=22:54:29.863, user=sam, request=POST /api/Order/68/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,863 - logic_logger - INFO
..Order[68] {Update - client} id: 68, notes: behave test, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcf94f0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,863 - logic_logger - INFO
..Order[68] {State order_status: Started --submit--> Ready to Ship} id: 68, notes: behave test, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcf94f0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,863 - logic_logger - INFO
....Item[66] {Update - Cascading order.order_status (,...)} id: 66, order_id: 68, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fc96c50  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,864 - logic_logger - INFO
....Item[66] {Prune Formula: amount [['quantity', 'unit_price']]} id: 66, order_id: 68, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fc96c50  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,864 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 68 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 68 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 68 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 68 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.865867, reason: Order 68 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f999e10, at=22:54:29.866, user=sam, request=POST /api/Order/68/submit)   										 - 2026-12-27 22:54:29,866 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999e10, at=22:54:29.866, user=sam, request=POST /api/Order/68/submit)   										 - 2026-12-27 22:54:29,866 - logic_logger - INFO
..Order[68] {AfterFlush Event} id: 68, notes: behave test, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcf94f0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,866 - logic_logger - INFO
..Order[68] {AfterFlush Event} id: 68, notes: behave test, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcf94f0  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,866 - logic_logger - INFO
....SysTaskOrderFulfillment[25] {AfterFlush Event} id: 25, order_id: 68, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.865867, reason: Order 68 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99b680, at=22:54:29.872, user=wes, request=PATCH /api/SysTaskOrderFulfillment/25/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,872 - logic_logger - INFO
..SysTaskOrderFulfillment[25] {Update - client} decided_by:  [None-->] wes  (+12 not shown)
..SysTaskOrderFulfillment[25] {Constraint Failure (SysTaskOrderFulfillment.decision_by_action): Task 25: who shipped it, and when, is set only by Ship} decided_by:  [None-->] wes  (+12 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only the holder writes the comment ✅ (0.04 s)
&emsp;  Scenario: Only the holder writes the comment  
&emsp;&emsp;    Given the Order to Cash process  
&emsp;&emsp;    And a new Customer with credit limit 5000  
&emsp;&emsp;    And sam places an Order of 2 Widget  
&emsp;&emsp;    And sam submits the Order  
&emsp;&emsp;    And wes presses claim on the fulfillment task  
&emsp;&emsp;    When kim sets the fulfillment task decision_comment to "mine now"  
&emsp;&emsp;    Then the request is refused with "only the person holding it"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Only the holder writes the comment
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled'))  
  Order  
    2. Derive Order.created_by as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.created_by, as_e [...]  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.date_shipped as Formula (set on when_condition) (2): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. State Rule Order.order_status (action: order_action)  
    8. RowEvent Order._send_to_warehouse() name: send_to_warehouse  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  SysTaskOrderFulfillment  
    11. Derive SysTaskOrderFulfillment.created_by as Formula (set on when_condition) (2): inserting = lambda row, logic_row: logic_row.is_i [...]  
    12. Derive SysTaskOrderFulfillment.claimed_on as Formula (set on when_condition) (5): holding = lambda row: row.task_action in ('claim' [...]  
    13. Derive SysTaskOrderFulfillment.decided_by as Formula (set on when_condition) (6): shipping = lambda row: row.task_action == 'ship'  
  [...]  
    14. Derive SysTaskOrderFulfillment.claimed_by as Formula (set on when_condition) (4): holding = lambda row: row.task_action in ('claim' [...]  
    15. Derive SysTaskOrderFulfillment.created_on as Formula (set on when_condition) (3): inserting = lambda row, logic_row: logic_row.is_i [...]  
    16. Derive SysTaskOrderFulfillment.assigned_role as Formula (set on when_condition) (1): inserting = lambda row, logic_row: logic_row.is_i [...]  
    17. Derive SysTaskOrderFulfillment.created_amount_total as Copy(order.amount_total)  
    18. Derive SysTaskOrderFulfillment.decided_on as Formula (set on when_condition) (7): shipping = lambda row: row.task_action == 'ship'  
    19. State Rule SysTaskOrderFulfillment.task_status (action: task_action)  
    20. Constraint SysTaskOrderFulfillment.comment_by_holder  
```
**Logic Log** in Scenario: Only the holder writes the comment (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f99b240, at=22:54:29.879, user=sam, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,879 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: None, order_status: None, item_count: None, created_by: None  row: 0x10fc5f250  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,880 - logic_logger - INFO
..Order[None] {server_defaults: order_status item_count } id: None, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: None, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f250  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,880 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count } id: None, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: None  row: 0x10fc5f250  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,880 - logic_logger - INFO
..Order[None] {Formula created_by} id: None, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f250  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,880 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f99b240, at=22:54:29.880, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,880 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99b240, at=22:54:29.881, user=sam, request=POST /api/Order/)   										 - 2026-12-27 22:54:29,881 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f250  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,881 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 0, order_status: Started, item_count: 0, created_by: sam  row: 0x10fc5f250  session: 0x10f99b240  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,881 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f998af0, at=22:54:29.886, user=sam, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,886 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 69, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10fc97c50  session: 0x10f998af0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,886 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 69, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10fc97c50  session: 0x10f998af0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,886 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 69, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fc97c50  session: 0x10f998af0  ins_upd_dlt: ins, initial: ins - 2026-12-27 22:54:29,886 - logic_logger - INFO
....Order[69] {Update - Adjusting order: item_count, amount_total} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf8870  session: 0x10f998af0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,886 - logic_logger - INFO
......Customer[66] {Update - Adjusting customer: balance} id: 66, name: Customer 225429875662, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10fc294d0  session: 0x10f998af0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,887 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f998af0, at=22:54:29.888, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,888 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f998af0, at=22:54:29.889, user=sam, request=POST /api/Item/)   										 - 2026-12-27 22:54:29,889 - logic_logger - INFO
....Order[69] {AfterFlush Event} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf8870  session: 0x10f998af0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,889 - logic_logger - INFO
....Order[69] {AfterFlush Event} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, order_status: Started, item_count:  [0-->] 1, created_by: sam  row: 0x10fcf8870  session: 0x10f998af0  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,889 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f999e10, at=22:54:29.892, user=sam, request=POST /api/Order/69/submit) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,892 - logic_logger - INFO
..Order[69] {Update - client} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status: Started, item_count: 1, created_by: sam  row: 0x10fcf8410  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,892 - logic_logger - INFO
..Order[69] {State order_status: Started --submit--> Ready to Ship} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcf8410  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,893 - logic_logger - INFO
....Item[67] {Update - Cascading order.order_status (,...)} id: 67, order_id: 69, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fb1fc50  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,894 - logic_logger - INFO
....Item[67] {Prune Formula: amount [['quantity', 'unit_price']]} id: 67, order_id: 69, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10fb1fc50  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,894 - logic_logger - INFO
....SysTaskOrderFulfillment[None] {server_defaults: task_status } task_status: Queued  (+12 not shown)
....SysTaskOrderFulfillment[None] {Insert - ready to ship} task_status: Queued, reason: Order 69 is ready to ship  (+11 not shown)
....SysTaskOrderFulfillment[None] {copy_rules for role: order - created_amount_total} task_status: Queued, reason: Order 69 is ready to ship, created_amount_total: 180.0000000000  (+10 not shown)
....SysTaskOrderFulfillment[None] {Formula assigned_role} task_status: Queued, assigned_role: warehouse, reason: Order 69 is ready to ship, created_amount_total: 180.0000000000  (+9 not shown)
....SysTaskOrderFulfillment[None] {Formula created_by} task_status: Queued, assigned_role: warehouse, created_by: sam, reason: Order 69 is ready to ship, created_amount_total: 180.0000000000  (+8 not shown)
....SysTaskOrderFulfillment[None] {Formula created_on} task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.895111, reason: Order 69 is ready to ship, created_amount_total: 180.0000000000  (+7 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f999e10, at=22:54:29.895, user=sam, request=POST /api/Order/69/submit)   										 - 2026-12-27 22:54:29,895 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f999e10, at=22:54:29.895, user=sam, request=POST /api/Order/69/submit)   										 - 2026-12-27 22:54:29,895 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcf8410  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,895 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: behave test, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 180.0000000000, order_status:  [Started-->] Ready to Ship, item_count: 1, created_by: sam  row: 0x10fcf8410  session: 0x10f999e10  ins_upd_dlt: upd, initial: upd - 2026-12-27 22:54:29,895 - logic_logger - INFO
....SysTaskOrderFulfillment[26] {AfterFlush Event} id: 26, order_id: 69, task_status: Queued, assigned_role: warehouse, created_by: sam, created_on: 2026-12-27 22:54:29.895111, reason: Order 69 is ready to ship, created_amount_total: 180.0000000000  (+5 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f99a7a0, at=22:54:29.901, user=wes, request=POST /api/SysTaskOrderFulfillment/26/claim) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,901 - logic_logger - INFO
..SysTaskOrderFulfillment[26] {Update - client}   (+13 not shown)
..SysTaskOrderFulfillment[26] {State task_status: Queued --claim--> Claimed} task_status:  [Queued-->] Claimed  (+12 not shown)
..SysTaskOrderFulfillment[26] {Formula claimed_by} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes  (+11 not shown)
..SysTaskOrderFulfillment[26] {Formula claimed_on} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.902061  (+10 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10f99a7a0, at=22:54:29.902, user=wes, request=POST /api/SysTaskOrderFulfillment/26/claim)   										 - 2026-12-27 22:54:29,902 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f99a7a0, at=22:54:29.902, user=wes, request=POST /api/SysTaskOrderFulfillment/26/claim)   										 - 2026-12-27 22:54:29,902 - logic_logger - INFO
..SysTaskOrderFulfillment[26] {AfterFlush Event} task_status:  [Queued-->] Claimed, claimed_by:  [None-->] wes, claimed_on:  [None-->] 2026-12-27 22:54:29.902061  (+10 not shown)


Logic Phase:		ROW LOGIC		(session=0x10f9998c0, at=22:54:29.908, user=kim, request=PATCH /api/SysTaskOrderFulfillment/26/) (sqlalchemy before_flush)			 - 2026-12-27 22:54:29,908 - logic_logger - INFO
..SysTaskOrderFulfillment[26] {Update - client} decision_comment:  [None-->] mine now  (+12 not shown)
..SysTaskOrderFulfillment[26] {Constraint Failure (SysTaskOrderFulfillment.comment_by_holder): Task 26: only the person holding it can write its comment} decision_comment:  [None-->] mine now  (+12 not shown)

```
</details>

&nbsp;&nbsp;  
samples/basic_demo_process/test/api_logic_server_behave/behave_run.py completed at December 27, 2026 22:54:29  
Behave run time: 2.149 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | January 01, 2027 17:02 |
| Generator | `requirements_traceability_report.py` 2.46 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 327c8cc6bec2) |
| Tests last ran | December 27, 2026 22:56; 7 files changed since |
| Project | basic_demo_process |
| Source commit | fa3ed1f2 (uncommitted changes) |
| Project created | December 27, 2026 22:20:51 |
| Requirement files read | `docs/requirements/app_integration/requirements.md` (sha256 82f5f12b)<br>`docs/requirements/check_credit/requirements.md` (sha256 0eeb7980)<br>`docs/requirements/order_approval/requirements.md` (sha256 524224cf)<br>`docs/requirements/order_fulfillment/requirements.md` (sha256 f8708549) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

