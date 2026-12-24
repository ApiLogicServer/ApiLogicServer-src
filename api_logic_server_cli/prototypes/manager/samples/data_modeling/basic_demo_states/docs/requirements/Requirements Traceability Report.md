# Requirements Traceability Report (RTR)

*Unlike most requirements documents, this one is derived from the running system, so it cannot drift from what the system does. That is possible because the logic is rules, not code: declarations you can read, enforced on every update. Each requirement is shown with the rules that implement it and the tests that prove it.*

<blockquote>

**About this system** _(from [readme.md](../../readme.md))_

<div style="float: right; width: 400px; margin: 0 0 0.5em 1.5em;" markdown>

```mermaid
---
title: "Lifecycle: Order Fulfillment (excerpt)"
---
stateDiagram-v2
    direction LR
    state "Discount Review" as DR
    Started --> Cancelled: cancel
    Started --> DR: submit [green]
    Started --> Submitted: submit
```

</div>

**What it is:** an order-to-cash system. Each Order has two states: fulfillment (Started → Discount Review → Submitted → Shipped, or Cancelled) and payment (Unpaid → Invoiced → Paid). Users press actions (Submit, Approve Discount, Ship, Pay); one rule checks each action and computes the next state, the other rules react (discount, credit check, can't ship until paid), and shipped Orders are published to Kafka.

**How it's created:** you paste one line into your AI assistant: `Create basic_demo_states from samples/prompts/basic_demo_states.prompt`. It starts from the basic demo database, adds the state and transition tables, security (a manager approves discounts) and the rules ([Creation](#creation)).

<div style="clear: both;"></div>

</blockquote>

&nbsp;


**Project:** basic_demo_states &nbsp;|&nbsp; **Generated:** December 24, 2026 09:19 &nbsp;|&nbsp; **Rules:** 26 &nbsp;|&nbsp; **Test scenarios:** 45 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.41

**Last test run:** December 24, 2026 09:19, took 1.4 s (0m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 4 requirements implemented; all tested; all 45 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 45 passed, 0 failed (December 24, 2026 09:19, 0m ago); took 1.4 s |
| Rules | 26 (24 declarative, 2 Python events) |
| Rule coverage | 25 of 26 rules ran in tests; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **7 to review** 🔴, 16 FYI 🟡: the assumptions the AI made beyond the requirements ([ad-libs.md](ad-libs.md)) |
| Security | enabled (Keycloak provider); 10 roles, 0 row-level grants |
| Messages and APIs | 0 Kafka topics in, 1 out; 0 HTTP endpoints |
| Kafka | simulated, no broker: messages are tested through /consume_debug; live delivery not verified |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._



&nbsp;

### What flows in and out

```mermaid
flowchart LR
    sys[["basic_demo_states<br/>26 rules, enforced at every commit"]]
    app("Admin App, JSON:API, agents") --> sys
    sys --> kout0[/"Kafka: order_shipping"/]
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
| Implementation not traced to a requirement | `security/declare_security.py` |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 45 passed, 0 failed; took 1.4 s |
| Scenarios with a logic log | 45 of 45 |
| Rules seen in at least one scenario's log | 25 of 26 (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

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
| Order To Cash | Place Order | Check Credit | [logic/logic_discovery/order_to_cash/place_order/check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) | 5 | ✅ 12 scenarios: 12 passed |
| Order To Cash | - | Notify Shipping | [logic/logic_discovery/order_to_cash/notify_shipping.py](../../logic/logic_discovery/order_to_cash/notify_shipping.py) | 1 | ✅ 3 scenarios: 3 passed |
| Order To Cash | - | Order Fulfillment | [logic/logic_discovery/order_to_cash/order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) | 17 | ✅ 26 scenarios: 26 passed |
| Order To Cash | - | Order Payment | [logic/logic_discovery/order_to_cash/order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py) | 2 | ✅ 4 scenarios: 4 passed |

</details>



&nbsp;

### Rule coverage by tests

**25 of 26 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when fulfillment_status == 'Shipped']` | Notify Shipping | 45: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +42 more |
| `Rule.state(column=Order.fulfillment_status, action="fulfillment_action", transitions=SysFulfillmentTransition, conditions={"green": lambda r` | Order Fulfillment | 22: Cancelling an Order removes it from the balance; Shipping an Order removes it from the balance; Shipping an Order publishes it; +19 more |
| `Order.green_quantity = sum(Item.quantity) where green == True` | Order Fulfillment | 44: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +41 more |
| `Item.green = copy of Product.green` | Order Fulfillment | 44: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +41 more |
| `Order.item_count = count(Item)` | Order Fulfillment | 44: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +41 more |
| `Order: item_count > 0` | Order Fulfillment | 11: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +8 more |
| `Order.date_submitted = datetime.datetime.now() set on fulfillment_action == 'submit'` | Order Fulfillment | 45: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +42 more |
| `Order: Security.current_user_has_role('manager')` | Order Fulfillment | 11: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +8 more |
| `Order.approved_by = Security.current_user_name() set on fulfillment_action == 'approve_discount'` | Order Fulfillment | 45: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +42 more |
| `Order.date_approved = datetime.datetime.now() set on fulfillment_action == 'approve_discount'` | Order Fulfillment | 45: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +42 more |
| `Order.discount_percent = SysConfig.current().green_discount_percent set on fulfillment_action == 'approve_discount'` | Order Fulfillment | 45: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +42 more |
| `Order: fulfillment_action == 'approve_discount' or (not discount_percent if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.discount_percent]))` | Order Fulfillment | 11: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +8 more |
| `Item.discount_percent = order.discount_percent if green == True else Decimal(0)` | Order Fulfillment | 44: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +41 more |
| `Order: payment_status == 'Paid'` | Order Fulfillment | 11: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +8 more |
| `Order.date_shipped = datetime.date.today() set on fulfillment_status == 'Shipped'` | Order Fulfillment | 45: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +42 more |
| `Order: fulfillment_action == 'ship' or (date_shipped is None if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.date_shipped]))` | Order Fulfillment | 11: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +8 more |
| `Order: logic_row.is_inserted() or (row if logic_row.is_deleted() else logic_row.old_row).fulfillment_status == 'Started' or logic_row.is_updated() and not logic_row.are_attributes_changed([Order.notes, Order.customer_id, Order.CreatedOn, Order.item_count])` | Order Fulfillment | 11: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +8 more |
| `Item: order.fulfillment_status == 'Started' or (not logic_row.is_inserted() and not logic_row.are_attributes_changed([Item.quantity, Item.product_id, Item.order_id]))` | Order Fulfillment | 1: Item quantity after Submit is rejected |
| `Rule.state(column=Order.payment_status, action="payment_action", transitions=SysPaymentTransition)` | Order Payment | 6: Shipping an Order removes it from the balance; Shipping an Order publishes it; A shipped Order is not published again; +3 more |
| `Order: fulfillment_status == 'Submitted'` | Order Payment | 11: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +8 more |
| `Customer: balance <= credit_limit` | Check Credit | 2: Order over credit is rejected; Quantity raised over credit is rejected |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None and fulfillment_status != 'Cancelled'` | Check Credit | 45: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +42 more |
| `Order.amount_total = sum(Item.amount)` | Check Credit | 44: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +41 more |
| `Item.amount = round2(D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100)` | Check Credit | 44: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +41 more |
| `Item.unit_price = copy of Product.unit_price` | Check Credit | 44: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +41 more |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |

</details>


_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**26 rules implement these requirements** (24 declarative, 2 Python events).

Each requirement below is shown with the rules that implement it. **The rules are what runs:** the engine enforces them on every change to the data, from every source (Admin App, API, messages), so they cannot be skipped. Read a requirement beside its rules, and you have traced it from business policy to the running system.

_Declarative rules are shown exactly as declared. Events are Python code: the report shows what each one says it does (its docstring), not an analysis of the code. Where a logic diagram is shown, click it to see how the rules connect._

<details markdown>
<summary>How to create the missing logic diagrams</summary>

Needs Graphviz (`brew install graphviz`). Tell your AI assistant:

```
create logic diagram for each requirement
```

or run this from the Manager root:

```
python <project>/docs/generators/logic_diagram_gv.py --each
```

Each diagram is saved under `docs/requirements/<name>/logic_diagrams/`. Then regenerate this report (`python requirements_traceability_report.py run`, from `test/api_logic_server_behave`).

</details>

&nbsp;


#### Check Credit

Process: Order To Cash

Use case: Place Order

Tests: ✅ 12 scenarios: 12 passed

```
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the unshipped, not Cancelled,
       Order amount_total
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price
    5. The Item unit_price is copied from the Product unit_price
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Customer: balance <= credit_limit` | constraint | declarative | Error: Customer balance ({row.balance}) exceeds credit limit ({row.credit_limit}) | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None and fulfillment_status != 'Cancelled'` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Order.amount_total = sum(Item.amount)` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Item.amount = round2(D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100)` | formula | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Item.unit_price = copy of Product.unit_price` | copy | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |

#### Notify Shipping

Process: Order To Cash

Tests: ✅ 3 scenarios: 3 passed

```
Process: Order to Cash

Notify Shipping:
    1. Publish the Order to Kafka topic 'order_shipping' when it is Shipped.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when fulfillment_status == 'Shipped']` | after_flush_row_event | event (Python) | (no docstring) | [notify_shipping.py](../../logic/logic_discovery/order_to_cash/notify_shipping.py) |

#### Order Fulfillment

Process: Order To Cash

Tests: ✅ 26 scenarios: 26 passed

```
Process: Order to Cash

Order Fulfillment: an Order transitions through fulfillment states,
by actions (buttons on the Order form)
    1. A new Order is Started.
    2. Submit: a Started Order goes to Discount Review if it has more than
       10 units of green Products, otherwise to Submitted.
       The Order must have at least one Item. Record when it was submitted.
    3. Approve Discount: a Discount Review Order goes to Submitted,
       and its green Items get a 10% discount.
       Only a manager may approve.
       Record who approved it (the user name) and when.
    4. Reject Discount: a Discount Review Order goes to Submitted,
       at full price.
       Only a manager may reject.
    5. Ship: a Submitted Order goes to Shipped, and sets date_shipped.
       It must be Paid first.
    6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.
    7. Once Submitted, the Order and its Items cannot be changed,
       except by these actions.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Rule.state(column=Order.fulfillment_status, action="fulfillment_action", transitions=SysFulfillmentTransition, conditions={"green": lambda r` | state | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.green_quantity = sum(Item.quantity) where green == True` | sum | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item.green = copy of Product.green` | copy | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.item_count = count(Item)` | count | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: item_count > 0` | constraint | declarative | Error: Order {row.id} must have at least one Item to submit | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.date_submitted = datetime.datetime.now() set on fulfillment_action == 'submit'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: Security.current_user_has_role('manager')` | constraint | declarative | Error: Only a manager may approve or reject a discount | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.approved_by = Security.current_user_name() set on fulfillment_action == 'approve_discount'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.date_approved = datetime.datetime.now() set on fulfillment_action == 'approve_discount'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.discount_percent = SysConfig.current().green_discount_percent set on fulfillment_action == 'approve_discount'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: fulfillment_action == 'approve_discount' or (not discount_percent if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.discount_percent]))` | constraint | declarative | Error: Order {row.id}: the discount is set only by Approve Discount | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item.discount_percent = order.discount_percent if green == True else Decimal(0)` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: payment_status == 'Paid'` | constraint | declarative | Error: Order {row.id} must be Paid before it ships (it is {row.payment_status}) | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.date_shipped = datetime.date.today() set on fulfillment_status == 'Shipped'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: fulfillment_action == 'ship' or (date_shipped is None if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.date_shipped]))` | constraint | declarative | Error: Order {row.id}: date_shipped is set only by Ship | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: logic_row.is_inserted() or (row if logic_row.is_deleted() else logic_row.old_row).fulfillment_status == 'Started' or logic_row.is_updated() and not logic_row.are_attributes_changed([Order.notes, Order.customer_id, Order.CreatedOn, Order.item_count])` | constraint | declarative | Error: Order {row.id} is {row.fulfillment_status}: it can be changed only by its actions | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item: order.fulfillment_status == 'Started' or (not logic_row.is_inserted() and not logic_row.are_attributes_changed([Item.quantity, Item.product_id, Item.order_id]))` | constraint | declarative | Error: Item {row.id}: its Order is no longer Started, so it can be changed only by the Order's actions | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |

**States: Order.fulfillment_status** (from [logic/logic_discovery/order_to_cash/order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py)). Declared by `Rule.state`, 9 transitions. submit is routed: the rules choose its target.

```mermaid
stateDiagram-v2
    state "Started" as s0
    state "Discount Review" as s1
    state "Submitted" as s2
    state "Shipped" as s3
    state "Cancelled" as s4
    [*] --> s0
    s0 --> s1 : submit [green]
    s0 --> s2 : submit
    s1 --> s2 : approve_discount
    s1 --> s2 : reject_discount
    s2 --> s3 : ship
    s0 --> s4 : cancel
    s1 --> s4 : cancel
    s2 --> s4 : cancel
    s3 --> [*]
    s4 --> [*]
```

#### Order Payment

Process: Order To Cash

Tests: ✅ 4 scenarios: 4 passed

```
Process: Order to Cash

Order Payment: an Order transitions through payment states,
by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced.
       It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Rule.state(column=Order.payment_status, action="payment_action", transitions=SysPaymentTransition)` | state | declarative |  | [order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py) |
| `Order: fulfillment_status == 'Submitted'` | constraint | declarative | Error: Order {row.id} must be Submitted before it is invoiced (it is {row.fulfillment_status}) | [order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py) |

**States: Order.payment_status** (from [logic/logic_discovery/order_to_cash/order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py)). Declared by `Rule.state`, 3 transitions.

```mermaid
stateDiagram-v2
    state "Unpaid" as s0
    state "Invoiced" as s1
    state "Paid" as s2
    [*] --> s0
    s0 --> s1 : invoice
    s1 --> s2 : pay
    s2 --> [*]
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
<summary>Show the 13 derived columns and their rules</summary>

| Table | Column | Rule | Definition |
|---|---|---|---|
| Order | green_quantity | sum | `Order.green_quantity = sum(Item.quantity) where green == True` |
| Item | green | copy | `Item.green = copy of Product.green` |
| Order | item_count | count | `Order.item_count = count(Item)` |
| Order | date_submitted | formula | `Order.date_submitted = datetime.datetime.now() set on fulfillment_action == 'submit'` |
| Order | approved_by | formula | `Order.approved_by = Security.current_user_name() set on fulfillment_action == 'approve_discount'` |
| Order | date_approved | formula | `Order.date_approved = datetime.datetime.now() set on fulfillment_action == 'approve_discount'` |
| Order | discount_percent | formula | `Order.discount_percent = SysConfig.current().green_discount_percent set on fulfillment_action == 'approve_discount'` |
| Item | discount_percent | formula | `Item.discount_percent = order.discount_percent if green == True else Decimal(0)` |
| Order | date_shipped | formula | `Order.date_shipped = datetime.date.today() set on fulfillment_status == 'Shipped'` |
| Customer | balance | sum | `Customer.balance = sum(Order.amount_total) where date_shipped is None and fulfillment_status != 'Cancelled'` |
| Order | amount_total | sum | `Order.amount_total = sum(Item.amount)` |
| Item | amount | formula | `Item.amount = round2(D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100)` |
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
| ⬅ out | Kafka | `order_shipping` | ⚠ message checked in the log, not on the topic | Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when fulfillment_status == 'Shipped'] - (no docstring) |  |  | Notify Shipping |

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

**✅ 45 scenarios: 45 passed, 0 failed; took 1.4 s** (from the last run, `logs/behave.log`).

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
- Notify Shipping
- Order Fulfillment
- Order Payment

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
<summary>Show the 45 scenarios, each with the rules it ran and its logic log</summary>


&nbsp;
&nbsp;

### Feature: Check Credit  

&nbsp;
&nbsp;

#### Scenario: Order within credit is accepted ✅ (0.06 s)
&emsp;  Scenario: Order within credit is accepted  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    When an Order "O1" for "C1" gets 5 "Part"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Order "O1" amount_total is 500.00  
&emsp;&emsp;    And Customer "C1" balance is 500.00  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order within credit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order within credit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x1099bfed0, at=09:19:28.850) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,850 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Order within credit is accepted, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109c6bba0  session: 0x1099bfed0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,850 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Order within credit is accepted, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6bba0  session: 0x1099bfed0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,850 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Order within credit is accepted, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6bba0  session: 0x1099bfed0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,851 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1099bfed0, at=09:19:28.852)   										 - 2026-12-24 09:19:28,852 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1099bfed0, at=09:19:28.853)   										 - 2026-12-24 09:19:28,853 - logic_logger - INFO
..Order[6] {AfterFlush Event} id: 6, notes: Order within credit is accepted, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6bba0  session: 0x1099bfed0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,853 - logic_logger - INFO
..Order[6] {AfterFlush Event} id: 6, notes: Order within credit is accepted, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6bba0  session: 0x1099bfed0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,853 - logic_logger - INFO
..Order[6] {AfterFlush Event} id: 6, notes: Order within credit is accepted, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6bba0  session: 0x1099bfed0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,853 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f8a0, at=09:19:28.867) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,867 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 6, product_id: 7, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109cf3110  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,867 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 6, product_id: 7, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109cf3110  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,868 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 6, product_id: 7, quantity: 5, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109cf3110  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,868 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 6, product_id: 7, quantity: 5, amount: 500.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109cf3110  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,868 - logic_logger - INFO
....Order[6] {Update - Adjusting order: item_count, amount_total} id: 6, notes: Order within credit is accepted, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,869 - logic_logger - INFO
......Customer[6] {Update - Adjusting customer: balance} id: 6, name: C1 Order within credit is accepte 1798132768822539000, balance:  [0E-10-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d027d0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,869 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f8a0, at=09:19:28.870)   										 - 2026-12-24 09:19:28,870 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f8a0, at=09:19:28.871)   										 - 2026-12-24 09:19:28,871 - logic_logger - INFO
....Order[6] {AfterFlush Event} id: 6, notes: Order within credit is accepted, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,871 - logic_logger - INFO
....Order[6] {AfterFlush Event} id: 6, notes: Order within credit is accepted, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,871 - logic_logger - INFO
....Order[6] {AfterFlush Event} id: 6, notes: Order within credit is accepted, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,871 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Balance equal to credit limit is accepted ✅ (0.02 s)
&emsp;  Scenario: Balance equal to credit limit is accepted  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    When an Order "O1" for "C1" gets 10 "Part"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Customer "C1" balance is 1000.00  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Balance equal to credit limit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Balance equal to credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d089e0, at=09:19:28.885) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,885 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Balance equal to credit limit is accepted, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc2750  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,885 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Balance equal to credit limit is accepted, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,885 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Balance equal to credit limit is accepted, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,885 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d089e0, at=09:19:28.886)   										 - 2026-12-24 09:19:28,886 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d089e0, at=09:19:28.886)   										 - 2026-12-24 09:19:28,886 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: Balance equal to credit limit is accepted, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,886 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: Balance equal to credit limit is accepted, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,886 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: Balance equal to credit limit is accepted, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,887 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08af0, at=09:19:28.889) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,889 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 7, product_id: 7, quantity: 10, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109cf3d90  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,890 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 7, product_id: 7, quantity: 10, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109cf3d90  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,890 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 7, product_id: 7, quantity: 10, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109cf3d90  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,890 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 7, product_id: 7, quantity: 10, amount: 1000.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109cf3d90  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,890 - logic_logger - INFO
....Order[7] {Update - Adjusting order: item_count, amount_total} id: 7, notes: Balance equal to credit limit is accepted, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2f70  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,890 - logic_logger - INFO
......Customer[7] {Update - Adjusting customer: balance} id: 7, name: C1 Balance equal to credit limit  1798132768880549000, balance:  [0E-10-->] 1000.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d45ad0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,891 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08af0, at=09:19:28.891)   										 - 2026-12-24 09:19:28,891 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08af0, at=09:19:28.892)   										 - 2026-12-24 09:19:28,892 - logic_logger - INFO
....Order[7] {AfterFlush Event} id: 7, notes: Balance equal to credit limit is accepted, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2f70  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,892 - logic_logger - INFO
....Order[7] {AfterFlush Event} id: 7, notes: Balance equal to credit limit is accepted, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2f70  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,892 - logic_logger - INFO
....Order[7] {AfterFlush Event} id: 7, notes: Balance equal to credit limit is accepted, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2f70  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,892 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order over credit is rejected ✅ (0.02 s)
&emsp;  Scenario: Order over credit is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    When an Order "O1" for "C1" gets 11 "Part"  
&emsp;&emsp;    Then the change is rejected with "exceeds credit limit"  
&emsp;&emsp;    And Customer "C1" balance is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order over credit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
    2. Constraint Customer.credit_limit_check  
  Order  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    5. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    6. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    9. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order over credit is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d08c00, at=09:19:28.902) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,902 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Order over credit is rejected, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc02c0  session: 0x109d08c00  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,902 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Order over credit is rejected, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc02c0  session: 0x109d08c00  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,902 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Order over credit is rejected, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc02c0  session: 0x109d08c00  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,902 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08c00, at=09:19:28.903)   										 - 2026-12-24 09:19:28,903 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08c00, at=09:19:28.904)   										 - 2026-12-24 09:19:28,904 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: Order over credit is rejected, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc02c0  session: 0x109d08c00  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,904 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: Order over credit is rejected, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc02c0  session: 0x109d08c00  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,904 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: Order over credit is rejected, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc02c0  session: 0x109d08c00  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,904 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08f30, at=09:19:28.907) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,907 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 8, product_id: 7, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109d23b10  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,907 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 8, product_id: 7, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109d23b10  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,907 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 8, product_id: 7, quantity: 11, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d23b10  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,907 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 8, product_id: 7, quantity: 11, amount: 1100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d23b10  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,908 - logic_logger - INFO
....Order[8] {Update - Adjusting order: item_count, amount_total} id: 8, notes: Order over credit is rejected, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2d00  session: 0x109d08f30  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,908 - logic_logger - INFO
......Customer[8] {Update - Adjusting customer: balance} id: 8, name: C1 Order over credit is rejected 1798132768898234000, balance:  [0E-10-->] 1100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d47c50  session: 0x109d08f30  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,908 - logic_logger - INFO
......Customer[8] {Constraint Failure (Customer.credit_limit_check): Customer balance (1100.0000000000) exceeds credit limit (1000.0000000000)} id: 8, name: C1 Order over credit is rejected 1798132768898234000, balance:  [0E-10-->] 1100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d47c50  session: 0x109d08f30  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,908 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Quantity raised over credit is rejected ✅ (0.02 s)
&emsp;  Scenario: Quantity raised over credit is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 5 "Part"  
&emsp;&emsp;    When the quantity of Item "O1-1" is changed to 11  
&emsp;&emsp;    Then the change is rejected with "exceeds credit limit"  
&emsp;&emsp;    And Customer "C1" balance is 500.00  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Quantity raised over credit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
    2. Constraint Customer.credit_limit_check  
  Order  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    5. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    6. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    9. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Quantity raised over credit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d099d0, at=09:19:28.919) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,919 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Quantity raised over credit is rejected, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3c70  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,920 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Quantity raised over credit is rejected, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3c70  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,920 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Quantity raised over credit is rejected, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3c70  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,920 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d099d0, at=09:19:28.921)   										 - 2026-12-24 09:19:28,921 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d099d0, at=09:19:28.921)   										 - 2026-12-24 09:19:28,921 - logic_logger - INFO
..Order[9] {AfterFlush Event} id: 9, notes: Quantity raised over credit is rejected, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3c70  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,922 - logic_logger - INFO
..Order[9] {AfterFlush Event} id: 9, notes: Quantity raised over credit is rejected, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3c70  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,922 - logic_logger - INFO
..Order[9] {AfterFlush Event} id: 9, notes: Quantity raised over credit is rejected, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3c70  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,922 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f570, at=09:19:28.925) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,925 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 9, product_id: 7, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e53c50  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,925 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 9, product_id: 7, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e53c50  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,925 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 9, product_id: 7, quantity: 5, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e53c50  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,925 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 9, product_id: 7, quantity: 5, amount: 500.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e53c50  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,925 - logic_logger - INFO
....Order[9] {Update - Adjusting order: item_count, amount_total} id: 9, notes: Quantity raised over credit is rejected, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,926 - logic_logger - INFO
......Customer[9] {Update - Adjusting customer: balance} id: 9, name: C1 Quantity raised over credit is 1798132768915605000, balance:  [0E-10-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d44ad0  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,926 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f570, at=09:19:28.927)   										 - 2026-12-24 09:19:28,927 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f570, at=09:19:28.927)   										 - 2026-12-24 09:19:28,927 - logic_logger - INFO
....Order[9] {AfterFlush Event} id: 9, notes: Quantity raised over credit is rejected, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,927 - logic_logger - INFO
....Order[9] {AfterFlush Event} id: 9, notes: Quantity raised over credit is rejected, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,927 - logic_logger - INFO
....Order[9] {AfterFlush Event} id: 9, notes: Quantity raised over credit is rejected, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,927 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09480, at=09:19:28.931) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,931 - logic_logger - INFO
..Item[8] {Update - client} id: 8, order_id: 9, product_id: 7, quantity:  [5-->] 11, amount: 500.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d54230  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,931 - logic_logger - INFO
..Item[8] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 8, order_id: 9, product_id: 7, quantity:  [5-->] 11, amount: 500.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d54230  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,931 - logic_logger - INFO
..Item[8] {Formula amount} id: 8, order_id: 9, product_id: 7, quantity:  [5-->] 11, amount:  [500.0000000000-->] 1100.00, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d54230  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,931 - logic_logger - INFO
....Order[9] {Update - Adjusting order: amount_total} id: 9, notes: Quantity raised over credit is rejected, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 1100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2dd0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,932 - logic_logger - INFO
......Customer[9] {Update - Adjusting customer: balance} id: 9, name: C1 Quantity raised over credit is 1798132768915605000, balance:  [500.0000000000-->] 1100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d01450  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,932 - logic_logger - INFO
......Customer[9] {Constraint Failure (Customer.credit_limit_check): Customer balance (1100.0000000000) exceeds credit limit (1000.0000000000)} id: 9, name: C1 Quantity raised over credit is 1798132768915605000, balance:  [500.0000000000-->] 1100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d01450  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,932 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Quantity change adjusts amount, total and balance ✅ (0.03 s)
&emsp;  Scenario: Quantity change adjusts amount, total and balance  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 5 "Part"  
&emsp;&emsp;    When the quantity of Item "O1-1" is changed to 3  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Item "O1-1" amount is 300.00  
&emsp;&emsp;    And Order "O1" amount_total is 300.00  
&emsp;&emsp;    And Customer "C1" balance is 300.00  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Quantity change adjusts amount, total and balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Quantity change adjusts amount, total and balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d08c00, at=09:19:28.943) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,943 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc2a90  session: 0x109d08c00  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,943 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d08c00  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,943 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d08c00  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,943 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08c00, at=09:19:28.944)   										 - 2026-12-24 09:19:28,944 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08c00, at=09:19:28.944)   										 - 2026-12-24 09:19:28,944 - logic_logger - INFO
..Order[10] {AfterFlush Event} id: 10, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d08c00  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,944 - logic_logger - INFO
..Order[10] {AfterFlush Event} id: 10, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d08c00  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,944 - logic_logger - INFO
..Order[10] {AfterFlush Event} id: 10, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d08c00  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,944 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08af0, at=09:19:28.947) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,947 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 10, product_id: 7, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109d22c10  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,948 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 10, product_id: 7, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109d22c10  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,948 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 10, product_id: 7, quantity: 5, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d22c10  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,948 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 10, product_id: 7, quantity: 5, amount: 500.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d22c10  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,948 - logic_logger - INFO
....Order[10] {Update - Adjusting order: item_count, amount_total} id: 10, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2f70  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,948 - logic_logger - INFO
......Customer[10] {Update - Adjusting customer: balance} id: 10, name: C1 Quantity change adjusts amount 1798132768938807000, balance:  [0E-10-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e5fc50  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,949 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08af0, at=09:19:28.949)   										 - 2026-12-24 09:19:28,949 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08af0, at=09:19:28.950)   										 - 2026-12-24 09:19:28,950 - logic_logger - INFO
....Order[10] {AfterFlush Event} id: 10, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2f70  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,950 - logic_logger - INFO
....Order[10] {AfterFlush Event} id: 10, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2f70  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,950 - logic_logger - INFO
....Order[10] {AfterFlush Event} id: 10, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2f70  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,950 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d088d0, at=09:19:28.954) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,954 - logic_logger - INFO
..Item[9] {Update - client} id: 9, order_id: 10, product_id: 7, quantity:  [5-->] 3, amount: 500.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109cf2d50  session: 0x109d088d0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,954 - logic_logger - INFO
..Item[9] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 9, order_id: 10, product_id: 7, quantity:  [5-->] 3, amount: 500.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109cf2d50  session: 0x109d088d0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,954 - logic_logger - INFO
..Item[9] {Formula amount} id: 9, order_id: 10, product_id: 7, quantity:  [5-->] 3, amount:  [500.0000000000-->] 300.00, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109cf2d50  session: 0x109d088d0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,954 - logic_logger - INFO
....Order[10] {Update - Adjusting order: amount_total} id: 10, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109e7c050  session: 0x109d088d0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,954 - logic_logger - INFO
......Customer[10] {Update - Adjusting customer: balance} id: 10, name: C1 Quantity change adjusts amount 1798132768938807000, balance:  [500.0000000000-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e802d0  session: 0x109d088d0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,955 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d088d0, at=09:19:28.955)   										 - 2026-12-24 09:19:28,955 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d088d0, at=09:19:28.956)   										 - 2026-12-24 09:19:28,956 - logic_logger - INFO
....Order[10] {AfterFlush Event} id: 10, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109e7c050  session: 0x109d088d0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,956 - logic_logger - INFO
....Order[10] {AfterFlush Event} id: 10, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109e7c050  session: 0x109d088d0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,956 - logic_logger - INFO
....Order[10] {AfterFlush Event} id: 10, notes: Quantity change adjusts amount, total and balance, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109e7c050  session: 0x109d088d0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,956 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting an Item reduces total and balance ✅ (0.03 s)
&emsp;  Scenario: Deleting an Item reduces total and balance  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 5 "Part"  
&emsp;&emsp;    And Order "O1" gets 2 "Other Part"  
&emsp;&emsp;    When Item "O1-2" is deleted  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Order "O1" amount_total is 500.00  
&emsp;&emsp;    And Customer "C1" balance is 500.00  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting an Item reduces total and balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Deleting an Item reduces total and balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d08270, at=09:19:28.971) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,971 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3a00  session: 0x109d08270  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,971 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3a00  session: 0x109d08270  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,971 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3a00  session: 0x109d08270  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,971 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08270, at=09:19:28.972)   										 - 2026-12-24 09:19:28,972 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08270, at=09:19:28.973)   										 - 2026-12-24 09:19:28,973 - logic_logger - INFO
..Order[11] {AfterFlush Event} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3a00  session: 0x109d08270  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,973 - logic_logger - INFO
..Order[11] {AfterFlush Event} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3a00  session: 0x109d08270  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,973 - logic_logger - INFO
..Order[11] {AfterFlush Event} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3a00  session: 0x109d08270  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,973 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d089e0, at=09:19:28.976) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,976 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 11, product_id: 7, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e531b0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,976 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 11, product_id: 7, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e531b0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,976 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 11, product_id: 7, quantity: 5, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e531b0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,976 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 11, product_id: 7, quantity: 5, amount: 500.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e531b0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,976 - logic_logger - INFO
....Order[11] {Update - Adjusting order: item_count, amount_total} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2a90  session: 0x109d089e0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,977 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: C1 Deleting an Item reduces total 1798132768967202000, balance:  [0E-10-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d46950  session: 0x109d089e0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,977 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d089e0, at=09:19:28.978)   										 - 2026-12-24 09:19:28,978 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d089e0, at=09:19:28.978)   										 - 2026-12-24 09:19:28,978 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2a90  session: 0x109d089e0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,978 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2a90  session: 0x109d089e0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,978 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2a90  session: 0x109d089e0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,978 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08af0, at=09:19:28.981) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,981 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 11, product_id: 8, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e53930  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,981 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 11, product_id: 8, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e53930  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,981 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 11, product_id: 8, quantity: 2, amount: None, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x109e53930  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,982 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 11, product_id: 8, quantity: 2, amount: 100.00, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x109e53930  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:28,982 - logic_logger - INFO
....Order[11] {Update - Adjusting order: item_count, amount_total} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 600.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2340  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,982 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: C1 Deleting an Item reduces total 1798132768967202000, balance:  [500.0000000000-->] 600.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d00750  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,983 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08af0, at=09:19:28.983)   										 - 2026-12-24 09:19:28,983 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08af0, at=09:19:28.984)   										 - 2026-12-24 09:19:28,984 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 600.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2340  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,984 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 600.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2340  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,984 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 600.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2340  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,984 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08050, at=09:19:28.987) (sqlalchemy before_flush)			 - 2026-12-24 09:19:28,987 - logic_logger - INFO
..Item[11] {Delete - client} id: 11, order_id: 11, product_id: 8, quantity: 2, amount: 100.0000000000, unit_price: 50.0000000000, green: False, discount_percent: 0.0000  row: 0x109d237f0  session: 0x109d08050  ins_upd_dlt: dlt, initial: dlt - 2026-12-24 09:19:28,987 - logic_logger - INFO
....Order[11] {Update - Adjusting order: item_count, amount_total} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [600.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc02c0  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,988 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: C1 Deleting an Item reduces total 1798132768967202000, balance:  [600.0000000000-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d01ed0  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,988 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08050, at=09:19:28.989)   										 - 2026-12-24 09:19:28,989 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08050, at=09:19:28.989)   										 - 2026-12-24 09:19:28,989 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [600.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc02c0  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,989 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [600.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc02c0  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,989 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: Deleting an Item reduces total and balance, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [600.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc02c0  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:28,989 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an Order to another Customer adjusts both balances ✅ (0.03 s)
&emsp;  Scenario: Moving an Order to another Customer adjusts both balances  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And a Customer "C2" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 4 "Part"  
&emsp;&emsp;    When Order "O1" is moved to Customer "C2"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Customer "C1" balance is 0  
&emsp;&emsp;    And Customer "C2" balance is 400.00  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an Order to another Customer adjusts both balances
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Moving an Order to another Customer adjusts both balances (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d08f30, at=09:19:29.004) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,004 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Moving an Order to another Customer adjusts both balances, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc2750  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,004 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Moving an Order to another Customer adjusts both balances, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,004 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Moving an Order to another Customer adjusts both balances, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,004 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08f30, at=09:19:29.005)   										 - 2026-12-24 09:19:29,005 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08f30, at=09:19:29.005)   										 - 2026-12-24 09:19:29,005 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: Moving an Order to another Customer adjusts both balances, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,005 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: Moving an Order to another Customer adjusts both balances, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,005 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: Moving an Order to another Customer adjusts both balances, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,005 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d096a0, at=09:19:29.008) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,008 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 12, product_id: 7, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109c89270  session: 0x109d096a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,009 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 12, product_id: 7, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109c89270  session: 0x109d096a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,009 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 12, product_id: 7, quantity: 4, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109c89270  session: 0x109d096a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,009 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 12, product_id: 7, quantity: 4, amount: 400.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109c89270  session: 0x109d096a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,009 - logic_logger - INFO
....Order[12] {Update - Adjusting order: item_count, amount_total} id: 12, notes: Moving an Order to another Customer adjusts both balances, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,009 - logic_logger - INFO
......Customer[12] {Update - Adjusting customer: balance} id: 12, name: C1 Moving an Order to another Cus 1798132768996655000, balance:  [0E-10-->] 400.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109c87550  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,010 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d096a0, at=09:19:29.010)   										 - 2026-12-24 09:19:29,010 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d096a0, at=09:19:29.011)   										 - 2026-12-24 09:19:29,011 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: Moving an Order to another Customer adjusts both balances, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,011 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: Moving an Order to another Customer adjusts both balances, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,011 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: Moving an Order to another Customer adjusts both balances, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,011 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f570, at=09:19:29.015) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,015 - logic_logger - INFO
..Order[12] {Update - client} id: 12, notes: Moving an Order to another Customer adjusts both balances, customer_id:  [12-->] 13, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ad0  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,015 - logic_logger - INFO
....Customer[13] {Update - Adjusting customer: balance, balance} id: 13, name: C2 Moving an Order to another Cus 1798132768999767000, balance:  [0E-10-->] 400.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e80a50  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,015 - logic_logger - INFO
....Customer[12] {Update - Adjusting Old customer} id: 12, name: C1 Moving an Order to another Cus 1798132768996655000, balance:  [400.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e813d0  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,016 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f570, at=09:19:29.016)   										 - 2026-12-24 09:19:29,016 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f570, at=09:19:29.017)   										 - 2026-12-24 09:19:29,017 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: Moving an Order to another Customer adjusts both balances, customer_id:  [12-->] 13, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ad0  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,017 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: Moving an Order to another Customer adjusts both balances, customer_id:  [12-->] 13, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ad0  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,017 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: Moving an Order to another Customer adjusts both balances, customer_id:  [12-->] 13, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ad0  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,017 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an Item to another Order adjusts both totals ✅ (0.04 s)
&emsp;  Scenario: Moving an Item to another Order adjusts both totals  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 4 "Part"  
&emsp;&emsp;    And an Order "O2" for "C1" with 1 "Part"  
&emsp;&emsp;    When Item "O1-1" is moved to Order "O2"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Order "O1" amount_total is 0  
&emsp;&emsp;    And Order "O2" amount_total is 500.00  
&emsp;&emsp;    And Customer "C1" balance is 500.00  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an Item to another Order adjusts both totals
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Moving an Item to another Order adjusts both totals (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d096a0, at=09:19:29.029) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,029 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3040  session: 0x109d096a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,029 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d096a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,029 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d096a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,030 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d096a0, at=09:19:29.030)   										 - 2026-12-24 09:19:29,030 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d096a0, at=09:19:29.031)   										 - 2026-12-24 09:19:29,031 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d096a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,031 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d096a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,031 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d096a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,031 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09370, at=09:19:29.034) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,034 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 13, product_id: 7, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109c891d0  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,034 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 13, product_id: 7, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109c891d0  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,034 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 13, product_id: 7, quantity: 4, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109c891d0  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,035 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 13, product_id: 7, quantity: 4, amount: 400.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109c891d0  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,035 - logic_logger - INFO
....Order[13] {Update - Adjusting order: item_count, amount_total} id: 13, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,035 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: C1 Moving an Item to another Orde 1798132769025468000, balance:  [0E-10-->] 400.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e5f450  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,035 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09370, at=09:19:29.036)   										 - 2026-12-24 09:19:29,036 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09370, at=09:19:29.036)   										 - 2026-12-24 09:19:29,036 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,036 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,036 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,036 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09480, at=09:19:29.040) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,040 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc36c0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,040 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc36c0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,040 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc36c0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,040 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09480, at=09:19:29.041)   										 - 2026-12-24 09:19:29,041 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09480, at=09:19:29.041)   										 - 2026-12-24 09:19:29,041 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc36c0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,041 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc36c0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,041 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc36c0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,041 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09150, at=09:19:29.044) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,044 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 14, product_id: 7, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109d22990  session: 0x109d09150  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,044 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 14, product_id: 7, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109d22990  session: 0x109d09150  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,044 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 14, product_id: 7, quantity: 1, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d22990  session: 0x109d09150  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,045 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 14, product_id: 7, quantity: 1, amount: 100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d22990  session: 0x109d09150  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,045 - logic_logger - INFO
....Order[14] {Update - Adjusting order: item_count, amount_total} id: 14, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09150  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,045 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: C1 Moving an Item to another Orde 1798132769025468000, balance:  [400.0000000000-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d456d0  session: 0x109d09150  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,046 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09150, at=09:19:29.046)   										 - 2026-12-24 09:19:29,046 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09150, at=09:19:29.047)   										 - 2026-12-24 09:19:29,047 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09150  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,047 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09150  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,047 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09150  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,047 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d085a0, at=09:19:29.050) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,050 - logic_logger - INFO
..Item[13] {Update - client} id: 13, order_id:  [13-->] 14, product_id: 7, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e53570  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,050 - logic_logger - INFO
..Item[13] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 13, order_id:  [13-->] 14, product_id: 7, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e53570  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,051 - logic_logger - INFO
....Order[14] {Update - Adjusting order: item_count, item_count, amount_total, amount_total} id: 14, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2dd0  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,051 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: C1 Moving an Item to another Orde 1798132769025468000, balance:  [500.0000000000-->] 900.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d46d50  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,051 - logic_logger - INFO
....Order[13] {Update - Adjusting Old order} id: 13, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [400.0000000000-->] 0E-10, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,052 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: C1 Moving an Item to another Orde 1798132769025468000, balance:  [900.0000000000-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d46d50  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,052 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d085a0, at=09:19:29.053)   										 - 2026-12-24 09:19:29,053 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d085a0, at=09:19:29.053)   										 - 2026-12-24 09:19:29,053 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2dd0  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,053 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2dd0  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,053 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2dd0  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,054 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [400.0000000000-->] 0E-10, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,054 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [400.0000000000-->] 0E-10, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,054 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: Moving an Item to another Order adjusts both totals, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [400.0000000000-->] 0E-10, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,054 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancelling an Order removes it from the balance ✅ (0.02 s)
&emsp;  Scenario: Cancelling an Order removes it from the balance  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 4 "Part"  
&emsp;&emsp;    When "cancel" is done on Order "O1"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Order "O1" fulfillment_status is "Cancelled"  
&emsp;&emsp;    And Customer "C1" balance is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Cancelling an Order removes it from the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Cancelling an Order removes it from the balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d088d0, at=09:19:29.068) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,068 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc2a90  session: 0x109d088d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,068 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d088d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,068 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d088d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,068 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d088d0, at=09:19:29.069)   										 - 2026-12-24 09:19:29,069 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d088d0, at=09:19:29.069)   										 - 2026-12-24 09:19:29,069 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d088d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,069 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d088d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,069 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d088d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,069 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f8a0, at=09:19:29.072) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,072 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 15, product_id: 7, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109d54550  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,073 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 15, product_id: 7, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109d54550  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,073 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 15, product_id: 7, quantity: 4, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d54550  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,073 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 15, product_id: 7, quantity: 4, amount: 400.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d54550  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,073 - logic_logger - INFO
....Order[15] {Update - Adjusting order: item_count, amount_total} id: 15, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,073 - logic_logger - INFO
......Customer[15] {Update - Adjusting customer: balance} id: 15, name: C1 Cancelling an Order removes it 1798132769063811000, balance:  [0E-10-->] 400.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d456d0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,074 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f8a0, at=09:19:29.074)   										 - 2026-12-24 09:19:29,074 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f8a0, at=09:19:29.075)   										 - 2026-12-24 09:19:29,075 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,075 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,075 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,075 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d085a0, at=09:19:29.079) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,079 - logic_logger - INFO
..Order[15] {Update - client} id: 15, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,079 - logic_logger - INFO
..Order[15] {State fulfillment_status: Started --cancel--> Cancelled} id: 15, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,079 - logic_logger - INFO
....Customer[15] {Update - Adjusting customer: balance} id: 15, name: C1 Cancelling an Order removes it 1798132769063811000, balance:  [400.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e5f150  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,079 - logic_logger - INFO
....Item[15] {Update - Cascading order.fulfillment_status (,...)} id: 15, order_id: 15, product_id: 7, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d23c50  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,080 - logic_logger - INFO
....Item[15] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 15, order_id: 15, product_id: 7, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d23c50  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,080 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d085a0, at=09:19:29.081)   										 - 2026-12-24 09:19:29,081 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d085a0, at=09:19:29.081)   										 - 2026-12-24 09:19:29,081 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,081 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,081 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: Cancelling an Order removes it from the balance, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,081 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Shipping an Order removes it from the balance ✅ (0.04 s)
&emsp;  Scenario: Shipping an Order removes it from the balance  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 4 "Part"  
&emsp;&emsp;    And Order "O1" went through "submit, invoice, pay"  
&emsp;&emsp;    When "ship" is done on Order "O1"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Customer "C1" balance is 0  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping an Order removes it from the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Shipping an Order removes it from the balance (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d09480, at=09:19:29.092) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,092 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc2d00  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,092 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2d00  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,092 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2d00  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,093 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09480, at=09:19:29.093)   										 - 2026-12-24 09:19:29,093 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09480, at=09:19:29.094)   										 - 2026-12-24 09:19:29,094 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2d00  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,094 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2d00  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,094 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2d00  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,094 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09370, at=09:19:29.097) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,097 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 16, product_id: 7, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109d23430  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,097 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 16, product_id: 7, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109d23430  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,097 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 16, product_id: 7, quantity: 4, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d23430  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,098 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 16, product_id: 7, quantity: 4, amount: 400.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d23430  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,098 - logic_logger - INFO
....Order[16] {Update - Adjusting order: item_count, amount_total} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,098 - logic_logger - INFO
......Customer[16] {Update - Adjusting customer: balance} id: 16, name: C1 Shipping an Order removes it f 1798132769088549000, balance:  [0E-10-->] 400.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d03650  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,099 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09370, at=09:19:29.099)   										 - 2026-12-24 09:19:29,099 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09370, at=09:19:29.100)   										 - 2026-12-24 09:19:29,100 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,100 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,100 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,100 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d096a0, at=09:19:29.104) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,104 - logic_logger - INFO
..Order[16] {Update - client} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,104 - logic_logger - INFO
..Order[16] {State fulfillment_status: Started --submit--> Submitted} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,104 - logic_logger - INFO
..Order[16] {Formula date_submitted} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,104 - logic_logger - INFO
....Item[16] {Update - Cascading order.fulfillment_status (,...)} id: 16, order_id: 16, product_id: 7, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e740f0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,105 - logic_logger - INFO
....Item[16] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 16, order_id: 16, product_id: 7, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e740f0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,105 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d096a0, at=09:19:29.105)   										 - 2026-12-24 09:19:29,105 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d096a0, at=09:19:29.105)   										 - 2026-12-24 09:19:29,105 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,105 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,105 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,105 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d097b0, at=09:19:29.108) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,108 - logic_logger - INFO
..Order[16] {Update - client} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d097b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,108 - logic_logger - INFO
..Order[16] {State payment_status: Unpaid --invoice--> Invoiced} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d097b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,108 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d097b0, at=09:19:29.109)   										 - 2026-12-24 09:19:29,109 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d097b0, at=09:19:29.109)   										 - 2026-12-24 09:19:29,109 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d097b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,109 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d097b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,109 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d097b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,109 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08490, at=09:19:29.112) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,112 - logic_logger - INFO
..Order[16] {Update - client} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2750  session: 0x109d08490  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,112 - logic_logger - INFO
..Order[16] {State payment_status: Invoiced --pay--> Paid} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2750  session: 0x109d08490  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,112 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08490, at=09:19:29.113)   										 - 2026-12-24 09:19:29,113 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08490, at=09:19:29.113)   										 - 2026-12-24 09:19:29,113 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2750  session: 0x109d08490  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,113 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2750  session: 0x109d08490  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,113 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2750  session: 0x109d08490  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,113 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f8a0, at=09:19:29.116) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,116 - logic_logger - INFO
..Order[16] {Update - client} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,116 - logic_logger - INFO
..Order[16] {State fulfillment_status: Submitted --ship--> Shipped} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,116 - logic_logger - INFO
..Order[16] {Formula date_shipped} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 400.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,116 - logic_logger - INFO
....Customer[16] {Update - Adjusting customer: balance} id: 16, name: C1 Shipping an Order removes it f 1798132769088549000, balance:  [400.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d02a50  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,116 - logic_logger - INFO
....Item[16] {Update - Cascading order.fulfillment_status (,...)} id: 16, order_id: 16, product_id: 7, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d23930  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,117 - logic_logger - INFO
....Item[16] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 16, order_id: 16, product_id: 7, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d23930  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,117 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f8a0, at=09:19:29.117)   										 - 2026-12-24 09:19:29,117 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f8a0, at=09:19:29.118)   										 - 2026-12-24 09:19:29,118 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 400.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,118 - logic_logger - INFO
..Order[16] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 400.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,118 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 400.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,118 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: Shipping an Order removes it from the balance, customer_id: 16, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 400.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.104800, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,118 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Unit price is copied from the Product ✅ (0.02 s)
&emsp;  Scenario: Unit price is copied from the Product  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    When an Order "O1" for "C1" gets 2 "Other Part"  
&emsp;&emsp;    Then Item "O1-1" unit_price is 50.00  
&emsp;&emsp;    And Item "O1-1" amount is 100.00  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Unit price is copied from the Product
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Unit price is copied from the Product (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d09370, at=09:19:29.127) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,127 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Unit price is copied from the Product, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3ee0  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,127 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Unit price is copied from the Product, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ee0  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,127 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Unit price is copied from the Product, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ee0  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,127 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09370, at=09:19:29.128)   										 - 2026-12-24 09:19:29,128 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09370, at=09:19:29.128)   										 - 2026-12-24 09:19:29,128 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: Unit price is copied from the Product, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ee0  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,129 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: Unit price is copied from the Product, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ee0  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,129 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: Unit price is copied from the Product, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ee0  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,129 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09480, at=09:19:29.132) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,132 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 17, product_id: 8, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109c8b610  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,132 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 17, product_id: 8, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109c8b610  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,132 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 17, product_id: 8, quantity: 2, amount: None, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x109c8b610  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,132 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 17, product_id: 8, quantity: 2, amount: 100.00, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x109c8b610  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,132 - logic_logger - INFO
....Order[17] {Update - Adjusting order: item_count, amount_total} id: 17, notes: Unit price is copied from the Product, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,132 - logic_logger - INFO
......Customer[17] {Update - Adjusting customer: balance} id: 17, name: C1 Unit price is copied from the  1798132769123265000, balance:  [0E-10-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e5e350  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,133 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09480, at=09:19:29.133)   										 - 2026-12-24 09:19:29,133 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09480, at=09:19:29.134)   										 - 2026-12-24 09:19:29,134 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: Unit price is copied from the Product, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,134 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: Unit price is copied from the Product, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,134 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: Unit price is copied from the Product, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,134 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing the Product re-copies the unit price ✅ (0.03 s)
&emsp;  Scenario: Changing the Product re-copies the unit price  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Other Part"  
&emsp;&emsp;    When the Product of Item "O1-1" is changed to "Part"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Item "O1-1" unit_price is 100.00  
&emsp;&emsp;    And Order "O1" amount_total is 200.00  
&emsp;&emsp;    And Customer "C1" balance is 200.00  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing the Product re-copies the unit price
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Changing the Product re-copies the unit price (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d085a0, at=09:19:29.146) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,146 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109c6b450  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,146 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6b450  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,146 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6b450  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,146 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d085a0, at=09:19:29.147)   										 - 2026-12-24 09:19:29,147 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d085a0, at=09:19:29.148)   										 - 2026-12-24 09:19:29,148 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6b450  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,148 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6b450  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,148 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6b450  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,148 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08af0, at=09:19:29.151) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,151 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 18, product_id: 8, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109d23390  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,151 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 18, product_id: 8, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109d23390  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,151 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 18, product_id: 8, quantity: 2, amount: None, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x109d23390  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,151 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 18, product_id: 8, quantity: 2, amount: 100.00, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x109d23390  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,151 - logic_logger - INFO
....Order[18] {Update - Adjusting order: item_count, amount_total} id: 18, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,152 - logic_logger - INFO
......Customer[18] {Update - Adjusting customer: balance} id: 18, name: C1 Changing the Product re-copies 1798132769142176000, balance:  [0E-10-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d451d0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,152 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08af0, at=09:19:29.153)   										 - 2026-12-24 09:19:29,153 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08af0, at=09:19:29.153)   										 - 2026-12-24 09:19:29,153 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,153 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,153 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,153 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08160, at=09:19:29.157) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,157 - logic_logger - INFO
..Item[18] {Update - client} id: 18, order_id: 18, product_id:  [8-->] 7, quantity: 2, amount: 100.0000000000, unit_price: 50.0000000000, green: False, discount_percent: 0.0000  row: 0x109e75f90  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,157 - logic_logger - INFO
..Item[18] {copy_rules for role: product - green, unit_price} id: 18, order_id: 18, product_id:  [8-->] 7, quantity: 2, amount: 100.0000000000, unit_price:  [50.0000000000-->] 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e75f90  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,157 - logic_logger - INFO
..Item[18] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 18, order_id: 18, product_id:  [8-->] 7, quantity: 2, amount: 100.0000000000, unit_price:  [50.0000000000-->] 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e75f90  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,157 - logic_logger - INFO
..Item[18] {Formula amount} id: 18, order_id: 18, product_id:  [8-->] 7, quantity: 2, amount:  [100.0000000000-->] 200.00, unit_price:  [50.0000000000-->] 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e75f90  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,157 - logic_logger - INFO
....Order[18] {Update - Adjusting order: amount_total} id: 18, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,158 - logic_logger - INFO
......Customer[18] {Update - Adjusting customer: balance} id: 18, name: C1 Changing the Product re-copies 1798132769142176000, balance:  [100.0000000000-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e80050  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,158 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08160, at=09:19:29.159)   										 - 2026-12-24 09:19:29,159 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08160, at=09:19:29.159)   										 - 2026-12-24 09:19:29,159 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,159 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,159 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: Changing the Product re-copies the unit price, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,159 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Notify Shipping  

&nbsp;
&nbsp;

#### Scenario: Shipping an Order publishes it ✅ (0.03 s)
&emsp;  Scenario: Shipping an Order publishes it  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    And Order "O1" went through "submit, invoice, pay"  
&emsp;&emsp;    When "ship" is done on Order "O1"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And the logic log shows "Sending Order to Kafka topic 'order_shipping'" once  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping an Order publishes it
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Shipping an Order publishes it (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109c1f8a0, at=09:19:29.173) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,173 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc2dd0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,173 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2dd0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,173 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2dd0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,173 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f8a0, at=09:19:29.174)   										 - 2026-12-24 09:19:29,174 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f8a0, at=09:19:29.175)   										 - 2026-12-24 09:19:29,175 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2dd0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,175 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2dd0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,175 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2dd0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,175 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08af0, at=09:19:29.178) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,178 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 19, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e53e30  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,178 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 19, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e53e30  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,178 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 19, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e53e30  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,179 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 19, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e53e30  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,179 - logic_logger - INFO
....Order[19] {Update - Adjusting order: item_count, amount_total} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,179 - logic_logger - INFO
......Customer[19] {Update - Adjusting customer: balance} id: 19, name: C1 Shipping an Order publishes it 1798132769169306000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e5fdd0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,179 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08af0, at=09:19:29.180)   										 - 2026-12-24 09:19:29,180 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08af0, at=09:19:29.180)   										 - 2026-12-24 09:19:29,180 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,180 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,180 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,180 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d085a0, at=09:19:29.184) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,184 - logic_logger - INFO
..Order[19] {Update - client} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,184 - logic_logger - INFO
..Order[19] {State fulfillment_status: Started --submit--> Submitted} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,184 - logic_logger - INFO
..Order[19] {Formula date_submitted} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,184 - logic_logger - INFO
....Item[19] {Update - Cascading order.fulfillment_status (,...)} id: 19, order_id: 19, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109c8bc50  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,185 - logic_logger - INFO
....Item[19] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 19, order_id: 19, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109c8bc50  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,185 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d085a0, at=09:19:29.185)   										 - 2026-12-24 09:19:29,185 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d085a0, at=09:19:29.185)   										 - 2026-12-24 09:19:29,185 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,185 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,185 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,185 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08050, at=09:19:29.188) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,188 - logic_logger - INFO
..Order[19] {Update - client} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3c70  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,188 - logic_logger - INFO
..Order[19] {State payment_status: Unpaid --invoice--> Invoiced} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3c70  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,188 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08050, at=09:19:29.189)   										 - 2026-12-24 09:19:29,189 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08050, at=09:19:29.189)   										 - 2026-12-24 09:19:29,189 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3c70  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,189 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3c70  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,189 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3c70  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,189 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09480, at=09:19:29.192) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,192 - logic_logger - INFO
..Order[19] {Update - client} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,192 - logic_logger - INFO
..Order[19] {State payment_status: Invoiced --pay--> Paid} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,192 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09480, at=09:19:29.192)   										 - 2026-12-24 09:19:29,192 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09480, at=09:19:29.193)   										 - 2026-12-24 09:19:29,193 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,193 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,193 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,193 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09370, at=09:19:29.195) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,195 - logic_logger - INFO
..Order[19] {Update - client} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,195 - logic_logger - INFO
..Order[19] {State fulfillment_status: Submitted --ship--> Shipped} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,195 - logic_logger - INFO
..Order[19] {Formula date_shipped} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,196 - logic_logger - INFO
....Customer[19] {Update - Adjusting customer: balance} id: 19, name: C1 Shipping an Order publishes it 1798132769169306000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d036d0  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,196 - logic_logger - INFO
....Item[19] {Update - Cascading order.fulfillment_status (,...)} id: 19, order_id: 19, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109cf27b0  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,197 - logic_logger - INFO
....Item[19] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 19, order_id: 19, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109cf27b0  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,197 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09370, at=09:19:29.197)   										 - 2026-12-24 09:19:29,197 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09370, at=09:19:29.197)   										 - 2026-12-24 09:19:29,197 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,197 - logic_logger - INFO
..Order[19] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,197 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,197 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: Shipping an Order publishes it, customer_id: 19, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.184813, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,197 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submitting an Order does not publish ✅ (0.02 s)
&emsp;  Scenario: Submitting an Order does not publish  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    When "submit" is done on Order "O1"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And the logic log does not show "Sending Order to Kafka topic"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submitting an Order does not publish
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Submitting an Order does not publish (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d097b0, at=09:19:29.204) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,204 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc2c30  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,204 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,204 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,205 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d097b0, at=09:19:29.206)   										 - 2026-12-24 09:19:29,206 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d097b0, at=09:19:29.206)   										 - 2026-12-24 09:19:29,206 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,206 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,206 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,206 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09e10, at=09:19:29.209) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,209 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 20, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109cf1270  session: 0x109d09e10  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,209 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 20, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109cf1270  session: 0x109d09e10  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,209 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 20, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109cf1270  session: 0x109d09e10  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,210 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 20, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109cf1270  session: 0x109d09e10  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,210 - logic_logger - INFO
....Order[20] {Update - Adjusting order: item_count, amount_total} id: 20, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d09e10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,210 - logic_logger - INFO
......Customer[20] {Update - Adjusting customer: balance} id: 20, name: C1 Submitting an Order does not p 1798132769200572000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e83750  session: 0x109d09e10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,210 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09e10, at=09:19:29.211)   										 - 2026-12-24 09:19:29,211 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09e10, at=09:19:29.211)   										 - 2026-12-24 09:19:29,211 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d09e10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,211 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d09e10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,212 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d09e10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,212 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0a030, at=09:19:29.215) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,215 - logic_logger - INFO
..Order[20] {Update - client} id: 20, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4120  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,215 - logic_logger - INFO
..Order[20] {State fulfillment_status: Started --submit--> Submitted} id: 20, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4120  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,216 - logic_logger - INFO
..Order[20] {Formula date_submitted} id: 20, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.216150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4120  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,216 - logic_logger - INFO
....Item[20] {Update - Cascading order.fulfillment_status (,...)} id: 20, order_id: 20, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e77890  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,216 - logic_logger - INFO
....Item[20] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 20, order_id: 20, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e77890  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,216 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0a030, at=09:19:29.216)   										 - 2026-12-24 09:19:29,216 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0a030, at=09:19:29.217)   										 - 2026-12-24 09:19:29,217 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.216150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4120  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,217 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.216150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4120  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,217 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: Submitting an Order does not publish, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.216150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4120  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,217 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A shipped Order is not published again ✅ (0.03 s)
&emsp;  Scenario: A shipped Order is not published again  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    And Order "O1" went through "submit, invoice, pay, ship"  
&emsp;&emsp;    When Order "O1" notes is set directly to "late note"  
&emsp;&emsp;    Then the change is rejected with "can be changed only by its actions"  
&emsp;&emsp;    And the logic log shows "Sending Order to Kafka topic 'order_shipping'" once  

<details markdown>
<summary>Rules exercised and logic log (7 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A shipped Order is not published again
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
    13. Constraint Order.order_locked  
  Item  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    16. Derive Item.green as Copy(product.green)  
    17. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: A shipped Order is not published again (7 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d0a470, at=09:19:29.224) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,224 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109c6be10  session: 0x109d0a470  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,224 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6be10  session: 0x109d0a470  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,224 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6be10  session: 0x109d0a470  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,224 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0a470, at=09:19:29.225)   										 - 2026-12-24 09:19:29,225 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0a470, at=09:19:29.226)   										 - 2026-12-24 09:19:29,226 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6be10  session: 0x109d0a470  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,226 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6be10  session: 0x109d0a470  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,226 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109c6be10  session: 0x109d0a470  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,226 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f8a0, at=09:19:29.229) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,229 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 21, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109cf3570  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,229 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 21, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109cf3570  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,229 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 21, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109cf3570  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,229 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 21, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109cf3570  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,229 - logic_logger - INFO
....Order[21] {Update - Adjusting order: item_count, amount_total} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,229 - logic_logger - INFO
......Customer[21] {Update - Adjusting customer: balance} id: 21, name: C1 A shipped Order is not publish 1798132769220071000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109c86c50  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,230 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f8a0, at=09:19:29.230)   										 - 2026-12-24 09:19:29,230 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f8a0, at=09:19:29.231)   										 - 2026-12-24 09:19:29,231 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,231 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,231 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,231 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0a030, at=09:19:29.234) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,235 - logic_logger - INFO
..Order[21] {Update - client} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,235 - logic_logger - INFO
..Order[21] {State fulfillment_status: Started --submit--> Submitted} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,235 - logic_logger - INFO
..Order[21] {Formula date_submitted} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,235 - logic_logger - INFO
....Item[21] {Update - Cascading order.fulfillment_status (,...)} id: 21, order_id: 21, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d236b0  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,235 - logic_logger - INFO
....Item[21] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 21, order_id: 21, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d236b0  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,236 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0a030, at=09:19:29.236)   										 - 2026-12-24 09:19:29,236 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0a030, at=09:19:29.236)   										 - 2026-12-24 09:19:29,236 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,236 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,236 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d0a030  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,236 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09e10, at=09:19:29.239) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,239 - logic_logger - INFO
..Order[21] {Update - client} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109d09e10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,239 - logic_logger - INFO
..Order[21] {State payment_status: Unpaid --invoice--> Invoiced} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109d09e10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,239 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09e10, at=09:19:29.239)   										 - 2026-12-24 09:19:29,239 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09e10, at=09:19:29.239)   										 - 2026-12-24 09:19:29,239 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109d09e10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,240 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109d09e10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,240 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109d09e10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,240 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d097b0, at=09:19:29.242) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,242 - logic_logger - INFO
..Order[21] {Update - client} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3040  session: 0x109d097b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,242 - logic_logger - INFO
..Order[21] {State payment_status: Invoiced --pay--> Paid} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3040  session: 0x109d097b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,242 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d097b0, at=09:19:29.243)   										 - 2026-12-24 09:19:29,243 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d097b0, at=09:19:29.243)   										 - 2026-12-24 09:19:29,243 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3040  session: 0x109d097b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,243 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3040  session: 0x109d097b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,243 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3040  session: 0x109d097b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,243 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d096a0, at=09:19:29.245) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,245 - logic_logger - INFO
..Order[21] {Update - client} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,246 - logic_logger - INFO
..Order[21] {State fulfillment_status: Submitted --ship--> Shipped} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,246 - logic_logger - INFO
..Order[21] {Formula date_shipped} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,246 - logic_logger - INFO
....Customer[21] {Update - Adjusting customer: balance} id: 21, name: C1 A shipped Order is not publish 1798132769220071000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d451d0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,246 - logic_logger - INFO
....Item[21] {Update - Cascading order.fulfillment_status (,...)} id: 21, order_id: 21, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d23610  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,247 - logic_logger - INFO
....Item[21] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 21, order_id: 21, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d23610  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,247 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d096a0, at=09:19:29.247)   										 - 2026-12-24 09:19:29,247 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d096a0, at=09:19:29.247)   										 - 2026-12-24 09:19:29,247 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,247 - logic_logger - INFO
..Order[21] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,247 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,248 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: A shipped Order is not published again, customer_id: 21, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,248 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09370, at=09:19:29.250) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,250 - logic_logger - INFO
..Order[21] {Update - client} id: 21, notes:  [A shipped Order is not published again-->] late note, customer_id: 21, CreatedOn: None, date_shipped: 2026-12-24, amount_total: 200.0000000000, fulfillment_status: Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,250 - logic_logger - INFO
..Order[21] {Constraint Failure (Order.order_locked): Order 21 is Shipped: it can be changed only by its actions} id: 21, notes:  [A shipped Order is not published again-->] late note, customer_id: 21, CreatedOn: None, date_shipped: 2026-12-24, amount_total: 200.0000000000, fulfillment_status: Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.235551, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109d09370  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,251 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Order Fulfillment  

&nbsp;
&nbsp;

#### Scenario: New Order is Started ✅ (0.02 s)
&emsp;  Scenario: New Order is Started  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    When an Order "O1" for "C1" gets 1 "Part"  
&emsp;&emsp;    Then Order "O1" fulfillment_status is "Started"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: New Order is Started
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: New Order is Started (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d089e0, at=09:19:29.258) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,258 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: New Order is Started, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109ea46d0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,259 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: New Order is Started, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,259 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: New Order is Started, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,259 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d089e0, at=09:19:29.260)   										 - 2026-12-24 09:19:29,260 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d089e0, at=09:19:29.260)   										 - 2026-12-24 09:19:29,260 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: New Order is Started, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,260 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: New Order is Started, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,260 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: New Order is Started, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,260 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08af0, at=09:19:29.263) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,263 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 22, product_id: 7, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109d22b70  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,263 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 22, product_id: 7, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109d22b70  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,263 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 22, product_id: 7, quantity: 1, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d22b70  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,264 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 22, product_id: 7, quantity: 1, amount: 100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d22b70  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,264 - logic_logger - INFO
....Order[22] {Update - Adjusting order: item_count, amount_total} id: 22, notes: New Order is Started, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4460  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,264 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: C1 New Order is Started 1798132769254753000, balance:  [0E-10-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e83450  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,264 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08af0, at=09:19:29.265)   										 - 2026-12-24 09:19:29,265 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08af0, at=09:19:29.265)   										 - 2026-12-24 09:19:29,265 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: New Order is Started, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4460  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,265 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: New Order is Started, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4460  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,265 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: New Order is Started, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4460  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,265 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submit without green goes to Submitted ✅ (0.02 s)
&emsp;  Scenario: Submit without green goes to Submitted  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    When "submit" is done on Order "O1"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Order "O1" fulfillment_status is "Submitted"  
&emsp;&emsp;    And Order "O1" date_submitted is set  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submit without green goes to Submitted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Submit without green goes to Submitted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d0a7a0, at=09:19:29.275) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,275 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109ea42c0  session: 0x109d0a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,275 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea42c0  session: 0x109d0a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,275 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea42c0  session: 0x109d0a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,275 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0a7a0, at=09:19:29.277)   										 - 2026-12-24 09:19:29,277 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0a7a0, at=09:19:29.277)   										 - 2026-12-24 09:19:29,277 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea42c0  session: 0x109d0a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,277 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea42c0  session: 0x109d0a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,277 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea42c0  session: 0x109d0a7a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,277 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f8a0, at=09:19:29.280) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,280 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 23, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e77ed0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,280 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 23, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e77ed0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,280 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 23, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e77ed0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,281 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 23, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e77ed0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,281 - logic_logger - INFO
....Order[23] {Update - Adjusting order: item_count, amount_total} id: 23, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,281 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: C1 Submit without green goes to S 1798132769271330000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109c84ad0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,281 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f8a0, at=09:19:29.282)   										 - 2026-12-24 09:19:29,282 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f8a0, at=09:19:29.282)   										 - 2026-12-24 09:19:29,282 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,282 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,282 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,282 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08af0, at=09:19:29.286) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,286 - logic_logger - INFO
..Order[23] {Update - client} id: 23, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,286 - logic_logger - INFO
..Order[23] {State fulfillment_status: Started --submit--> Submitted} id: 23, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,287 - logic_logger - INFO
..Order[23] {Formula date_submitted} id: 23, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.287255, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,287 - logic_logger - INFO
....Item[23] {Update - Cascading order.fulfillment_status (,...)} id: 23, order_id: 23, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e76fd0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,287 - logic_logger - INFO
....Item[23] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 23, order_id: 23, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e76fd0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,287 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08af0, at=09:19:29.287)   										 - 2026-12-24 09:19:29,287 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08af0, at=09:19:29.288)   										 - 2026-12-24 09:19:29,288 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.287255, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,288 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.287255, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,288 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: Submit without green goes to Submitted, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.287255, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc35f0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,288 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submit with over 10 green goes to Discount Review ✅ (0.02 s)
&emsp;  Scenario: Submit with over 10 green goes to Discount Review  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 11 "Green Part"  
&emsp;&emsp;    When "submit" is done on Order "O1"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Order "O1" fulfillment_status is "Discount Review"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submit with over 10 green goes to Discount Review
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Submit with over 10 green goes to Discount Review (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d089e0, at=09:19:29.299) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,299 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc2dd0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,299 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2dd0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,299 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2dd0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,299 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d089e0, at=09:19:29.300)   										 - 2026-12-24 09:19:29,300 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d089e0, at=09:19:29.300)   										 - 2026-12-24 09:19:29,300 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2dd0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,300 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2dd0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,300 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2dd0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,300 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08d10, at=09:19:29.303) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,303 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 24, product_id: 9, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e77d90  session: 0x109d08d10  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,304 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 24, product_id: 9, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e77d90  session: 0x109d08d10  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,304 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 24, product_id: 9, quantity: 11, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e77d90  session: 0x109d08d10  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,304 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 24, product_id: 9, quantity: 11, amount: 110.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e77d90  session: 0x109d08d10  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,304 - logic_logger - INFO
....Order[24] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 24, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3110  session: 0x109d08d10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,304 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: C1 Submit with over 10 green goes 1798132769294983000, balance:  [0E-10-->] 110.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e5edd0  session: 0x109d08d10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,305 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08d10, at=09:19:29.305)   										 - 2026-12-24 09:19:29,305 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08d10, at=09:19:29.306)   										 - 2026-12-24 09:19:29,306 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3110  session: 0x109d08d10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,306 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3110  session: 0x109d08d10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,306 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3110  session: 0x109d08d10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,306 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09150, at=09:19:29.310) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,310 - logic_logger - INFO
..Order[24] {Update - client} id: 24, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09150  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,310 - logic_logger - INFO
..Order[24] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 24, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09150  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,310 - logic_logger - INFO
..Order[24] {Formula date_submitted} id: 24, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.311014, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09150  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,311 - logic_logger - INFO
....Item[24] {Update - Cascading order.fulfillment_status (,...)} id: 24, order_id: 24, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109d54550  session: 0x109d09150  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,311 - logic_logger - INFO
....Item[24] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 24, order_id: 24, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109d54550  session: 0x109d09150  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,311 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09150, at=09:19:29.311)   										 - 2026-12-24 09:19:29,311 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09150, at=09:19:29.311)   										 - 2026-12-24 09:19:29,311 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.311014, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09150  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,311 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.311014, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09150  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,311 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: Submit with over 10 green goes to Discount Review, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.311014, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ba0  session: 0x109d09150  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,312 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Exactly 10 green units go to Submitted ✅ (0.02 s)
&emsp;  Scenario: Exactly 10 green units go to Submitted  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 10 "Green Part"  
&emsp;&emsp;    When "submit" is done on Order "O1"  
&emsp;&emsp;    Then Order "O1" fulfillment_status is "Submitted"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Exactly 10 green units go to Submitted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Exactly 10 green units go to Submitted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d08f30, at=09:19:29.321) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,321 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3ee0  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,321 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ee0  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,321 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ee0  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,321 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08f30, at=09:19:29.322)   										 - 2026-12-24 09:19:29,322 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08f30, at=09:19:29.322)   										 - 2026-12-24 09:19:29,322 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ee0  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,322 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ee0  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,322 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ee0  session: 0x109d08f30  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,322 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d099d0, at=09:19:29.325) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,325 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 25, product_id: 9, quantity: 10, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109d549b0  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,325 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 25, product_id: 9, quantity: 10, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109d549b0  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,326 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 25, product_id: 9, quantity: 10, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109d549b0  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,326 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 25, product_id: 9, quantity: 10, amount: 100.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109d549b0  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,326 - logic_logger - INFO
....Order[25] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 25, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 10, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2d00  session: 0x109d099d0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,326 - logic_logger - INFO
......Customer[25] {Update - Adjusting customer: balance} id: 25, name: C1 Exactly 10 green units go to S 1798132769316802000, balance:  [0E-10-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e837d0  session: 0x109d099d0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,327 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d099d0, at=09:19:29.327)   										 - 2026-12-24 09:19:29,327 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d099d0, at=09:19:29.328)   										 - 2026-12-24 09:19:29,328 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 10, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2d00  session: 0x109d099d0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,328 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 10, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2d00  session: 0x109d099d0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,328 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 10, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2d00  session: 0x109d099d0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,328 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09f20, at=09:19:29.332) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,332 - logic_logger - INFO
..Order[25] {Update - client} id: 25, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 10, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4390  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,332 - logic_logger - INFO
..Order[25] {State fulfillment_status: Started --submit--> Submitted} id: 25, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 100.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 10, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4390  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,332 - logic_logger - INFO
..Order[25] {Formula date_submitted} id: 25, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 100.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 10, date_submitted:  [None-->] 2026-12-24 09:19:29.332867, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4390  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,332 - logic_logger - INFO
....Item[25] {Update - Cascading order.fulfillment_status (,...)} id: 25, order_id: 25, product_id: 9, quantity: 10, amount: 100.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109d54410  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,333 - logic_logger - INFO
....Item[25] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 25, order_id: 25, product_id: 9, quantity: 10, amount: 100.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109d54410  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,333 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09f20, at=09:19:29.333)   										 - 2026-12-24 09:19:29,333 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09f20, at=09:19:29.333)   										 - 2026-12-24 09:19:29,333 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 100.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 10, date_submitted:  [None-->] 2026-12-24 09:19:29.332867, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4390  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,333 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 100.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 10, date_submitted:  [None-->] 2026-12-24 09:19:29.332867, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4390  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,333 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: Exactly 10 green units go to Submitted, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 100.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 10, date_submitted:  [None-->] 2026-12-24 09:19:29.332867, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4390  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,333 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submit without Items is rejected ✅ (0.01 s)
&emsp;  Scenario: Submit without Items is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1"  
&emsp;&emsp;    When "submit" is done on Order "O1"  
&emsp;&emsp;    Then the change is rejected with "must have at least one Item"  
&emsp;&emsp;    And Order "O1" fulfillment_status is "Started"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submit without Items is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. State Rule Order.fulfillment_status (action: fulfillment_action)  
    9. Constraint Order.item_required_to_submit  
```
**Logic Log** in Scenario: Submit without Items is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d097b0, at=09:19:29.342) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,342 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Submit without Items is rejected, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3ba0  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,342 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Submit without Items is rejected, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ba0  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,342 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Submit without Items is rejected, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ba0  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,342 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d097b0, at=09:19:29.343)   										 - 2026-12-24 09:19:29,343 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d097b0, at=09:19:29.344)   										 - 2026-12-24 09:19:29,344 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: Submit without Items is rejected, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ba0  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,344 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: Submit without Items is rejected, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ba0  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,344 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: Submit without Items is rejected, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ba0  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,344 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08f30, at=09:19:29.348) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,348 - logic_logger - INFO
..Order[26] {Update - client} id: 26, notes: Submit without Items is rejected, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109d08f30  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,348 - logic_logger - INFO
..Order[26] {State fulfillment_status: Started --submit--> Submitted} id: 26, notes: Submit without Items is rejected, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109d08f30  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,348 - logic_logger - INFO
..Order[26] {Formula date_submitted} id: 26, notes: Submit without Items is rejected, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.348685, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109d08f30  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,348 - logic_logger - INFO
..Order[26] {Constraint Failure (Order.item_required_to_submit): Order 26 must have at least one Item to submit} id: 26, notes: Submit without Items is rejected, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.348685, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109d08f30  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,348 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Manager approves the discount ✅ (0.07 s)
&emsp;  Scenario: Manager approves the discount  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 11 "Green Part"  
&emsp;&emsp;    And Order "O1" gets 1 "Part"  
&emsp;&emsp;    And Order "O1" went through "submit"  
&emsp;&emsp;    When user "u2" does "approve_discount" on Order "O1"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Order "O1" fulfillment_status is "Submitted"  
&emsp;&emsp;    And Order "O1" approved_by is "u2"  
&emsp;&emsp;    And Order "O1" date_approved is set  
&emsp;&emsp;    And Order "O1" discount_percent is 10  
&emsp;&emsp;    And Item "O1-1" discount_percent is 10  
&emsp;&emsp;    And Item "O1-1" amount is 99.00  
&emsp;&emsp;    And Item "O1-2" discount_percent is 0  
&emsp;&emsp;    And Order "O1" amount_total is 199.00  
&emsp;&emsp;    And Customer "C1" balance is 199.00  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Manager approves the discount
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Manager approves the discount (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d09480, at=09:19:29.358) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,358 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3040  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,358 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,358 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,358 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09480, at=09:19:29.359)   										 - 2026-12-24 09:19:29,359 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09480, at=09:19:29.359)   										 - 2026-12-24 09:19:29,359 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,359 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,360 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,360 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d085a0, at=09:19:29.362) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,362 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 27, product_id: 9, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e74550  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,363 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 27, product_id: 9, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e74550  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,363 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 27, product_id: 9, quantity: 11, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e74550  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,363 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 27, product_id: 9, quantity: 11, amount: 110.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e74550  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,363 - logic_logger - INFO
....Order[27] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4530  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,363 - logic_logger - INFO
......Customer[27] {Update - Adjusting customer: balance} id: 27, name: C1 Manager approves the discount 1798132769354123000, balance:  [0E-10-->] 110.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e827d0  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,364 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d085a0, at=09:19:29.364)   										 - 2026-12-24 09:19:29,364 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d085a0, at=09:19:29.365)   										 - 2026-12-24 09:19:29,365 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4530  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,365 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4530  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,365 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4530  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,365 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08af0, at=09:19:29.368) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,368 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 27, product_id: 7, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e75bd0  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,368 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 27, product_id: 7, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e75bd0  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,368 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 27, product_id: 7, quantity: 1, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e75bd0  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,369 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 27, product_id: 7, quantity: 1, amount: 100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e75bd0  session: 0x109d08af0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,369 - logic_logger - INFO
....Order[27] {Update - Adjusting order: item_count, amount_total} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [110.0000000000-->] 210.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea47a0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,369 - logic_logger - INFO
......Customer[27] {Update - Adjusting customer: balance} id: 27, name: C1 Manager approves the discount 1798132769354123000, balance:  [110.0000000000-->] 210.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e80650  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,369 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08af0, at=09:19:29.370)   										 - 2026-12-24 09:19:29,370 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08af0, at=09:19:29.370)   										 - 2026-12-24 09:19:29,370 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [110.0000000000-->] 210.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea47a0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,370 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [110.0000000000-->] 210.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea47a0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,370 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [110.0000000000-->] 210.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea47a0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,370 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0a580, at=09:19:29.374) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,374 - logic_logger - INFO
..Order[27] {Update - client} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea46d0  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,374 - logic_logger - INFO
..Order[27] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea46d0  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,374 - logic_logger - INFO
..Order[27] {Formula date_submitted} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.374876, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea46d0  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,374 - logic_logger - INFO
....Item[26] {Update - Cascading order.fulfillment_status (,...)} id: 26, order_id: 27, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109ea8230  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,375 - logic_logger - INFO
....Item[26] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 26, order_id: 27, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109ea8230  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,375 - logic_logger - INFO
....Item[27] {Update - Cascading order.fulfillment_status (,...)} id: 27, order_id: 27, product_id: 7, quantity: 1, amount: 100.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109cf0190  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,375 - logic_logger - INFO
....Item[27] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 27, order_id: 27, product_id: 7, quantity: 1, amount: 100.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109cf0190  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,375 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0a580, at=09:19:29.375)   										 - 2026-12-24 09:19:29,375 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0a580, at=09:19:29.375)   										 - 2026-12-24 09:19:29,375 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.374876, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea46d0  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,375 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.374876, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea46d0  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,376 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.374876, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea46d0  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,376 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0a140, at=09:19:29.399) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,399 - logic_logger - INFO
..Order[27] {Update - client} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.374876, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x1098badd0  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,399 - logic_logger - INFO
..Order[27] {State fulfillment_status: Discount Review --approve_discount--> Submitted} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.374876, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x1098badd0  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,400 - logic_logger - INFO
..Order[27] {Formula approved_by} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.374876, approved_by:  [None-->] u2, date_approved: None, discount_percent: 0.0000  row: 0x1098badd0  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,400 - logic_logger - INFO
..Order[27] {Formula date_approved} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.374876, approved_by:  [None-->] u2, date_approved:  [None-->] 2026-12-24 09:19:29.400333, discount_percent: 0.0000  row: 0x1098badd0  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,400 - logic_logger - INFO
..Order[27] {Formula discount_percent} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.374876, approved_by:  [None-->] u2, date_approved:  [None-->] 2026-12-24 09:19:29.400333, discount_percent:  [0.0000-->] 10.0000  row: 0x1098badd0  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,400 - logic_logger - INFO
....Item[26] {Update - Cascading order.discount_percent (,...)} id: 26, order_id: 27, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109cf0190  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,401 - logic_logger - INFO
....Item[26] {Formula discount_percent} id: 26, order_id: 27, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent:  [0.0000-->] 10.0000  row: 0x109cf0190  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,401 - logic_logger - INFO
....Item[26] {Formula amount} id: 26, order_id: 27, product_id: 9, quantity: 11, amount:  [110.0000000000-->] 99.00, unit_price: 10.0000000000, green: True, discount_percent:  [0.0000-->] 10.0000  row: 0x109cf0190  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,401 - logic_logger - INFO
......Order[27] {Update - Adjusting order: amount_total} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 199.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.374876, approved_by: u2, date_approved: 2026-12-24 09:19:29.400333, discount_percent: 10.0000  row: 0x1098badd0  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,401 - logic_logger - INFO
......Order[27] {Event nesting suppressed: State} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 199.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.374876, approved_by: u2, date_approved: 2026-12-24 09:19:29.400333, discount_percent: 10.0000  row: 0x1098badd0  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,401 - logic_logger - INFO
......Order[27] {Formula date_approved} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 199.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.374876, approved_by: u2, date_approved:  [2026-12-24 09:19:29.400333-->] 2026-12-24 09:19:29.401672, discount_percent: 10.0000  row: 0x1098badd0  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,401 - logic_logger - INFO
........Customer[27] {Update - Adjusting customer: balance} id: 27, name: C1 Manager approves the discount 1798132769354123000, balance:  [210.0000000000-->] 199.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d46d50  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,402 - logic_logger - INFO
....Item[27] {Update - Cascading order.discount_percent (,...)} id: 27, order_id: 27, product_id: 7, quantity: 1, amount: 100.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109cf13b0  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,402 - logic_logger - INFO
....Item[27] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 27, order_id: 27, product_id: 7, quantity: 1, amount: 100.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109cf13b0  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,402 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0a140, at=09:19:29.402)   										 - 2026-12-24 09:19:29,402 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0a140, at=09:19:29.403)   										 - 2026-12-24 09:19:29,403 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 199.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.374876, approved_by:  [None-->] u2, date_approved:  [None-->] 2026-12-24 09:19:29.401672, discount_percent:  [0.0000-->] 10.0000  row: 0x1098badd0  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,403 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 199.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.374876, approved_by:  [None-->] u2, date_approved:  [None-->] 2026-12-24 09:19:29.401672, discount_percent:  [0.0000-->] 10.0000  row: 0x1098badd0  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,403 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: Manager approves the discount, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 199.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.374876, approved_by:  [None-->] u2, date_approved:  [None-->] 2026-12-24 09:19:29.401672, discount_percent:  [0.0000-->] 10.0000  row: 0x1098badd0  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,403 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Manager rejects the discount at full price ✅ (0.03 s)
&emsp;  Scenario: Manager rejects the discount at full price  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 11 "Green Part"  
&emsp;&emsp;    And Order "O1" went through "submit"  
&emsp;&emsp;    When user "u2" does "reject_discount" on Order "O1"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Order "O1" fulfillment_status is "Submitted"  
&emsp;&emsp;    And Order "O1" approved_by is not set  
&emsp;&emsp;    And Order "O1" discount_percent is 0  
&emsp;&emsp;    And Order "O1" amount_total is 110.00  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Manager rejects the discount at full price
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Manager rejects the discount at full price (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d08160, at=09:19:29.429) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,429 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3110  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,429 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,429 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,429 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08160, at=09:19:29.430)   										 - 2026-12-24 09:19:29,430 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08160, at=09:19:29.431)   										 - 2026-12-24 09:19:29,431 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,431 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,431 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,431 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08050, at=09:19:29.434) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,434 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 28, product_id: 9, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e77570  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,434 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 28, product_id: 9, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e77570  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,434 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 28, product_id: 9, quantity: 11, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e77570  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,435 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 28, product_id: 9, quantity: 11, amount: 110.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e77570  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,435 - logic_logger - INFO
....Order[28] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc25b0  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,435 - logic_logger - INFO
......Customer[28] {Update - Adjusting customer: balance} id: 28, name: C1 Manager rejects the discount a 1798132769424882000, balance:  [0E-10-->] 110.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e83050  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,435 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08050, at=09:19:29.436)   										 - 2026-12-24 09:19:29,436 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08050, at=09:19:29.436)   										 - 2026-12-24 09:19:29,436 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc25b0  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,437 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc25b0  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,437 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc25b0  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,437 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08e20, at=09:19:29.440) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,440 - logic_logger - INFO
..Order[28] {Update - client} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2d00  session: 0x109d08e20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,440 - logic_logger - INFO
..Order[28] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2d00  session: 0x109d08e20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,441 - logic_logger - INFO
..Order[28] {Formula date_submitted} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.441182, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2d00  session: 0x109d08e20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,441 - logic_logger - INFO
....Item[28] {Update - Cascading order.fulfillment_status (,...)} id: 28, order_id: 28, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109c8b610  session: 0x109d08e20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,441 - logic_logger - INFO
....Item[28] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 28, order_id: 28, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109c8b610  session: 0x109d08e20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,441 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08e20, at=09:19:29.441)   										 - 2026-12-24 09:19:29,441 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08e20, at=09:19:29.442)   										 - 2026-12-24 09:19:29,442 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.441182, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2d00  session: 0x109d08e20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,442 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.441182, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2d00  session: 0x109d08e20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,442 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.441182, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2d00  session: 0x109d08e20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,442 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d089e0, at=09:19:29.445) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,445 - logic_logger - INFO
..Order[28] {Update - client} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.441182, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d089e0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,445 - logic_logger - INFO
..Order[28] {State fulfillment_status: Discount Review --reject_discount--> Submitted} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.441182, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d089e0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,445 - logic_logger - INFO
....Item[28] {Update - Cascading order.fulfillment_status (,...)} id: 28, order_id: 28, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109c88690  session: 0x109d089e0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,446 - logic_logger - INFO
....Item[28] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 28, order_id: 28, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109c88690  session: 0x109d089e0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,446 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d089e0, at=09:19:29.446)   										 - 2026-12-24 09:19:29,446 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d089e0, at=09:19:29.446)   										 - 2026-12-24 09:19:29,446 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.441182, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d089e0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,446 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.441182, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d089e0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,446 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: Manager rejects the discount at full price, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.441182, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d089e0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,447 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Non-manager approval is rejected ✅ (0.03 s)
&emsp;  Scenario: Non-manager approval is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 11 "Green Part"  
&emsp;&emsp;    And Order "O1" went through "submit"  
&emsp;&emsp;    When user "admin" does "approve_discount" on Order "O1"  
&emsp;&emsp;    Then the change is rejected with "Only a manager"  
&emsp;&emsp;    And Order "O1" fulfillment_status is "Discount Review"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Non-manager approval is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.discount_decision_by_manager  
  Item  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Non-manager approval is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109c1f9b0, at=09:19:29.462) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,462 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3040  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,462 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,462 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,462 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f9b0, at=09:19:29.464)   										 - 2026-12-24 09:19:29,464 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f9b0, at=09:19:29.464)   										 - 2026-12-24 09:19:29,464 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,464 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,464 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,464 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09480, at=09:19:29.467) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,467 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 29, product_id: 9, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109d549b0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,467 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 29, product_id: 9, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109d549b0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,467 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 29, product_id: 9, quantity: 11, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109d549b0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,468 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 29, product_id: 9, quantity: 11, amount: 110.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109d549b0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,468 - logic_logger - INFO
....Order[29] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc25b0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,468 - logic_logger - INFO
......Customer[29] {Update - Adjusting customer: balance} id: 29, name: C1 Non-manager approval is reject 1798132769458175000, balance:  [0E-10-->] 110.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e5fbd0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,468 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09480, at=09:19:29.469)   										 - 2026-12-24 09:19:29,469 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09480, at=09:19:29.470)   										 - 2026-12-24 09:19:29,470 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc25b0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,470 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc25b0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,470 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc25b0  session: 0x109d09480  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,470 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d085a0, at=09:19:29.473) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,473 - logic_logger - INFO
..Order[29] {Update - client} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,474 - logic_logger - INFO
..Order[29] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,474 - logic_logger - INFO
..Order[29] {Formula date_submitted} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.474535, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,474 - logic_logger - INFO
....Item[29] {Update - Cascading order.fulfillment_status (,...)} id: 29, order_id: 29, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109e53070  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,474 - logic_logger - INFO
....Item[29] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 29, order_id: 29, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109e53070  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,475 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d085a0, at=09:19:29.475)   										 - 2026-12-24 09:19:29,475 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d085a0, at=09:19:29.475)   										 - 2026-12-24 09:19:29,475 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.474535, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,475 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.474535, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,475 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.474535, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d085a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,475 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08af0, at=09:19:29.478) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,478 - logic_logger - INFO
..Order[29] {Update - client} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.474535, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4ae0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,478 - logic_logger - INFO
..Order[29] {State fulfillment_status: Discount Review --approve_discount--> Submitted} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.474535, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4ae0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,478 - logic_logger - INFO
..Order[29] {Formula approved_by} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.474535, approved_by:  [None-->] admin, date_approved: None, discount_percent: 0.0000  row: 0x109ea4ae0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,478 - logic_logger - INFO
..Order[29] {Formula date_approved} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.474535, approved_by:  [None-->] admin, date_approved:  [None-->] 2026-12-24 09:19:29.478858, discount_percent: 0.0000  row: 0x109ea4ae0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,478 - logic_logger - INFO
..Order[29] {Formula discount_percent} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.474535, approved_by:  [None-->] admin, date_approved:  [None-->] 2026-12-24 09:19:29.478858, discount_percent:  [0.0000-->] 10.0000  row: 0x109ea4ae0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,479 - logic_logger - INFO
..Order[29] {Constraint Failure (Order.discount_decision_by_manager): Only a manager may approve or reject a discount} id: 29, notes: Non-manager approval is rejected, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.474535, approved_by:  [None-->] admin, date_approved:  [None-->] 2026-12-24 09:19:29.478858, discount_percent:  [0.0000-->] 10.0000  row: 0x109ea4ae0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,479 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Non-manager rejection is rejected ✅ (0.02 s)
&emsp;  Scenario: Non-manager rejection is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 11 "Green Part"  
&emsp;&emsp;    And Order "O1" went through "submit"  
&emsp;&emsp;    When user "admin" does "reject_discount" on Order "O1"  
&emsp;&emsp;    Then the change is rejected with "Only a manager"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Non-manager rejection is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.discount_decision_by_manager  
  Item  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Non-manager rejection is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d09040, at=09:19:29.488) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,488 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109ea4600  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,488 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4600  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,488 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4600  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,488 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09040, at=09:19:29.489)   										 - 2026-12-24 09:19:29,489 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09040, at=09:19:29.490)   										 - 2026-12-24 09:19:29,490 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4600  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,490 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4600  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,490 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4600  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,490 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09260, at=09:19:29.493) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,493 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 30, product_id: 9, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e754f0  session: 0x109d09260  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,493 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 30, product_id: 9, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e754f0  session: 0x109d09260  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,493 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 30, product_id: 9, quantity: 11, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e754f0  session: 0x109d09260  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,493 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 30, product_id: 9, quantity: 11, amount: 110.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e754f0  session: 0x109d09260  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,493 - logic_logger - INFO
....Order[30] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4530  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,494 - logic_logger - INFO
......Customer[30] {Update - Adjusting customer: balance} id: 30, name: C1 Non-manager rejection is rejec 1798132769484468000, balance:  [0E-10-->] 110.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d449d0  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,494 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09260, at=09:19:29.495)   										 - 2026-12-24 09:19:29,495 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09260, at=09:19:29.495)   										 - 2026-12-24 09:19:29,495 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4530  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,495 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4530  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,495 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4530  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,495 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0a250, at=09:19:29.499) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,499 - logic_logger - INFO
..Order[30] {Update - client} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5090  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,499 - logic_logger - INFO
..Order[30] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5090  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,499 - logic_logger - INFO
..Order[30] {Formula date_submitted} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.499751, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5090  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,499 - logic_logger - INFO
....Item[30] {Update - Cascading order.fulfillment_status (,...)} id: 30, order_id: 30, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109ec80f0  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,500 - logic_logger - INFO
....Item[30] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 30, order_id: 30, product_id: 9, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109ec80f0  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,500 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0a250, at=09:19:29.500)   										 - 2026-12-24 09:19:29,500 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0a250, at=09:19:29.500)   										 - 2026-12-24 09:19:29,500 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.499751, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5090  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,500 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.499751, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5090  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,500 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-24 09:19:29.499751, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5090  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,500 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0a9c0, at=09:19:29.503) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,503 - logic_logger - INFO
..Order[30] {Update - client} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.499751, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4d50  session: 0x109d0a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,503 - logic_logger - INFO
..Order[30] {State fulfillment_status: Discount Review --reject_discount--> Submitted} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.499751, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4d50  session: 0x109d0a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,503 - logic_logger - INFO
..Order[30] {Constraint Failure (Order.discount_decision_by_manager): Only a manager may approve or reject a discount} id: 30, notes: Non-manager rejection is rejected, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-24 09:19:29.499751, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4d50  session: 0x109d0a9c0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,504 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Ship before payment is rejected ✅ (0.03 s)
&emsp;  Scenario: Ship before payment is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    And Order "O1" went through "submit"  
&emsp;&emsp;    When "ship" is done on Order "O1"  
&emsp;&emsp;    Then the change is rejected with "must be Paid before it ships"  
&emsp;&emsp;    And Order "O1" fulfillment_status is "Submitted"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Ship before payment is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.paid_before_ship  
  Item  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Ship before payment is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d097b0, at=09:19:29.511) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,511 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc2000  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,512 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2000  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,512 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2000  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,512 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d097b0, at=09:19:29.513)   										 - 2026-12-24 09:19:29,513 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d097b0, at=09:19:29.513)   										 - 2026-12-24 09:19:29,513 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2000  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,513 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2000  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,513 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2000  session: 0x109d097b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,513 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09040, at=09:19:29.516) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,516 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 31, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e75810  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,516 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 31, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e75810  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,516 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 31, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e75810  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,517 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 31, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e75810  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,517 - logic_logger - INFO
....Order[31] {Update - Adjusting order: item_count, amount_total} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4050  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,517 - logic_logger - INFO
......Customer[31] {Update - Adjusting customer: balance} id: 31, name: C1 Ship before payment is rejecte 1798132769507533000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d00ed0  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,517 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09040, at=09:19:29.518)   										 - 2026-12-24 09:19:29,518 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09040, at=09:19:29.518)   										 - 2026-12-24 09:19:29,518 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4050  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,519 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4050  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,519 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4050  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,519 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d096a0, at=09:19:29.522) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,522 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,522 - logic_logger - INFO
..Order[31] {State fulfillment_status: Started --submit--> Submitted} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,523 - logic_logger - INFO
..Order[31] {Formula date_submitted} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.523243, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,523 - logic_logger - INFO
....Item[31] {Update - Cascading order.fulfillment_status (,...)} id: 31, order_id: 31, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d22b70  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,523 - logic_logger - INFO
....Item[31] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 31, order_id: 31, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d22b70  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,523 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d096a0, at=09:19:29.523)   										 - 2026-12-24 09:19:29,523 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d096a0, at=09:19:29.524)   										 - 2026-12-24 09:19:29,524 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.523243, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,524 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.523243, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,524 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.523243, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d096a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,524 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08af0, at=09:19:29.526) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,526 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.523243, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4460  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,527 - logic_logger - INFO
..Order[31] {State fulfillment_status: Submitted --ship--> Shipped} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.523243, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4460  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,527 - logic_logger - INFO
..Order[31] {Formula date_shipped} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.523243, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4460  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,527 - logic_logger - INFO
....Customer[31] {Update - Adjusting customer: balance} id: 31, name: C1 Ship before payment is rejecte 1798132769507533000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e5f1d0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,527 - logic_logger - INFO
..Order[31] {Constraint Failure (Order.paid_before_ship): Order 31 must be Paid before it ships (it is Unpaid)} id: 31, notes: Ship before payment is rejected, customer_id: 31, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.523243, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4460  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,528 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Ship after payment sets date_shipped ✅ (0.04 s)
&emsp;  Scenario: Ship after payment sets date_shipped  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    And Order "O1" went through "submit, invoice, pay"  
&emsp;&emsp;    When "ship" is done on Order "O1"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Order "O1" fulfillment_status is "Shipped"  
&emsp;&emsp;    And Order "O1" date_shipped is set  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Ship after payment sets date_shipped
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Ship after payment sets date_shipped (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d089e0, at=09:19:29.537) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,537 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109ea46d0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,537 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,537 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,537 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d089e0, at=09:19:29.538)   										 - 2026-12-24 09:19:29,538 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d089e0, at=09:19:29.539)   										 - 2026-12-24 09:19:29,539 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,539 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,539 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d089e0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,539 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0abe0, at=09:19:29.542) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,542 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 32, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109c8b610  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,542 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 32, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109c8b610  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,542 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 32, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109c8b610  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,542 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 32, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109c8b610  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,542 - logic_logger - INFO
....Order[32] {Update - Adjusting order: item_count, amount_total} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4a10  session: 0x109d0abe0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,543 - logic_logger - INFO
......Customer[32] {Update - Adjusting customer: balance} id: 32, name: C1 Ship after payment sets date_s 1798132769533375000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e82a50  session: 0x109d0abe0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,543 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0abe0, at=09:19:29.544)   										 - 2026-12-24 09:19:29,544 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0abe0, at=09:19:29.544)   										 - 2026-12-24 09:19:29,544 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4a10  session: 0x109d0abe0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,544 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4a10  session: 0x109d0abe0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,544 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4a10  session: 0x109d0abe0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,544 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0acf0, at=09:19:29.548) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,548 - logic_logger - INFO
..Order[32] {Update - client} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5710  session: 0x109d0acf0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,548 - logic_logger - INFO
..Order[32] {State fulfillment_status: Started --submit--> Submitted} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5710  session: 0x109d0acf0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,548 - logic_logger - INFO
..Order[32] {Formula date_submitted} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5710  session: 0x109d0acf0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,548 - logic_logger - INFO
....Item[32] {Update - Cascading order.fulfillment_status (,...)} id: 32, order_id: 32, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109ec91d0  session: 0x109d0acf0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,549 - logic_logger - INFO
....Item[32] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 32, order_id: 32, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109ec91d0  session: 0x109d0acf0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,549 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0acf0, at=09:19:29.549)   										 - 2026-12-24 09:19:29,549 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0acf0, at=09:19:29.549)   										 - 2026-12-24 09:19:29,549 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5710  session: 0x109d0acf0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,549 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5710  session: 0x109d0acf0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,549 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5710  session: 0x109d0acf0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,549 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0b020, at=09:19:29.552) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,552 - logic_logger - INFO
..Order[32] {Update - client} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2000  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,552 - logic_logger - INFO
..Order[32] {State payment_status: Unpaid --invoice--> Invoiced} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2000  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,553 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0b020, at=09:19:29.553)   										 - 2026-12-24 09:19:29,553 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0b020, at=09:19:29.553)   										 - 2026-12-24 09:19:29,553 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2000  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,553 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2000  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,553 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2000  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,553 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f9b0, at=09:19:29.556) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,556 - logic_logger - INFO
..Order[32] {Update - client} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2dd0  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,556 - logic_logger - INFO
..Order[32] {State payment_status: Invoiced --pay--> Paid} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2dd0  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,556 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f9b0, at=09:19:29.556)   										 - 2026-12-24 09:19:29,556 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f9b0, at=09:19:29.557)   										 - 2026-12-24 09:19:29,557 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2dd0  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,557 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2dd0  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,557 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2dd0  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,557 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0ae00, at=09:19:29.559) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,559 - logic_logger - INFO
..Order[32] {Update - client} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,559 - logic_logger - INFO
..Order[32] {State fulfillment_status: Submitted --ship--> Shipped} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,560 - logic_logger - INFO
..Order[32] {Formula date_shipped} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,560 - logic_logger - INFO
....Customer[32] {Update - Adjusting customer: balance} id: 32, name: C1 Ship after payment sets date_s 1798132769533375000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d02a50  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,560 - logic_logger - INFO
....Item[32] {Update - Cascading order.fulfillment_status (,...)} id: 32, order_id: 32, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d22850  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,561 - logic_logger - INFO
....Item[32] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 32, order_id: 32, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d22850  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,561 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0ae00, at=09:19:29.561)   										 - 2026-12-24 09:19:29,561 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0ae00, at=09:19:29.561)   										 - 2026-12-24 09:19:29,561 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,561 - logic_logger - INFO
..Order[32] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,562 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,562 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: Ship after payment sets date_shipped, customer_id: 32, CreatedOn: None, date_shipped:  [None-->] 2026-12-24, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.548850, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,562 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Ship from Started is not allowed ✅ (0.02 s)
&emsp;  Scenario: Ship from Started is not allowed  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    When "ship" is done on Order "O1"  
&emsp;&emsp;    Then the change is rejected  
&emsp;&emsp;    And Order "O1" fulfillment_status is "Started"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Ship from Started is not allowed
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Ship from Started is not allowed (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d09480, at=09:19:29.573) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,573 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Ship from Started is not allowed, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc2c30  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,573 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Ship from Started is not allowed, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,573 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Ship from Started is not allowed, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,573 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09480, at=09:19:29.574)   										 - 2026-12-24 09:19:29,574 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09480, at=09:19:29.574)   										 - 2026-12-24 09:19:29,574 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: Ship from Started is not allowed, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,574 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: Ship from Started is not allowed, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,574 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: Ship from Started is not allowed, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,574 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08e20, at=09:19:29.577) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,577 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 33, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109cf2e90  session: 0x109d08e20  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,578 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 33, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109cf2e90  session: 0x109d08e20  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,578 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 33, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109cf2e90  session: 0x109d08e20  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,578 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 33, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109cf2e90  session: 0x109d08e20  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,578 - logic_logger - INFO
....Order[33] {Update - Adjusting order: item_count, amount_total} id: 33, notes: Ship from Started is not allowed, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5980  session: 0x109d08e20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,578 - logic_logger - INFO
......Customer[33] {Update - Adjusting customer: balance} id: 33, name: C1 Ship from Started is not allow 1798132769568597000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e83e50  session: 0x109d08e20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,579 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08e20, at=09:19:29.579)   										 - 2026-12-24 09:19:29,579 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08e20, at=09:19:29.580)   										 - 2026-12-24 09:19:29,580 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: Ship from Started is not allowed, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5980  session: 0x109d08e20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,580 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: Ship from Started is not allowed, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5980  session: 0x109d08e20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,580 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: Ship from Started is not allowed, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5980  session: 0x109d08e20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,580 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancel a Started Order ✅ (0.02 s)
&emsp;  Scenario: Cancel a Started Order  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    When "cancel" is done on Order "O1"  
&emsp;&emsp;    Then Order "O1" fulfillment_status is "Cancelled"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Cancel a Started Order
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Cancel a Started Order (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d0a580, at=09:19:29.593) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,593 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109ea5300  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,593 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea5300  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,593 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea5300  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,593 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0a580, at=09:19:29.594)   										 - 2026-12-24 09:19:29,594 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0a580, at=09:19:29.595)   										 - 2026-12-24 09:19:29,595 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea5300  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,595 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea5300  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,595 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea5300  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,595 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09260, at=09:19:29.598) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,598 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 34, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e74550  session: 0x109d09260  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,598 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 34, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e74550  session: 0x109d09260  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,598 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 34, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e74550  session: 0x109d09260  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,598 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 34, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e74550  session: 0x109d09260  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,599 - logic_logger - INFO
....Order[34] {Update - Adjusting order: item_count, amount_total} id: 34, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4460  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,599 - logic_logger - INFO
......Customer[34] {Update - Adjusting customer: balance} id: 34, name: C1 Cancel a Started Order 1798132769589311000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109eaafd0  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,599 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09260, at=09:19:29.600)   										 - 2026-12-24 09:19:29,600 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09260, at=09:19:29.600)   										 - 2026-12-24 09:19:29,600 - logic_logger - INFO
....Order[34] {AfterFlush Event} id: 34, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4460  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,600 - logic_logger - INFO
....Order[34] {AfterFlush Event} id: 34, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4460  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,600 - logic_logger - INFO
....Order[34] {AfterFlush Event} id: 34, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4460  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,600 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0a250, at=09:19:29.604) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,604 - logic_logger - INFO
..Order[34] {Update - client} id: 34, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5640  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,604 - logic_logger - INFO
..Order[34] {State fulfillment_status: Started --cancel--> Cancelled} id: 34, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5640  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,605 - logic_logger - INFO
....Customer[34] {Update - Adjusting customer: balance} id: 34, name: C1 Cancel a Started Order 1798132769589311000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d00650  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,605 - logic_logger - INFO
....Item[34] {Update - Cascading order.fulfillment_status (,...)} id: 34, order_id: 34, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d22990  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,606 - logic_logger - INFO
....Item[34] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 34, order_id: 34, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109d22990  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,606 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0a250, at=09:19:29.606)   										 - 2026-12-24 09:19:29,606 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0a250, at=09:19:29.606)   										 - 2026-12-24 09:19:29,606 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5640  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,606 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5640  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,606 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: Cancel a Started Order, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5640  session: 0x109d0a250  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,606 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Setting the state directly is rejected ✅ (0.02 s)
&emsp;  Scenario: Setting the state directly is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    When Order "O1" fulfillment_status is set directly to "Shipped"  
&emsp;&emsp;    Then the change is rejected  
&emsp;&emsp;    And Order "O1" fulfillment_status is "Started"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Setting the state directly is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Setting the state directly is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109c1f570, at=09:19:29.615) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,615 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Setting the state directly is rejected, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3e10  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,615 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Setting the state directly is rejected, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3e10  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,615 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Setting the state directly is rejected, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3e10  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,616 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f570, at=09:19:29.616)   										 - 2026-12-24 09:19:29,616 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f570, at=09:19:29.617)   										 - 2026-12-24 09:19:29,617 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: Setting the state directly is rejected, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3e10  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,617 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: Setting the state directly is rejected, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3e10  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,617 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: Setting the state directly is rejected, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3e10  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,617 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0a580, at=09:19:29.620) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,620 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 35, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e53430  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,620 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 35, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e53430  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,620 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 35, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e53430  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,620 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 35, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e53430  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,621 - logic_logger - INFO
....Order[35] {Update - Adjusting order: item_count, amount_total} id: 35, notes: Setting the state directly is rejected, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3110  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,621 - logic_logger - INFO
......Customer[35] {Update - Adjusting customer: balance} id: 35, name: C1 Setting the state directly is  1798132769611515000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d460d0  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,621 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0a580, at=09:19:29.622)   										 - 2026-12-24 09:19:29,622 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0a580, at=09:19:29.622)   										 - 2026-12-24 09:19:29,622 - logic_logger - INFO
....Order[35] {AfterFlush Event} id: 35, notes: Setting the state directly is rejected, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3110  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,622 - logic_logger - INFO
....Order[35] {AfterFlush Event} id: 35, notes: Setting the state directly is rejected, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3110  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,622 - logic_logger - INFO
....Order[35] {AfterFlush Event} id: 35, notes: Setting the state directly is rejected, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3110  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,622 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Green quantity counts green Items only ✅ (0.04 s)
&emsp;  Scenario: Green quantity counts green Items only  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 4 "Green Part"  
&emsp;&emsp;    And Order "O1" gets 3 "Part"  
&emsp;&emsp;    Then Order "O1" green_quantity is 4  
&emsp;&emsp;    And Item "O1-1" green is True  
&emsp;&emsp;    When the quantity of Item "O1-1" is changed to 6  
&emsp;&emsp;    Then Order "O1" green_quantity is 6  
&emsp;&emsp;    When Item "O1-1" is deleted  
&emsp;&emsp;    Then Order "O1" green_quantity is 0  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Green quantity counts green Items only
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Green quantity counts green Items only (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d08380, at=09:19:29.635) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,635 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc2a90  session: 0x109d08380  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,635 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d08380  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,635 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d08380  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,635 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08380, at=09:19:29.636)   										 - 2026-12-24 09:19:29,636 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08380, at=09:19:29.637)   										 - 2026-12-24 09:19:29,637 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d08380  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,637 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d08380  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,637 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2a90  session: 0x109d08380  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,637 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08050, at=09:19:29.640) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,640 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 36, product_id: 9, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e75810  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,640 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 36, product_id: 9, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e75810  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,640 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 36, product_id: 9, quantity: 4, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e75810  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,640 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 36, product_id: 9, quantity: 4, amount: 40.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e75810  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,640 - logic_logger - INFO
....Order[36] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,641 - logic_logger - INFO
......Customer[36] {Update - Adjusting customer: balance} id: 36, name: C1 Green quantity counts green It 1798132769631535000, balance:  [0E-10-->] 40.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e81350  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,641 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08050, at=09:19:29.642)   										 - 2026-12-24 09:19:29,642 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08050, at=09:19:29.642)   										 - 2026-12-24 09:19:29,642 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,642 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,642 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d08050  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,642 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0aad0, at=09:19:29.645) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,645 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 36, product_id: 7, quantity: 3, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e754f0  session: 0x109d0aad0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,645 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 36, product_id: 7, quantity: 3, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e754f0  session: 0x109d0aad0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,645 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 36, product_id: 7, quantity: 3, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e754f0  session: 0x109d0aad0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,646 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 36, product_id: 7, quantity: 3, amount: 300.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e754f0  session: 0x109d0aad0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,646 - logic_logger - INFO
....Order[36] {Update - Adjusting order: item_count, amount_total} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 340.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4c80  session: 0x109d0aad0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,646 - logic_logger - INFO
......Customer[36] {Update - Adjusting customer: balance} id: 36, name: C1 Green quantity counts green It 1798132769631535000, balance:  [40.0000000000-->] 340.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e80450  session: 0x109d0aad0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,647 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0aad0, at=09:19:29.647)   										 - 2026-12-24 09:19:29,647 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0aad0, at=09:19:29.648)   										 - 2026-12-24 09:19:29,648 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 340.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4c80  session: 0x109d0aad0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,648 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 340.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4c80  session: 0x109d0aad0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,648 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 340.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4c80  session: 0x109d0aad0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,648 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0ae00, at=09:19:29.655) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,655 - logic_logger - INFO
..Item[36] {Update - client} id: 36, order_id: 36, product_id: 9, quantity:  [4-->] 6, amount: 40.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109e77d90  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,655 - logic_logger - INFO
..Item[36] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 36, order_id: 36, product_id: 9, quantity:  [4-->] 6, amount: 40.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109e77d90  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,655 - logic_logger - INFO
..Item[36] {Formula amount} id: 36, order_id: 36, product_id: 9, quantity:  [4-->] 6, amount:  [40.0000000000-->] 60.00, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109e77d90  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,655 - logic_logger - INFO
....Order[36] {Update - Adjusting order: green_quantity, amount_total} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [340.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 2, green_quantity:  [4-->] 6, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc28f0  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,656 - logic_logger - INFO
......Customer[36] {Update - Adjusting customer: balance} id: 36, name: C1 Green quantity counts green It 1798132769631535000, balance:  [340.0000000000-->] 360.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d44450  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,656 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0ae00, at=09:19:29.657)   										 - 2026-12-24 09:19:29,657 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0ae00, at=09:19:29.657)   										 - 2026-12-24 09:19:29,657 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [340.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 2, green_quantity:  [4-->] 6, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc28f0  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,657 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [340.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 2, green_quantity:  [4-->] 6, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc28f0  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,657 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [340.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 2, green_quantity:  [4-->] 6, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc28f0  session: 0x109d0ae00  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,658 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f8a0, at=09:19:29.664) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,664 - logic_logger - INFO
..Item[36] {Delete - client} id: 36, order_id: 36, product_id: 9, quantity: 6, amount: 60.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109e740f0  session: 0x109c1f8a0  ins_upd_dlt: dlt, initial: dlt - 2026-12-24 09:19:29,664 - logic_logger - INFO
....Order[36] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity:  [6-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,664 - logic_logger - INFO
......Customer[36] {Update - Adjusting customer: balance} id: 36, name: C1 Green quantity counts green It 1798132769631535000, balance:  [360.0000000000-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e5e4d0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,664 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f8a0, at=09:19:29.665)   										 - 2026-12-24 09:19:29,665 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f8a0, at=09:19:29.665)   										 - 2026-12-24 09:19:29,665 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity:  [6-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,665 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity:  [6-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,665 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: Green quantity counts green Items only, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity:  [6-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,666 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Green quantity follows a Product change ✅ (0.03 s)
&emsp;  Scenario: Green quantity follows a Product change  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 4 "Green Part"  
&emsp;&emsp;    When the Product of Item "O1-1" is changed to "Part"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Item "O1-1" green is False  
&emsp;&emsp;    And Order "O1" green_quantity is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Green quantity follows a Product change
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Green quantity follows a Product change (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d08050, at=09:19:29.674) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,674 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc2c30  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,675 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,675 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,675 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08050, at=09:19:29.676)   										 - 2026-12-24 09:19:29,676 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08050, at=09:19:29.676)   										 - 2026-12-24 09:19:29,676 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,676 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,676 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2c30  session: 0x109d08050  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,676 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08380, at=09:19:29.679) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,679 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 37, product_id: 9, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e74550  session: 0x109d08380  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,679 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 37, product_id: 9, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e74550  session: 0x109d08380  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,679 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 37, product_id: 9, quantity: 4, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e74550  session: 0x109d08380  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,680 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 37, product_id: 9, quantity: 4, amount: 40.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e74550  session: 0x109d08380  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,680 - logic_logger - INFO
....Order[37] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 37, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2000  session: 0x109d08380  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,680 - logic_logger - INFO
......Customer[37] {Update - Adjusting customer: balance} id: 37, name: C1 Green quantity follows a Produ 1798132769670697000, balance:  [0E-10-->] 40.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d035d0  session: 0x109d08380  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,681 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08380, at=09:19:29.681)   										 - 2026-12-24 09:19:29,681 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08380, at=09:19:29.682)   										 - 2026-12-24 09:19:29,682 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2000  session: 0x109d08380  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,682 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2000  session: 0x109d08380  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,682 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2000  session: 0x109d08380  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,682 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08af0, at=09:19:29.685) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,685 - logic_logger - INFO
..Item[38] {Update - client} id: 38, order_id: 37, product_id:  [9-->] 7, quantity: 4, amount: 40.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109c8bbb0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,685 - logic_logger - INFO
..Item[38] {copy_rules for role: product - green, unit_price} id: 38, order_id: 37, product_id:  [9-->] 7, quantity: 4, amount: 40.0000000000, unit_price:  [10.0000000000-->] 100.0000000000, green:  [True-->] False, discount_percent: 0.0000  row: 0x109c8bbb0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,686 - logic_logger - INFO
..Item[38] {Formula amount} id: 38, order_id: 37, product_id:  [9-->] 7, quantity: 4, amount:  [40.0000000000-->] 400.00, unit_price:  [10.0000000000-->] 100.0000000000, green:  [True-->] False, discount_percent: 0.0000  row: 0x109c8bbb0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,686 - logic_logger - INFO
....Order[37] {Update - Adjusting order: green_quantity, amount_total} id: 37, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity:  [4-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,686 - logic_logger - INFO
......Customer[37] {Update - Adjusting customer: balance} id: 37, name: C1 Green quantity follows a Produ 1798132769670697000, balance:  [40.0000000000-->] 400.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e839d0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,686 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08af0, at=09:19:29.687)   										 - 2026-12-24 09:19:29,687 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08af0, at=09:19:29.687)   										 - 2026-12-24 09:19:29,687 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity:  [4-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,688 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity:  [4-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,688 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: Green quantity follows a Product change, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity:  [4-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,688 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Item count follows inserts and deletes ✅ (0.03 s)
&emsp;  Scenario: Item count follows inserts and deletes  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 1 "Part"  
&emsp;&emsp;    And Order "O1" gets 1 "Other Part"  
&emsp;&emsp;    Then Order "O1" item_count is 2  
&emsp;&emsp;    When Item "O1-2" is deleted  
&emsp;&emsp;    Then Order "O1" item_count is 1  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Item count follows inserts and deletes
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Item count follows inserts and deletes (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d09370, at=09:19:29.700) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,700 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3110  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,700 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,700 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,700 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09370, at=09:19:29.701)   										 - 2026-12-24 09:19:29,701 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09370, at=09:19:29.701)   										 - 2026-12-24 09:19:29,701 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,701 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,701 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,701 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0a580, at=09:19:29.704) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,704 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 38, product_id: 7, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e53bb0  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,704 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 38, product_id: 7, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e53bb0  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,704 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 38, product_id: 7, quantity: 1, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e53bb0  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,705 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 38, product_id: 7, quantity: 1, amount: 100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e53bb0  session: 0x109d0a580  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,705 - logic_logger - INFO
....Order[38] {Update - Adjusting order: item_count, amount_total} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea54a0  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,705 - logic_logger - INFO
......Customer[38] {Update - Adjusting customer: balance} id: 38, name: C1 Item count follows inserts and 1798132769695818000, balance:  [0E-10-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109eaa2d0  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,705 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0a580, at=09:19:29.706)   										 - 2026-12-24 09:19:29,706 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0a580, at=09:19:29.706)   										 - 2026-12-24 09:19:29,706 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea54a0  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,706 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea54a0  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,706 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea54a0  session: 0x109d0a580  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,706 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09260, at=09:19:29.710) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,710 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 38, product_id: 8, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109d23070  session: 0x109d09260  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,710 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 38, product_id: 8, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109d23070  session: 0x109d09260  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,710 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 38, product_id: 8, quantity: 1, amount: None, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x109d23070  session: 0x109d09260  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,710 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 38, product_id: 8, quantity: 1, amount: 50.00, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x109d23070  session: 0x109d09260  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,711 - logic_logger - INFO
....Order[38] {Update - Adjusting order: item_count, amount_total} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2b60  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,711 - logic_logger - INFO
......Customer[38] {Update - Adjusting customer: balance} id: 38, name: C1 Item count follows inserts and 1798132769695818000, balance:  [100.0000000000-->] 150.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d01050  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,711 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09260, at=09:19:29.712)   										 - 2026-12-24 09:19:29,712 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09260, at=09:19:29.712)   										 - 2026-12-24 09:19:29,712 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2b60  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,712 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2b60  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,712 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2b60  session: 0x109d09260  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,712 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f8a0, at=09:19:29.718) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,718 - logic_logger - INFO
..Item[40] {Delete - client} id: 40, order_id: 38, product_id: 8, quantity: 1, amount: 50.0000000000, unit_price: 50.0000000000, green: False, discount_percent: 0.0000  row: 0x109c8b750  session: 0x109c1f8a0  ins_upd_dlt: dlt, initial: dlt - 2026-12-24 09:19:29,718 - logic_logger - INFO
....Order[38] {Update - Adjusting order: item_count, amount_total} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [150.0000000000-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,718 - logic_logger - INFO
......Customer[38] {Update - Adjusting customer: balance} id: 38, name: C1 Item count follows inserts and 1798132769695818000, balance:  [150.0000000000-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e5edd0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,719 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f8a0, at=09:19:29.719)   										 - 2026-12-24 09:19:29,719 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f8a0, at=09:19:29.720)   										 - 2026-12-24 09:19:29,720 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [150.0000000000-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,720 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [150.0000000000-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,720 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: Item count follows inserts and deletes, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [150.0000000000-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3e10  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,720 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order discount set directly is rejected ✅ (0.02 s)
&emsp;  Scenario: Order discount set directly is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Green Part"  
&emsp;&emsp;    When Order "O1" discount_percent is set directly to 10  
&emsp;&emsp;    Then the change is rejected with "set only by Approve Discount"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order discount set directly is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. Constraint Order.discount_by_approval  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order discount set directly is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d09370, at=09:19:29.729) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,729 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Order discount set directly is rejected, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3110  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,729 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Order discount set directly is rejected, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,729 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Order discount set directly is rejected, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,729 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09370, at=09:19:29.730)   										 - 2026-12-24 09:19:29,730 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09370, at=09:19:29.731)   										 - 2026-12-24 09:19:29,731 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: Order discount set directly is rejected, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,731 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: Order discount set directly is rejected, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,731 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: Order discount set directly is rejected, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3110  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,731 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08160, at=09:19:29.734) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,734 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 39, product_id: 9, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109d22490  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,734 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 39, product_id: 9, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109d22490  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,734 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 39, product_id: 9, quantity: 2, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109d22490  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,734 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 39, product_id: 9, quantity: 2, amount: 20.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109d22490  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,734 - logic_logger - INFO
....Order[39] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 39, notes: Order discount set directly is rejected, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,735 - logic_logger - INFO
......Customer[39] {Update - Adjusting customer: balance} id: 39, name: C1 Order discount set directly is 1798132769725408000, balance:  [0E-10-->] 20.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d474d0  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,735 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08160, at=09:19:29.736)   										 - 2026-12-24 09:19:29,736 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08160, at=09:19:29.736)   										 - 2026-12-24 09:19:29,736 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: Order discount set directly is rejected, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,736 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: Order discount set directly is rejected, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,736 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: Order discount set directly is rejected, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3d40  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,736 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08af0, at=09:19:29.740) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,740 - logic_logger - INFO
..Order[39] {Update - client} id: 39, notes: Order discount set directly is rejected, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent:  [0.0000-->] 10  row: 0x109cc24e0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,740 - logic_logger - INFO
..Order[39] {Constraint Failure (Order.discount_by_approval): Order 39: the discount is set only by Approve Discount} id: 39, notes: Order discount set directly is rejected, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent:  [0.0000-->] 10  row: 0x109cc24e0  session: 0x109d08af0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,740 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Item discount set directly is ignored ✅ (0.02 s)
&emsp;  Scenario: Item discount set directly is ignored  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Green Part"  
&emsp;&emsp;    When Item "O1-1" discount_percent is set directly to 10  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Item "O1-1" discount_percent is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Item discount set directly is ignored
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Item discount set directly is ignored (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d0acf0, at=09:19:29.748) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,748 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Item discount set directly is ignored, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109ea46d0  session: 0x109d0acf0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,748 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Item discount set directly is ignored, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d0acf0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,748 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Item discount set directly is ignored, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d0acf0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,748 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0acf0, at=09:19:29.749)   										 - 2026-12-24 09:19:29,749 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0acf0, at=09:19:29.749)   										 - 2026-12-24 09:19:29,749 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: Item discount set directly is ignored, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d0acf0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,749 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: Item discount set directly is ignored, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d0acf0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,749 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: Item discount set directly is ignored, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d0acf0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,749 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0b020, at=09:19:29.753) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,753 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 40, product_id: 9, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e779d0  session: 0x109d0b020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,753 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 40, product_id: 9, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e779d0  session: 0x109d0b020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,753 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 40, product_id: 9, quantity: 2, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e779d0  session: 0x109d0b020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,753 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 40, product_id: 9, quantity: 2, amount: 20.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x109e779d0  session: 0x109d0b020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,753 - logic_logger - INFO
....Order[40] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 40, notes: Item discount set directly is ignored, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4600  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,753 - logic_logger - INFO
......Customer[40] {Update - Adjusting customer: balance} id: 40, name: C1 Item discount set directly is  1798132769744057000, balance:  [0E-10-->] 20.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e831d0  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,754 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0b020, at=09:19:29.754)   										 - 2026-12-24 09:19:29,754 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0b020, at=09:19:29.755)   										 - 2026-12-24 09:19:29,755 - logic_logger - INFO
....Order[40] {AfterFlush Event} id: 40, notes: Item discount set directly is ignored, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4600  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,755 - logic_logger - INFO
....Order[40] {AfterFlush Event} id: 40, notes: Item discount set directly is ignored, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4600  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,755 - logic_logger - INFO
....Order[40] {AfterFlush Event} id: 40, notes: Item discount set directly is ignored, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4600  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,755 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0a140, at=09:19:29.758) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,758 - logic_logger - INFO
..Item[42] {Ignored - client changes to derived attributes: discount_percent [10, kept 0.0000]} id: 42, order_id: 40, product_id: 9, quantity: 2, amount: 20.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109ecc870  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,759 - logic_logger - INFO
..Item[42] {Update - client} id: 42, order_id: 40, product_id: 9, quantity: 2, amount: 20.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109ecc870  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,759 - logic_logger - INFO
..Item[42] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 42, order_id: 40, product_id: 9, quantity: 2, amount: 20.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109ecc870  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,759 - logic_logger - INFO
..Item[42] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 42, order_id: 40, product_id: 9, quantity: 2, amount: 20.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x109ecc870  session: 0x109d0a140  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,759 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0a140, at=09:19:29.759)   										 - 2026-12-24 09:19:29,759 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0a140, at=09:19:29.759)   										 - 2026-12-24 09:19:29,759 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: date_shipped set directly is rejected ✅ (0.02 s)
&emsp;  Scenario: date_shipped set directly is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    When Order "O1" date_shipped is set directly to "2026-12-01"  
&emsp;&emsp;    Then the change is rejected with "set only by Ship"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: date_shipped set directly is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. Constraint Order.date_shipped_by_ship  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: date_shipped set directly is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109c1f570, at=09:19:29.768) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,768 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: date_shipped set directly is rejected, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3ad0  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,768 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: date_shipped set directly is rejected, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ad0  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,769 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: date_shipped set directly is rejected, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ad0  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,769 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f570, at=09:19:29.770)   										 - 2026-12-24 09:19:29,770 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f570, at=09:19:29.770)   										 - 2026-12-24 09:19:29,770 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: date_shipped set directly is rejected, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ad0  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,770 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: date_shipped set directly is rejected, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ad0  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,770 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: date_shipped set directly is rejected, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ad0  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,770 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f9b0, at=09:19:29.773) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,773 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 41, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e74370  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,773 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 41, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e74370  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,773 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 41, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e74370  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,774 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 41, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e74370  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,774 - logic_logger - INFO
....Order[41] {Update - Adjusting order: item_count, amount_total} id: 41, notes: date_shipped set directly is rejected, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,774 - logic_logger - INFO
......Customer[41] {Update - Adjusting customer: balance} id: 41, name: C1 date_shipped set directly is r 1798132769764341000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e82850  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,774 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f9b0, at=09:19:29.775)   										 - 2026-12-24 09:19:29,775 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f9b0, at=09:19:29.775)   										 - 2026-12-24 09:19:29,775 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: date_shipped set directly is rejected, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,775 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: date_shipped set directly is rejected, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,775 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: date_shipped set directly is rejected, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,775 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0b020, at=09:19:29.780) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,780 - logic_logger - INFO
..Order[41] {Update - client} id: 41, notes: date_shipped set directly is rejected, customer_id: 41, CreatedOn: None, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,780 - logic_logger - INFO
....Customer[41] {Update - Adjusting customer: balance} id: 41, name: C1 date_shipped set directly is r 1798132769764341000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d445d0  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,780 - logic_logger - INFO
..Order[41] {Constraint Failure (Order.date_shipped_by_ship): Order 41: date_shipped is set only by Ship} id: 41, notes: date_shipped set directly is rejected, customer_id: 41, CreatedOn: None, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,781 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting a Started Order reduces the balance ✅ (0.02 s)
&emsp;  Scenario: Deleting a Started Order reduces the balance  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    When Order "O1" is deleted  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Order "O1" no longer exists  
&emsp;&emsp;    And Customer "C1" balance is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting a Started Order reduces the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Deleting a Started Order reduces the balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d085a0, at=09:19:29.788) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,788 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109ea4600  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,788 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4600  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,788 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4600  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,788 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d085a0, at=09:19:29.789)   										 - 2026-12-24 09:19:29,789 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d085a0, at=09:19:29.790)   										 - 2026-12-24 09:19:29,790 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4600  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,790 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4600  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,790 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4600  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,790 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08160, at=09:19:29.793) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,793 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 42, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109c8b890  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,793 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 42, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109c8b890  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,793 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 42, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109c8b890  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,793 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 42, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109c8b890  session: 0x109d08160  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,794 - logic_logger - INFO
....Order[42] {Update - Adjusting order: item_count, amount_total} id: 42, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4e20  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,794 - logic_logger - INFO
......Customer[42] {Update - Adjusting customer: balance} id: 42, name: C1 Deleting a Started Order reduc 1798132769784466000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e5ead0  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,794 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08160, at=09:19:29.795)   										 - 2026-12-24 09:19:29,795 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08160, at=09:19:29.795)   										 - 2026-12-24 09:19:29,795 - logic_logger - INFO
....Order[42] {AfterFlush Event} id: 42, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4e20  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,795 - logic_logger - INFO
....Order[42] {AfterFlush Event} id: 42, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4e20  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,795 - logic_logger - INFO
....Order[42] {AfterFlush Event} id: 42, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4e20  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,795 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09040, at=09:19:29.799) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,799 - logic_logger - INFO
..Order[42] {Delete - client} id: 42, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d09040  ins_upd_dlt: dlt, initial: dlt - 2026-12-24 09:19:29,799 - logic_logger - INFO
....Customer[42] {Update - Adjusting customer: balance} id: 42, name: C1 Deleting a Started Order reduc 1798132769784466000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109ccb4d0  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,799 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09040, at=09:19:29.800)   										 - 2026-12-24 09:19:29,800 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09040, at=09:19:29.800)   										 - 2026-12-24 09:19:29,800 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d09040  ins_upd_dlt: dlt, initial: dlt - 2026-12-24 09:19:29,800 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d09040  ins_upd_dlt: dlt, initial: dlt - 2026-12-24 09:19:29,800 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: Deleting a Started Order reduces the balance, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4870  session: 0x109d09040  ins_upd_dlt: dlt, initial: dlt - 2026-12-24 09:19:29,800 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting a Submitted Order is rejected ✅ (0.03 s)
&emsp;  Scenario: Deleting a Submitted Order is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    And Order "O1" went through "submit"  
&emsp;&emsp;    When Order "O1" is deleted  
&emsp;&emsp;    Then the change is rejected with "can be changed only by its actions"  
&emsp;&emsp;    And Order "O1" fulfillment_status is "Submitted"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting a Submitted Order is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.order_locked  
  Item  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Deleting a Submitted Order is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109c1f570, at=09:19:29.811) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,811 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc36c0  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,811 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc36c0  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,811 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc36c0  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,811 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f570, at=09:19:29.812)   										 - 2026-12-24 09:19:29,812 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f570, at=09:19:29.813)   										 - 2026-12-24 09:19:29,813 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc36c0  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,813 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc36c0  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,813 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc36c0  session: 0x109c1f570  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,813 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f8a0, at=09:19:29.816) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,816 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 43, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x1099fc0f0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,816 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 43, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x1099fc0f0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,816 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 43, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x1099fc0f0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,817 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 43, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x1099fc0f0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,817 - logic_logger - INFO
....Order[43] {Update - Adjusting order: item_count, amount_total} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,817 - logic_logger - INFO
......Customer[43] {Update - Adjusting customer: balance} id: 43, name: C1 Deleting a Submitted Order is  1798132769807164000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e83450  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,817 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f8a0, at=09:19:29.818)   										 - 2026-12-24 09:19:29,818 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f8a0, at=09:19:29.818)   										 - 2026-12-24 09:19:29,818 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,818 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,818 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc24e0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,818 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09040, at=09:19:29.822) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,822 - logic_logger - INFO
..Order[43] {Update - client} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,822 - logic_logger - INFO
..Order[43] {State fulfillment_status: Started --submit--> Submitted} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,823 - logic_logger - INFO
..Order[43] {Formula date_submitted} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.823145, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,823 - logic_logger - INFO
....Item[45] {Update - Cascading order.fulfillment_status (,...)} id: 45, order_id: 43, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e77890  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,823 - logic_logger - INFO
....Item[45] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 45, order_id: 43, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e77890  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,823 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09040, at=09:19:29.823)   										 - 2026-12-24 09:19:29,823 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09040, at=09:19:29.824)   										 - 2026-12-24 09:19:29,824 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.823145, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,824 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.823145, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,824 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.823145, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,824 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08160, at=09:19:29.826) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,826 - logic_logger - INFO
..Order[43] {Delete - client} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.823145, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3110  session: 0x109d08160  ins_upd_dlt: dlt, initial: dlt - 2026-12-24 09:19:29,826 - logic_logger - INFO
....Customer[43] {Update - Adjusting customer: balance} id: 43, name: C1 Deleting a Submitted Order is  1798132769807164000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e83850  session: 0x109d08160  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,827 - logic_logger - INFO
..Order[43] {Constraint Failure (Order.order_locked): Order 43 is Submitted: it can be changed only by its actions} id: 43, notes: Deleting a Submitted Order is rejected, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.823145, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3110  session: 0x109d08160  ins_upd_dlt: dlt, initial: dlt - 2026-12-24 09:19:29,827 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Notes change while Started is accepted ✅ (0.02 s)
&emsp;  Scenario: Notes change while Started is accepted  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    When Order "O1" notes is set directly to "rush"  
&emsp;&emsp;    Then the change is accepted  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Notes change while Started is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Notes change while Started is accepted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d0abe0, at=09:19:29.837) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,837 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Notes change while Started is accepted, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109ea5570  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,837 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Notes change while Started is accepted, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea5570  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,837 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Notes change while Started is accepted, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea5570  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,837 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0abe0, at=09:19:29.838)   										 - 2026-12-24 09:19:29,838 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0abe0, at=09:19:29.838)   										 - 2026-12-24 09:19:29,838 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: Notes change while Started is accepted, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea5570  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,838 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: Notes change while Started is accepted, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea5570  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,838 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: Notes change while Started is accepted, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea5570  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,838 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0b020, at=09:19:29.842) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,842 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 44, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e742d0  session: 0x109d0b020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,842 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 44, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e742d0  session: 0x109d0b020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,842 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 44, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e742d0  session: 0x109d0b020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,842 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 44, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e742d0  session: 0x109d0b020  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,842 - logic_logger - INFO
....Order[44] {Update - Adjusting order: item_count, amount_total} id: 44, notes: Notes change while Started is accepted, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5300  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,842 - logic_logger - INFO
......Customer[44] {Update - Adjusting customer: balance} id: 44, name: C1 Notes change while Started is  1798132769832499000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109c576d0  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,843 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0b020, at=09:19:29.843)   										 - 2026-12-24 09:19:29,843 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0b020, at=09:19:29.844)   										 - 2026-12-24 09:19:29,844 - logic_logger - INFO
....Order[44] {AfterFlush Event} id: 44, notes: Notes change while Started is accepted, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5300  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,844 - logic_logger - INFO
....Order[44] {AfterFlush Event} id: 44, notes: Notes change while Started is accepted, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5300  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,844 - logic_logger - INFO
....Order[44] {AfterFlush Event} id: 44, notes: Notes change while Started is accepted, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5300  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,844 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08d10, at=09:19:29.847) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,847 - logic_logger - INFO
..Order[44] {Update - client} id: 44, notes:  [Notes change while Started is accepted-->] rush, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4e20  session: 0x109d08d10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,848 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08d10, at=09:19:29.848)   										 - 2026-12-24 09:19:29,848 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08d10, at=09:19:29.848)   										 - 2026-12-24 09:19:29,849 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes:  [Notes change while Started is accepted-->] rush, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4e20  session: 0x109d08d10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,849 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes:  [Notes change while Started is accepted-->] rush, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4e20  session: 0x109d08d10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,849 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes:  [Notes change while Started is accepted-->] rush, customer_id: 44, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4e20  session: 0x109d08d10  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,849 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Notes change after Submit is rejected ✅ (0.02 s)
&emsp;  Scenario: Notes change after Submit is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    And Order "O1" went through "submit"  
&emsp;&emsp;    When Order "O1" notes is set directly to "rush"  
&emsp;&emsp;    Then the change is rejected with "can be changed only by its actions"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Notes change after Submit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.order_locked  
  Item  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Notes change after Submit is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109c1f8a0, at=09:19:29.857) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,857 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc2750  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,857 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,857 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,857 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f8a0, at=09:19:29.858)   										 - 2026-12-24 09:19:29,858 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f8a0, at=09:19:29.859)   										 - 2026-12-24 09:19:29,859 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,859 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,859 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc2750  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,859 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f9b0, at=09:19:29.862) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,862 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 45, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e742d0  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,862 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 45, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e742d0  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,862 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 45, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e742d0  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,863 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 45, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e742d0  session: 0x109c1f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,863 - logic_logger - INFO
....Order[45] {Update - Adjusting order: item_count, amount_total} id: 45, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2820  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,863 - logic_logger - INFO
......Customer[45] {Update - Adjusting customer: balance} id: 45, name: C1 Notes change after Submit is r 1798132769852929000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e80fd0  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,863 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f9b0, at=09:19:29.864)   										 - 2026-12-24 09:19:29,864 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f9b0, at=09:19:29.864)   										 - 2026-12-24 09:19:29,864 - logic_logger - INFO
....Order[45] {AfterFlush Event} id: 45, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2820  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,864 - logic_logger - INFO
....Order[45] {AfterFlush Event} id: 45, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2820  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,864 - logic_logger - INFO
....Order[45] {AfterFlush Event} id: 45, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2820  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,864 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0b020, at=09:19:29.868) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,868 - logic_logger - INFO
..Order[45] {Update - client} id: 45, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,868 - logic_logger - INFO
..Order[45] {State fulfillment_status: Started --submit--> Submitted} id: 45, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,869 - logic_logger - INFO
..Order[45] {Formula date_submitted} id: 45, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.869225, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,869 - logic_logger - INFO
....Item[47] {Update - Cascading order.fulfillment_status (,...)} id: 47, order_id: 45, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109c8b890  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,869 - logic_logger - INFO
....Item[47] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 47, order_id: 45, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109c8b890  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,869 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0b020, at=09:19:29.869)   										 - 2026-12-24 09:19:29,869 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0b020, at=09:19:29.870)   										 - 2026-12-24 09:19:29,870 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.869225, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,870 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.869225, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,870 - logic_logger - INFO
..Order[45] {AfterFlush Event} id: 45, notes: Notes change after Submit is rejected, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.869225, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc1a50  session: 0x109d0b020  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,870 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0abe0, at=09:19:29.873) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,873 - logic_logger - INFO
..Order[45] {Update - client} id: 45, notes:  [Notes change after Submit is rejected-->] rush, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.869225, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3110  session: 0x109d0abe0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,873 - logic_logger - INFO
..Order[45] {Constraint Failure (Order.order_locked): Order 45 is Submitted: it can be changed only by its actions} id: 45, notes:  [Notes change after Submit is rejected-->] rush, customer_id: 45, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.869225, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3110  session: 0x109d0abe0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,873 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Item quantity after Submit is rejected ✅ (0.02 s)
&emsp;  Scenario: Item quantity after Submit is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    And Order "O1" went through "submit"  
&emsp;&emsp;    When the quantity of Item "O1-1" is changed to 3  
&emsp;&emsp;    Then the change is rejected with "no longer Started"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Item quantity after Submit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    16. Constraint Item.item_locked  
```
**Logic Log** in Scenario: Item quantity after Submit is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d09370, at=09:19:29.881) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,881 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3040  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,881 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,881 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,881 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09370, at=09:19:29.882)   										 - 2026-12-24 09:19:29,882 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09370, at=09:19:29.883)   										 - 2026-12-24 09:19:29,883 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,883 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,883 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3040  session: 0x109d09370  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,883 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09040, at=09:19:29.886) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,886 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 46, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e53930  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,886 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 46, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e53930  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,886 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 46, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e53930  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,886 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 46, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e53930  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,886 - logic_logger - INFO
....Order[46] {Update - Adjusting order: item_count, amount_total} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4a10  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,887 - logic_logger - INFO
......Customer[46] {Update - Adjusting customer: balance} id: 46, name: C1 Item quantity after Submit is  1798132769876882000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e5f750  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,887 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09040, at=09:19:29.888)   										 - 2026-12-24 09:19:29,888 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09040, at=09:19:29.888)   										 - 2026-12-24 09:19:29,888 - logic_logger - INFO
....Order[46] {AfterFlush Event} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4a10  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,888 - logic_logger - INFO
....Order[46] {AfterFlush Event} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4a10  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,888 - logic_logger - INFO
....Order[46] {AfterFlush Event} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4a10  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,888 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0a360, at=09:19:29.892) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,892 - logic_logger - INFO
..Order[46] {Update - client} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea47a0  session: 0x109d0a360  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,892 - logic_logger - INFO
..Order[46] {State fulfillment_status: Started --submit--> Submitted} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea47a0  session: 0x109d0a360  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,892 - logic_logger - INFO
..Order[46] {Formula date_submitted} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.892924, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea47a0  session: 0x109d0a360  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,892 - logic_logger - INFO
....Item[48] {Update - Cascading order.fulfillment_status (,...)} id: 48, order_id: 46, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109ece670  session: 0x109d0a360  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,893 - logic_logger - INFO
....Item[48] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 48, order_id: 46, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109ece670  session: 0x109d0a360  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,893 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0a360, at=09:19:29.893)   										 - 2026-12-24 09:19:29,893 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0a360, at=09:19:29.893)   										 - 2026-12-24 09:19:29,893 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.892924, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea47a0  session: 0x109d0a360  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,893 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.892924, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea47a0  session: 0x109d0a360  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,893 - logic_logger - INFO
..Order[46] {AfterFlush Event} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.892924, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea47a0  session: 0x109d0a360  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,893 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09ae0, at=09:19:29.896) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,896 - logic_logger - INFO
..Item[48] {Update - client} id: 48, order_id: 46, product_id: 7, quantity:  [2-->] 3, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109ecccd0  session: 0x109d09ae0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,896 - logic_logger - INFO
..Item[48] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 48, order_id: 46, product_id: 7, quantity:  [2-->] 3, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109ecccd0  session: 0x109d09ae0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,896 - logic_logger - INFO
..Item[48] {Formula amount} id: 48, order_id: 46, product_id: 7, quantity:  [2-->] 3, amount:  [200.0000000000-->] 300.00, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109ecccd0  session: 0x109d09ae0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,896 - logic_logger - INFO
....Order[46] {Update - Adjusting order: amount_total} id: 46, notes: Item quantity after Submit is rejected, customer_id: 46, CreatedOn: None, date_shipped: None, amount_total:  [200.0000000000-->] 300.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.892924, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4120  session: 0x109d09ae0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,897 - logic_logger - INFO
......Customer[46] {Update - Adjusting customer: balance} id: 46, name: C1 Item quantity after Submit is  1798132769876882000, balance:  [200.0000000000-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d038d0  session: 0x109d09ae0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,897 - logic_logger - INFO
..Item[48] {Constraint Failure (Item.item_locked): Item 48: its Order is no longer Started, so it can be changed only by the Order's actions} id: 48, order_id: 46, product_id: 7, quantity:  [2-->] 3, amount:  [200.0000000000-->] 300.00, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109ecccd0  session: 0x109d09ae0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,898 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Adding an Item after Submit is rejected ✅ (0.03 s)
&emsp;  Scenario: Adding an Item after Submit is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    And Order "O1" went through "submit"  
&emsp;&emsp;    When Order "O1" gets 1 "Part"  
&emsp;&emsp;    Then the change is rejected with "can be changed only by"  
&emsp;&emsp;    And Order "O1" amount_total is 200.00  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Adding an Item after Submit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.order_locked  
  Item  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Adding an Item after Submit is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d099d0, at=09:19:29.905) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,905 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109ea46d0  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,906 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,906 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,906 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d099d0, at=09:19:29.907)   										 - 2026-12-24 09:19:29,907 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d099d0, at=09:19:29.907)   										 - 2026-12-24 09:19:29,907 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,907 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,907 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea46d0  session: 0x109d099d0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,908 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f8a0, at=09:19:29.911) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,911 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 47, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109d23cf0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,911 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 47, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109d23cf0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,911 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 47, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d23cf0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,911 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 47, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109d23cf0  session: 0x109c1f8a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,911 - logic_logger - INFO
....Order[47] {Update - Adjusting order: item_count, amount_total} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,911 - logic_logger - INFO
......Customer[47] {Update - Adjusting customer: balance} id: 47, name: C1 Adding an Item after Submit is 1798132769901456000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e839d0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,912 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f8a0, at=09:19:29.912)   										 - 2026-12-24 09:19:29,912 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f8a0, at=09:19:29.913)   										 - 2026-12-24 09:19:29,913 - logic_logger - INFO
....Order[47] {AfterFlush Event} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,913 - logic_logger - INFO
....Order[47] {AfterFlush Event} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,913 - logic_logger - INFO
....Order[47] {AfterFlush Event} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3ee0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,913 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f570, at=09:19:29.917) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,917 - logic_logger - INFO
..Order[47] {Update - client} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,917 - logic_logger - INFO
..Order[47] {State fulfillment_status: Started --submit--> Submitted} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,917 - logic_logger - INFO
..Order[47] {Formula date_submitted} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.917737, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,917 - logic_logger - INFO
....Item[49] {Update - Cascading order.fulfillment_status (,...)} id: 49, order_id: 47, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e77110  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,918 - logic_logger - INFO
....Item[49] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 49, order_id: 47, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109e77110  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,918 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f570, at=09:19:29.918)   										 - 2026-12-24 09:19:29,918 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f570, at=09:19:29.918)   										 - 2026-12-24 09:19:29,918 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.917737, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,918 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.917737, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,918 - logic_logger - INFO
..Order[47] {AfterFlush Event} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.917737, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109c1f570  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,918 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08490, at=09:19:29.920) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,920 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 47, product_id: 7, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109c8b750  session: 0x109d08490  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,921 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 47, product_id: 7, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109c8b750  session: 0x109d08490  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,921 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 47, product_id: 7, quantity: 1, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109c8b750  session: 0x109d08490  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,921 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 47, product_id: 7, quantity: 1, amount: 100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109c8b750  session: 0x109d08490  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,921 - logic_logger - INFO
....Order[47] {Update - Adjusting order: item_count, amount_total} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total:  [200.0000000000-->] 300.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.917737, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d08490  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,921 - logic_logger - INFO
......Customer[47] {Update - Adjusting customer: balance} id: 47, name: C1 Adding an Item after Submit is 1798132769901456000, balance:  [200.0000000000-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e81450  session: 0x109d08490  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,922 - logic_logger - INFO
....Order[47] {Constraint Failure (Order.order_locked): Order 47 is Submitted: it can be changed only by its actions} id: 47, notes: Adding an Item after Submit is rejected, customer_id: 47, CreatedOn: None, date_shipped: None, amount_total:  [200.0000000000-->] 300.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.917737, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109d08490  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,922 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Order Payment  

&nbsp;
&nbsp;

#### Scenario: New Order is Unpaid ✅ (0.02 s)
&emsp;  Scenario: New Order is Unpaid  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    When an Order "O1" for "C1" gets 1 "Part"  
&emsp;&emsp;    Then Order "O1" payment_status is "Unpaid"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: New Order is Unpaid
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
  Item  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: New Order is Unpaid (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d09040, at=09:19:29.932) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,932 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: New Order is Unpaid, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109ea4940  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,932 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: New Order is Unpaid, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4940  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,932 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: New Order is Unpaid, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4940  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,932 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09040, at=09:19:29.933)   										 - 2026-12-24 09:19:29,933 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09040, at=09:19:29.933)   										 - 2026-12-24 09:19:29,933 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: New Order is Unpaid, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4940  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,934 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: New Order is Unpaid, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4940  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,934 - logic_logger - INFO
..Order[48] {AfterFlush Event} id: 48, notes: New Order is Unpaid, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea4940  session: 0x109d09040  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,934 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09f20, at=09:19:29.937) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,937 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 48, product_id: 7, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e77610  session: 0x109d09f20  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,937 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 48, product_id: 7, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e77610  session: 0x109d09f20  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,937 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 48, product_id: 7, quantity: 1, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e77610  session: 0x109d09f20  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,937 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 48, product_id: 7, quantity: 1, amount: 100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e77610  session: 0x109d09f20  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,937 - logic_logger - INFO
....Order[48] {Update - Adjusting order: item_count, amount_total} id: 48, notes: New Order is Unpaid, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5710  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,937 - logic_logger - INFO
......Customer[48] {Update - Adjusting customer: balance} id: 48, name: C1 New Order is Unpaid 1798132769928151000, balance:  [0E-10-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d44ad0  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,938 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09f20, at=09:19:29.939)   										 - 2026-12-24 09:19:29,939 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09f20, at=09:19:29.939)   										 - 2026-12-24 09:19:29,939 - logic_logger - INFO
....Order[48] {AfterFlush Event} id: 48, notes: New Order is Unpaid, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5710  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,939 - logic_logger - INFO
....Order[48] {AfterFlush Event} id: 48, notes: New Order is Unpaid, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5710  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,939 - logic_logger - INFO
....Order[48] {AfterFlush Event} id: 48, notes: New Order is Unpaid, customer_id: 48, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea5710  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,939 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Invoice a Submitted Order, then pay it ✅ (0.03 s)
&emsp;  Scenario: Invoice a Submitted Order, then pay it  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    And Order "O1" went through "submit"  
&emsp;&emsp;    When "invoice" is done on Order "O1"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Order "O1" payment_status is "Invoiced"  
&emsp;&emsp;    When "pay" is done on Order "O1"  
&emsp;&emsp;    Then the change is accepted  
&emsp;&emsp;    And Order "O1" payment_status is "Paid"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Invoice a Submitted Order, then pay it
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Invoice a Submitted Order, then pay it (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d085a0, at=09:19:29.949) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,949 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109ea58b0  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,949 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea58b0  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,949 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea58b0  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,949 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d085a0, at=09:19:29.950)   										 - 2026-12-24 09:19:29,950 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d085a0, at=09:19:29.951)   										 - 2026-12-24 09:19:29,951 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea58b0  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,951 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea58b0  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,951 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea58b0  session: 0x109d085a0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,951 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d0abe0, at=09:19:29.954) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,954 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 49, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109ece8f0  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,954 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 49, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109ece8f0  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,954 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 49, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109ece8f0  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,954 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 49, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109ece8f0  session: 0x109d0abe0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,954 - logic_logger - INFO
....Order[49] {Update - Adjusting order: item_count, amount_total} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4600  session: 0x109d0abe0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,954 - logic_logger - INFO
......Customer[49] {Update - Adjusting customer: balance} id: 49, name: C1 Invoice a Submitted Order, the 1798132769945350000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109eec250  session: 0x109d0abe0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,955 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d0abe0, at=09:19:29.955)   										 - 2026-12-24 09:19:29,955 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d0abe0, at=09:19:29.956)   										 - 2026-12-24 09:19:29,956 - logic_logger - INFO
....Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4600  session: 0x109d0abe0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,956 - logic_logger - INFO
....Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4600  session: 0x109d0abe0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,956 - logic_logger - INFO
....Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4600  session: 0x109d0abe0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,956 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08380, at=09:19:29.960) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,960 - logic_logger - INFO
..Order[49] {Update - client} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109d08380  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,960 - logic_logger - INFO
..Order[49] {State fulfillment_status: Started --submit--> Submitted} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109d08380  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,960 - logic_logger - INFO
..Order[49] {Formula date_submitted} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109d08380  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,960 - logic_logger - INFO
....Item[51] {Update - Cascading order.fulfillment_status (,...)} id: 51, order_id: 49, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109cf3750  session: 0x109d08380  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,961 - logic_logger - INFO
....Item[51] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 51, order_id: 49, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109cf3750  session: 0x109d08380  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,961 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08380, at=09:19:29.961)   										 - 2026-12-24 09:19:29,961 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08380, at=09:19:29.961)   										 - 2026-12-24 09:19:29,961 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109d08380  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,961 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109d08380  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,961 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2c30  session: 0x109d08380  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,961 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f8a0, at=09:19:29.964) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,964 - logic_logger - INFO
..Order[49] {Update - client} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,964 - logic_logger - INFO
..Order[49] {State payment_status: Unpaid --invoice--> Invoiced} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,965 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f8a0, at=09:19:29.965)   										 - 2026-12-24 09:19:29,965 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f8a0, at=09:19:29.965)   										 - 2026-12-24 09:19:29,965 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,965 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,965 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc36c0  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,965 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f9b0, at=09:19:29.970) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,970 - logic_logger - INFO
..Order[49] {Update - client} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3040  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,970 - logic_logger - INFO
..Order[49] {State payment_status: Invoiced --pay--> Paid} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3040  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,970 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f9b0, at=09:19:29.971)   										 - 2026-12-24 09:19:29,971 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f9b0, at=09:19:29.971)   										 - 2026-12-24 09:19:29,971 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3040  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,971 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3040  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,971 - logic_logger - INFO
..Order[49] {AfterFlush Event} id: 49, notes: Invoice a Submitted Order, then pay it, customer_id: 49, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-24 09:19:29.960760, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3040  session: 0x109c1f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,971 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Invoice before Submit is rejected ✅ (0.02 s)
&emsp;  Scenario: Invoice before Submit is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    When "invoice" is done on Order "O1"  
&emsp;&emsp;    Then the change is rejected with "must be Submitted before it is invoiced"  
&emsp;&emsp;    And Order "O1" payment_status is "Unpaid"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Invoice before Submit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.payment_status (action: payment_action)  
    12. Constraint Order.submitted_before_invoice  
  Item  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Invoice before Submit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d09480, at=09:19:29.980) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,980 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Invoice before Submit is rejected, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109cc3ad0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,980 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Invoice before Submit is rejected, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ad0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,980 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Invoice before Submit is rejected, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ad0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,980 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09480, at=09:19:29.981)   										 - 2026-12-24 09:19:29,981 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09480, at=09:19:29.982)   										 - 2026-12-24 09:19:29,982 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: Invoice before Submit is rejected, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ad0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,982 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: Invoice before Submit is rejected, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ad0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,982 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: Invoice before Submit is rejected, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109cc3ad0  session: 0x109d09480  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,982 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09f20, at=09:19:29.985) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,985 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 50, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109e75d10  session: 0x109d09f20  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,985 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 50, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109e75d10  session: 0x109d09f20  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,985 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 50, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e75d10  session: 0x109d09f20  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,985 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 50, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109e75d10  session: 0x109d09f20  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:29,985 - logic_logger - INFO
....Order[50] {Update - Adjusting order: item_count, amount_total} id: 50, notes: Invoice before Submit is rejected, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2000  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,985 - logic_logger - INFO
......Customer[50] {Update - Adjusting customer: balance} id: 50, name: C1 Invoice before Submit is rejec 1798132769976105000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109d039d0  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,986 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09f20, at=09:19:29.986)   										 - 2026-12-24 09:19:29,986 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09f20, at=09:19:29.987)   										 - 2026-12-24 09:19:29,987 - logic_logger - INFO
....Order[50] {AfterFlush Event} id: 50, notes: Invoice before Submit is rejected, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2000  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,987 - logic_logger - INFO
....Order[50] {AfterFlush Event} id: 50, notes: Invoice before Submit is rejected, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2000  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,987 - logic_logger - INFO
....Order[50] {AfterFlush Event} id: 50, notes: Invoice before Submit is rejected, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc2000  session: 0x109d09f20  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,987 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d09040, at=09:19:29.990) (sqlalchemy before_flush)			 - 2026-12-24 09:19:29,990 - logic_logger - INFO
..Order[50] {Update - client} id: 50, notes: Invoice before Submit is rejected, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,991 - logic_logger - INFO
..Order[50] {State payment_status: Unpaid --invoice--> Invoiced} id: 50, notes: Invoice before Submit is rejected, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,991 - logic_logger - INFO
..Order[50] {Constraint Failure (Order.submitted_before_invoice): Order 50 must be Submitted before it is invoiced (it is Started)} id: 50, notes: Invoice before Submit is rejected, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109d09040  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:29,991 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Pay before Invoice is rejected ✅ (0.03 s)
&emsp;  Scenario: Pay before Invoice is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Part"  
&emsp;&emsp;    And Order "O1" went through "submit"  
&emsp;&emsp;    When "pay" is done on Order "O1"  
&emsp;&emsp;    Then the change is rejected  
&emsp;&emsp;    And Order "O1" payment_status is "Unpaid"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Pay before Invoice is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    4. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Pay before Invoice is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109d09bf0, at=09:19:30.001) (sqlalchemy before_flush)			 - 2026-12-24 09:19:30,001 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x109ea53d0  session: 0x109d09bf0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:30,001 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea53d0  session: 0x109d09bf0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:30,001 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea53d0  session: 0x109d09bf0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:30,001 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d09bf0, at=09:19:30.002)   										 - 2026-12-24 09:19:30,002 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d09bf0, at=09:19:30.003)   										 - 2026-12-24 09:19:30,003 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea53d0  session: 0x109d09bf0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:30,003 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea53d0  session: 0x109d09bf0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:30,003 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x109ea53d0  session: 0x109d09bf0  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:30,003 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109d08270, at=09:19:30.006) (sqlalchemy before_flush)			 - 2026-12-24 09:19:30,006 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 51, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x109ece170  session: 0x109d08270  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:30,006 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 51, product_id: 7, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x109ece170  session: 0x109d08270  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:30,006 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 51, product_id: 7, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109ece170  session: 0x109d08270  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:30,006 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 51, product_id: 7, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x109ece170  session: 0x109d08270  ins_upd_dlt: ins, initial: ins - 2026-12-24 09:19:30,006 - logic_logger - INFO
....Order[51] {Update - Adjusting order: item_count, amount_total} id: 51, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d08270  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:30,007 - logic_logger - INFO
......Customer[51] {Update - Adjusting customer: balance} id: 51, name: C1 Pay before Invoice is rejected 1798132769996978000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109e5e650  session: 0x109d08270  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:30,007 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109d08270, at=09:19:30.008)   										 - 2026-12-24 09:19:30,008 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109d08270, at=09:19:30.008)   										 - 2026-12-24 09:19:30,008 - logic_logger - INFO
....Order[51] {AfterFlush Event} id: 51, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d08270  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:30,008 - logic_logger - INFO
....Order[51] {AfterFlush Event} id: 51, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d08270  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:30,008 - logic_logger - INFO
....Order[51] {AfterFlush Event} id: 51, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109ea4940  session: 0x109d08270  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:30,009 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109c1f8a0, at=09:19:30.012) (sqlalchemy before_flush)			 - 2026-12-24 09:19:30,012 - logic_logger - INFO
..Order[51] {Update - client} id: 51, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:30,012 - logic_logger - INFO
..Order[51] {State fulfillment_status: Started --submit--> Submitted} id: 51, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:30,013 - logic_logger - INFO
..Order[51] {Formula date_submitted} id: 51, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:30.013147, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:30,013 - logic_logger - INFO
....Item[53] {Update - Cascading order.fulfillment_status (,...)} id: 53, order_id: 51, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109c8b890  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:30,013 - logic_logger - INFO
....Item[53] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 53, order_id: 51, product_id: 7, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x109c8b890  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:30,013 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109c1f8a0, at=09:19:30.013)   										 - 2026-12-24 09:19:30,013 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109c1f8a0, at=09:19:30.014)   										 - 2026-12-24 09:19:30,014 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:30.013147, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:30,014 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:30.013147, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:30,014 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: Pay before Invoice is rejected, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-24 09:19:30.013147, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x109cc3860  session: 0x109c1f8a0  ins_upd_dlt: upd, initial: upd - 2026-12-24 09:19:30,014 - logic_logger - INFO

```
</details>

&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/samples/data_modeling/basic_demo_states/test/api_logic_server_behave/behave_run.py completed at December 24, 2026 09:19:30  
Behave run time: 1.392 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | December 24, 2026 09:19 |
| Generator | `requirements_traceability_report.py` 2.41 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 514ec1a1e98d) |
| Tests last ran | December 24, 2026 09:19 |
| Project | basic_demo_states |
| Project created | December 14, 2026 20:36:44 |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

