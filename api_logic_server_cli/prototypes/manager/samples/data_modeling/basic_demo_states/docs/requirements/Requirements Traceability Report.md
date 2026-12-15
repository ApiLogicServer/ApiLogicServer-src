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


**Project:** basic_demo_states &nbsp;|&nbsp; **Generated:** December 15, 2026 09:44 &nbsp;|&nbsp; **Rules:** 27 &nbsp;|&nbsp; **Test scenarios:** 43 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.41

**Last test run:** December 14, 2026 20:56, took 1.3 s (12h 47m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 4 requirements implemented; all tested; all 43 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 43 passed, 0 failed (December 14, 2026 20:56, 12h 47m ago); took 1.3 s |
| Rules | 27 (25 declarative, 2 Python events) |
| Rule coverage | 26 of 27 rules ran in tests; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **7 to review** 🔴, 16 FYI 🟡: the assumptions the AI made beyond the requirements ([ad-libs.md](ad-libs.md)) |
| Security | enabled (Keycloak provider); 10 roles, 0 row-level grants |
| Messages and APIs | 0 Kafka topics in, 1 out; 0 HTTP endpoints |
| Kafka | simulated, no broker: messages are tested through /consume_debug; live delivery not verified |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._



&nbsp;

### What flows in and out

```mermaid
flowchart LR
    sys[["basic_demo_states<br/>27 rules, enforced at every commit"]]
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
| Test results (last run) | ✅ 43 passed, 0 failed; took 1.3 s |
| Scenarios with a logic log | 43 of 43 |
| Rules seen in at least one scenario's log | 26 of 27 (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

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
| Order To Cash | - | Order Fulfillment | [logic/logic_discovery/order_to_cash/order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) | 18 | ✅ 24 scenarios: 24 passed |
| Order To Cash | - | Order Payment | [logic/logic_discovery/order_to_cash/order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py) | 2 | ✅ 4 scenarios: 4 passed |

</details>



&nbsp;

### Rule coverage by tests

**26 of 27 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when fulfillment_status == 'Shipped']` | Notify Shipping | 43: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +40 more |
| `Rule.state(column=Order.fulfillment_status, action="fulfillment_action", transitions=SysFulfillmentTransition, conditions={"green": lambda r` | Order Fulfillment | 21: Cancelling an Order removes it from the balance; Shipping an Order removes it from the balance; Shipping an Order publishes it; +18 more |
| `Order.green_quantity = sum(Item.quantity) where green == True` | Order Fulfillment | 42: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +39 more |
| `Item.green = copy of Product.green` | Order Fulfillment | 42: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +39 more |
| `Order.item_count = count(Item)` | Order Fulfillment | 42: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +39 more |
| `Order: item_count > 0` | Order Fulfillment | 10: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +7 more |
| `Order.date_submitted = datetime.datetime.now() set on fulfillment_action == 'submit'` | Order Fulfillment | 43: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +40 more |
| `Order: Security.current_user_has_role('manager')` | Order Fulfillment | 10: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +7 more |
| `Order.approved_by = Security.current_user_name() set on fulfillment_action == 'approve_discount'` | Order Fulfillment | 43: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +40 more |
| `Order.date_approved = datetime.datetime.now() set on fulfillment_action == 'approve_discount'` | Order Fulfillment | 43: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +40 more |
| `Order.discount_percent = SysConfig.current().green_discount_percent set on fulfillment_action == 'approve_discount'` | Order Fulfillment | 43: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +40 more |
| `Order: fulfillment_action == 'approve_discount' or (not discount_percent if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.discount_percent]))` | Order Fulfillment | 10: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +7 more |
| `Item.discount_percent = order.discount_percent if green == True else Decimal(0)` | Order Fulfillment | 42: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +39 more |
| `Item: discount_percent == (order.discount_percent if green == True else 0)` | Order Fulfillment | 2: Item discount set directly is rejected; Item quantity after Submit is rejected |
| `Order: payment_status == 'Paid'` | Order Fulfillment | 10: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +7 more |
| `Order.date_shipped = datetime.date.today() set on fulfillment_status == 'Shipped'` | Order Fulfillment | 43: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +40 more |
| `Order: fulfillment_action == 'ship' or (date_shipped is None if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.date_shipped]))` | Order Fulfillment | 10: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +7 more |
| `Order: logic_row.is_inserted() or logic_row.old_row.fulfillment_status == 'Started' or not logic_row.are_attributes_changed([Order.notes, Order.customer_id, Order.CreatedOn, Order.item_count])` | Order Fulfillment | 10: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +7 more |
| `Item: order.fulfillment_status == 'Started' or (not logic_row.is_inserted() and not logic_row.are_attributes_changed([Item.quantity, Item.product_id, Item.order_id]))` | Order Fulfillment | 2: Item discount set directly is rejected; Item quantity after Submit is rejected |
| `Rule.state(column=Order.payment_status, action="payment_action", transitions=SysPaymentTransition)` | Order Payment | 6: Shipping an Order removes it from the balance; Shipping an Order publishes it; A shipped Order is not published again; +3 more |
| `Order: fulfillment_status == 'Submitted'` | Order Payment | 10: A shipped Order is not published again; Submit without Items is rejected; Non-manager approval is rejected; +7 more |
| `Customer: balance <= credit_limit` | Check Credit | 2: Order over credit is rejected; Quantity raised over credit is rejected |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None and fulfillment_status != 'Cancelled'` | Check Credit | 43: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +40 more |
| `Order.amount_total = sum(Item.amount)` | Check Credit | 42: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +39 more |
| `Item.amount = round2(D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100)` | Check Credit | 42: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +39 more |
| `Item.unit_price = copy of Product.unit_price` | Check Credit | 42: Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; +39 more |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |

</details>


_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**27 rules implement these requirements** (25 declarative, 2 Python events).

Each requirement below is shown with the rules that implement it. **The rules are what runs:** the engine enforces them on every change to the data, from every source (Admin App, API, messages), so they cannot be skipped. Read a requirement beside its rules, and you have traced it from business policy to the running system.

_Declarative rules are shown exactly as declared. Events are Python code: the report shows what each one says it does (its docstring), not an analysis of the code. Where a logic diagram is shown, click it to see how the rules connect._

<details markdown>
<summary>How to create the missing logic diagrams</summary>

Needs Graphviz (`brew install graphviz`). Tell your AI assistant:

```
create logic diagram for each requirement
```

or run this from the Manager root (`manager`):

```
python system/ApiLogicServer-Internal-Dev/logic_diagram_gv.py samples/data_modeling/basic_demo_states --each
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

Tests: ✅ 24 scenarios: 24 passed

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
| `Item: discount_percent == (order.discount_percent if green == True else 0)` | constraint | declarative | Error: Item {row.id}: the discount follows its Order (set only by Approve Discount) | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: payment_status == 'Paid'` | constraint | declarative | Error: Order {row.id} must be Paid before it ships (it is {row.payment_status}) | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.date_shipped = datetime.date.today() set on fulfillment_status == 'Shipped'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: fulfillment_action == 'ship' or (date_shipped is None if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.date_shipped]))` | constraint | declarative | Error: Order {row.id}: date_shipped is set only by Ship | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: logic_row.is_inserted() or logic_row.old_row.fulfillment_status == 'Started' or not logic_row.are_attributes_changed([Order.notes, Order.customer_id, Order.CreatedOn, Order.item_count])` | constraint | declarative | Error: Order {row.id} is {row.fulfillment_status}: it can be changed only by its actions | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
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

**✅ 43 scenarios: 43 passed, 0 failed; took 1.3 s** (from the last run, `logs/behave.log`).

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
<summary>Show the 43 scenarios, each with the rules it ran and its logic log</summary>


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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Order within credit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f46b0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,349 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Order within credit is accepted, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a356410  session: 0x10a1f46b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,350 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Order within credit is accepted, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356410  session: 0x10a1f46b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,350 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Order within credit is accepted, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356410  session: 0x10a1f46b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,350 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f46b0)   										 - 2026-12-14 20:56:34,351 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f46b0)   										 - 2026-12-14 20:56:34,351 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: Order within credit is accepted, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356410  session: 0x10a1f46b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,351 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: Order within credit is accepted, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356410  session: 0x10a1f46b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,351 - logic_logger - INFO
..Order[50] {AfterFlush Event} id: 50, notes: Order within credit is accepted, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356410  session: 0x10a1f46b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,351 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5590) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,366 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 50, product_id: 10, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a3a47d0  session: 0x10a1f5590  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,366 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 50, product_id: 10, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a3a47d0  session: 0x10a1f5590  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,366 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 50, product_id: 10, quantity: 5, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3a47d0  session: 0x10a1f5590  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,367 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 50, product_id: 10, quantity: 5, amount: 500.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3a47d0  session: 0x10a1f5590  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,367 - logic_logger - INFO
....Order[50] {Update - Adjusting order: item_count, amount_total} id: 50, notes: Order within credit is accepted, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,367 - logic_logger - INFO
......Customer[50] {Update - Adjusting customer: balance} id: 50, name: C1 Order within credit is accepte 1797310594320323000, balance:  [0E-10-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a17dbd0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,368 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5590)   										 - 2026-12-14 20:56:34,368 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5590)   										 - 2026-12-14 20:56:34,369 - logic_logger - INFO
....Order[50] {AfterFlush Event} id: 50, notes: Order within credit is accepted, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,369 - logic_logger - INFO
....Order[50] {AfterFlush Event} id: 50, notes: Order within credit is accepted, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,369 - logic_logger - INFO
....Order[50] {AfterFlush Event} id: 50, notes: Order within credit is accepted, customer_id: 50, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,369 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Balance equal to credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11f790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,381 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Balance equal to credit limit is accepted, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a356410  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,381 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Balance equal to credit limit is accepted, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356410  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,381 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Balance equal to credit limit is accepted, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356410  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,381 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f790)   										 - 2026-12-14 20:56:34,382 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f790)   										 - 2026-12-14 20:56:34,383 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: Balance equal to credit limit is accepted, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356410  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,383 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: Balance equal to credit limit is accepted, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356410  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,383 - logic_logger - INFO
..Order[51] {AfterFlush Event} id: 51, notes: Balance equal to credit limit is accepted, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356410  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,383 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11fbd0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,386 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 51, product_id: 10, quantity: 10, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a3827b0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,386 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 51, product_id: 10, quantity: 10, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a3827b0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,386 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 51, product_id: 10, quantity: 10, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3827b0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,387 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 51, product_id: 10, quantity: 10, amount: 1000.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3827b0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,387 - logic_logger - INFO
....Order[51] {Update - Adjusting order: item_count, amount_total} id: 51, notes: Balance equal to credit limit is accepted, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3561a0  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,387 - logic_logger - INFO
......Customer[51] {Update - Adjusting customer: balance} id: 51, name: C1 Balance equal to credit limit  1797310594377437000, balance:  [0E-10-->] 1000.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1fb050  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,387 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fbd0)   										 - 2026-12-14 20:56:34,388 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fbd0)   										 - 2026-12-14 20:56:34,388 - logic_logger - INFO
....Order[51] {AfterFlush Event} id: 51, notes: Balance equal to credit limit is accepted, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3561a0  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,388 - logic_logger - INFO
....Order[51] {AfterFlush Event} id: 51, notes: Balance equal to credit limit is accepted, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3561a0  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,388 - logic_logger - INFO
....Order[51] {AfterFlush Event} id: 51, notes: Balance equal to credit limit is accepted, customer_id: 51, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1000.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3561a0  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,388 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order over credit is rejected ✅ (0.01 s)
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
    3. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    4. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    5. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    6. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    7. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    8. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    9. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Order over credit is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f5d00) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,397 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Order over credit is rejected, customer_id: 52, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a357ad0  session: 0x10a1f5d00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,398 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Order over credit is rejected, customer_id: 52, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357ad0  session: 0x10a1f5d00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,398 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Order over credit is rejected, customer_id: 52, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357ad0  session: 0x10a1f5d00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,398 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5d00)   										 - 2026-12-14 20:56:34,399 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5d00)   										 - 2026-12-14 20:56:34,399 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: Order over credit is rejected, customer_id: 52, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357ad0  session: 0x10a1f5d00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,399 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: Order over credit is rejected, customer_id: 52, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357ad0  session: 0x10a1f5d00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,399 - logic_logger - INFO
..Order[52] {AfterFlush Event} id: 52, notes: Order over credit is rejected, customer_id: 52, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357ad0  session: 0x10a1f5d00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,399 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5040) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,402 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 52, product_id: 10, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a1ead50  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,402 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 52, product_id: 10, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a1ead50  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,402 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 52, product_id: 10, quantity: 11, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a1ead50  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,403 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 52, product_id: 10, quantity: 11, amount: 1100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a1ead50  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,403 - logic_logger - INFO
....Order[52] {Update - Adjusting order: item_count, amount_total} id: 52, notes: Order over credit is rejected, customer_id: 52, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355f30  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,403 - logic_logger - INFO
......Customer[52] {Update - Adjusting customer: balance} id: 52, name: C1 Order over credit is rejected 1797310594394136000, balance:  [0E-10-->] 1100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a377050  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,403 - logic_logger - INFO
......Customer[52] {Constraint Failure (Customer.credit_limit_check): Customer balance (1100.0000000000) exceeds credit limit (1000.0000000000)} id: 52, name: C1 Order over credit is rejected 1797310594394136000, balance:  [0E-10-->] 1100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a377050  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,403 - logic_logger - INFO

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
    3. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    4. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    5. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    6. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    7. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    8. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    9. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Quantity raised over credit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f58c0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,412 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Quantity raised over credit is rejected, customer_id: 53, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a3564e0  session: 0x10a1f58c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,413 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Quantity raised over credit is rejected, customer_id: 53, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3564e0  session: 0x10a1f58c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,413 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Quantity raised over credit is rejected, customer_id: 53, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3564e0  session: 0x10a1f58c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,413 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f58c0)   										 - 2026-12-14 20:56:34,414 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f58c0)   										 - 2026-12-14 20:56:34,414 - logic_logger - INFO
..Order[53] {AfterFlush Event} id: 53, notes: Quantity raised over credit is rejected, customer_id: 53, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3564e0  session: 0x10a1f58c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,414 - logic_logger - INFO
..Order[53] {AfterFlush Event} id: 53, notes: Quantity raised over credit is rejected, customer_id: 53, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3564e0  session: 0x10a1f58c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,414 - logic_logger - INFO
..Order[53] {AfterFlush Event} id: 53, notes: Quantity raised over credit is rejected, customer_id: 53, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3564e0  session: 0x10a1f58c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,414 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f4c00) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,417 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 53, product_id: 10, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a3a4870  session: 0x10a1f4c00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,417 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 53, product_id: 10, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a3a4870  session: 0x10a1f4c00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,417 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 53, product_id: 10, quantity: 5, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3a4870  session: 0x10a1f4c00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,417 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 53, product_id: 10, quantity: 5, amount: 500.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3a4870  session: 0x10a1f4c00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,417 - logic_logger - INFO
....Order[53] {Update - Adjusting order: item_count, amount_total} id: 53, notes: Quantity raised over credit is rejected, customer_id: 53, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354390  session: 0x10a1f4c00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,418 - logic_logger - INFO
......Customer[53] {Update - Adjusting customer: balance} id: 53, name: C1 Quantity raised over credit is 1797310594409031000, balance:  [0E-10-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35d5d0  session: 0x10a1f4c00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,418 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f4c00)   										 - 2026-12-14 20:56:34,419 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f4c00)   										 - 2026-12-14 20:56:34,419 - logic_logger - INFO
....Order[53] {AfterFlush Event} id: 53, notes: Quantity raised over credit is rejected, customer_id: 53, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354390  session: 0x10a1f4c00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,419 - logic_logger - INFO
....Order[53] {AfterFlush Event} id: 53, notes: Quantity raised over credit is rejected, customer_id: 53, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354390  session: 0x10a1f4c00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,419 - logic_logger - INFO
....Order[53] {AfterFlush Event} id: 53, notes: Quantity raised over credit is rejected, customer_id: 53, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354390  session: 0x10a1f4c00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,419 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6ad0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,423 - logic_logger - INFO
..Item[54] {Update - client} id: 54, order_id: 53, product_id: 10, quantity:  [5-->] 11, amount: 500.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a4410  session: 0x10a1f6ad0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,423 - logic_logger - INFO
..Item[54] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 54, order_id: 53, product_id: 10, quantity:  [5-->] 11, amount: 500.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a4410  session: 0x10a1f6ad0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,423 - logic_logger - INFO
..Item[54] {Formula amount} id: 54, order_id: 53, product_id: 10, quantity:  [5-->] 11, amount:  [500.0000000000-->] 1100.00, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a4410  session: 0x10a1f6ad0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,423 - logic_logger - INFO
....Order[53] {Update - Adjusting order: amount_total} id: 53, notes: Quantity raised over credit is rejected, customer_id: 53, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 1100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355bf0  session: 0x10a1f6ad0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,423 - logic_logger - INFO
......Customer[53] {Update - Adjusting customer: balance} id: 53, name: C1 Quantity raised over credit is 1797310594409031000, balance:  [500.0000000000-->] 1100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35e850  session: 0x10a1f6ad0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,424 - logic_logger - INFO
......Customer[53] {Constraint Failure (Customer.credit_limit_check): Customer balance (1100.0000000000) exceeds credit limit (1000.0000000000)} id: 53, name: C1 Quantity raised over credit is 1797310594409031000, balance:  [500.0000000000-->] 1100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35e850  session: 0x10a1f6ad0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,424 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Quantity change adjusts amount, total and balance ✅ (0.02 s)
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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Quantity change adjusts amount, total and balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11fbd0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,433 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a354fc0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,433 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354fc0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,433 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354fc0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,433 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fbd0)   										 - 2026-12-14 20:56:34,434 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fbd0)   										 - 2026-12-14 20:56:34,435 - logic_logger - INFO
..Order[54] {AfterFlush Event} id: 54, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354fc0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,435 - logic_logger - INFO
..Order[54] {AfterFlush Event} id: 54, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354fc0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,435 - logic_logger - INFO
..Order[54] {AfterFlush Event} id: 54, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354fc0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,435 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f350) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,438 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 54, product_id: 10, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a381d10  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,438 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 54, product_id: 10, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a381d10  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,438 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 54, product_id: 10, quantity: 5, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a381d10  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,438 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 54, product_id: 10, quantity: 5, amount: 500.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a381d10  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,438 - logic_logger - INFO
....Order[54] {Update - Adjusting order: item_count, amount_total} id: 54, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356f70  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,438 - logic_logger - INFO
......Customer[54] {Update - Adjusting customer: balance} id: 54, name: C1 Quantity change adjusts amount 1797310594429759000, balance:  [0E-10-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1fa5d0  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,439 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f350)   										 - 2026-12-14 20:56:34,439 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f350)   										 - 2026-12-14 20:56:34,440 - logic_logger - INFO
....Order[54] {AfterFlush Event} id: 54, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356f70  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,440 - logic_logger - INFO
....Order[54] {AfterFlush Event} id: 54, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356f70  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,440 - logic_logger - INFO
....Order[54] {AfterFlush Event} id: 54, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356f70  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,440 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f9b0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,443 - logic_logger - INFO
..Item[55] {Update - client} id: 55, order_id: 54, product_id: 10, quantity:  [5-->] 3, amount: 500.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3827b0  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,443 - logic_logger - INFO
..Item[55] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 55, order_id: 54, product_id: 10, quantity:  [5-->] 3, amount: 500.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3827b0  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,443 - logic_logger - INFO
..Item[55] {Formula amount} id: 55, order_id: 54, product_id: 10, quantity:  [5-->] 3, amount:  [500.0000000000-->] 300.00, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3827b0  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,443 - logic_logger - INFO
....Order[54] {Update - Adjusting order: amount_total} id: 54, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3564e0  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,444 - logic_logger - INFO
......Customer[54] {Update - Adjusting customer: balance} id: 54, name: C1 Quantity change adjusts amount 1797310594429759000, balance:  [500.0000000000-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1f9f50  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,444 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,445 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,445 - logic_logger - INFO
....Order[54] {AfterFlush Event} id: 54, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3564e0  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,445 - logic_logger - INFO
....Order[54] {AfterFlush Event} id: 54, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3564e0  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,445 - logic_logger - INFO
....Order[54] {AfterFlush Event} id: 54, notes: Quantity change adjusts amount, total and balance, customer_id: 54, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3564e0  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,445 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Deleting an Item reduces total and balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f6ad0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,458 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a357040  session: 0x10a1f6ad0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,458 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357040  session: 0x10a1f6ad0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,458 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357040  session: 0x10a1f6ad0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,458 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6ad0)   										 - 2026-12-14 20:56:34,459 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6ad0)   										 - 2026-12-14 20:56:34,459 - logic_logger - INFO
..Order[55] {AfterFlush Event} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357040  session: 0x10a1f6ad0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,459 - logic_logger - INFO
..Order[55] {AfterFlush Event} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357040  session: 0x10a1f6ad0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,459 - logic_logger - INFO
..Order[55] {AfterFlush Event} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357040  session: 0x10a1f6ad0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,459 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f7240) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,462 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 55, product_id: 10, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a382030  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,462 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 55, product_id: 10, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a382030  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,462 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 55, product_id: 10, quantity: 5, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a382030  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,463 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 55, product_id: 10, quantity: 5, amount: 500.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a382030  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,463 - logic_logger - INFO
....Order[55] {Update - Adjusting order: item_count, amount_total} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357450  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,463 - logic_logger - INFO
......Customer[55] {Update - Adjusting customer: balance} id: 55, name: C1 Deleting an Item reduces total 1797310594454228000, balance:  [0E-10-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a17df50  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,463 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7240)   										 - 2026-12-14 20:56:34,464 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7240)   										 - 2026-12-14 20:56:34,464 - logic_logger - INFO
....Order[55] {AfterFlush Event} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357450  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,464 - logic_logger - INFO
....Order[55] {AfterFlush Event} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357450  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,464 - logic_logger - INFO
....Order[55] {AfterFlush Event} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357450  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,464 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f4f30) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,467 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 55, product_id: 11, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a380910  session: 0x10a1f4f30  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,467 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 55, product_id: 11, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a380910  session: 0x10a1f4f30  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,467 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 55, product_id: 11, quantity: 2, amount: None, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x10a380910  session: 0x10a1f4f30  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,468 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 55, product_id: 11, quantity: 2, amount: 100.00, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x10a380910  session: 0x10a1f4f30  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,468 - logic_logger - INFO
....Order[55] {Update - Adjusting order: item_count, amount_total} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 600.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354050  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,468 - logic_logger - INFO
......Customer[55] {Update - Adjusting customer: balance} id: 55, name: C1 Deleting an Item reduces total 1797310594454228000, balance:  [500.0000000000-->] 600.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35ced0  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,468 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f4f30)   										 - 2026-12-14 20:56:34,469 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f4f30)   										 - 2026-12-14 20:56:34,469 - logic_logger - INFO
....Order[55] {AfterFlush Event} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 600.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354050  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,470 - logic_logger - INFO
....Order[55] {AfterFlush Event} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 600.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354050  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,470 - logic_logger - INFO
....Order[55] {AfterFlush Event} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total:  [500.0000000000-->] 600.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354050  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,470 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f4e20) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,473 - logic_logger - INFO
..Item[57] {Delete - client} id: 57, order_id: 55, product_id: 11, quantity: 2, amount: 100.0000000000, unit_price: 50.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a5270  session: 0x10a1f4e20  ins_upd_dlt: dlt, initial: dlt - 2026-12-14 20:56:34,473 - logic_logger - INFO
....Order[55] {Update - Adjusting order: item_count, amount_total} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total:  [600.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355cc0  session: 0x10a1f4e20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,473 - logic_logger - INFO
......Customer[55] {Update - Adjusting customer: balance} id: 55, name: C1 Deleting an Item reduces total 1797310594454228000, balance:  [600.0000000000-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35f450  session: 0x10a1f4e20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,474 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f4e20)   										 - 2026-12-14 20:56:34,474 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f4e20)   										 - 2026-12-14 20:56:34,474 - logic_logger - INFO
....Order[55] {AfterFlush Event} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total:  [600.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355cc0  session: 0x10a1f4e20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,475 - logic_logger - INFO
....Order[55] {AfterFlush Event} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total:  [600.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355cc0  session: 0x10a1f4e20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,475 - logic_logger - INFO
....Order[55] {AfterFlush Event} id: 55, notes: Deleting an Item reduces total and balance, customer_id: 55, CreatedOn: None, date_shipped: None, amount_total:  [600.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355cc0  session: 0x10a1f4e20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,475 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Moving an Order to another Customer adjusts both balances (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11fbd0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,487 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Moving an Order to another Customer adjusts both balances, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a355bf0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,487 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Moving an Order to another Customer adjusts both balances, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355bf0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,488 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Moving an Order to another Customer adjusts both balances, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355bf0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,488 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fbd0)   										 - 2026-12-14 20:56:34,489 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fbd0)   										 - 2026-12-14 20:56:34,489 - logic_logger - INFO
..Order[56] {AfterFlush Event} id: 56, notes: Moving an Order to another Customer adjusts both balances, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355bf0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,489 - logic_logger - INFO
..Order[56] {AfterFlush Event} id: 56, notes: Moving an Order to another Customer adjusts both balances, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355bf0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,489 - logic_logger - INFO
..Order[56] {AfterFlush Event} id: 56, notes: Moving an Order to another Customer adjusts both balances, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355bf0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,489 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f130) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,492 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 56, product_id: 10, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a3809b0  session: 0x10a11f130  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,492 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 56, product_id: 10, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a3809b0  session: 0x10a11f130  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,492 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 56, product_id: 10, quantity: 4, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3809b0  session: 0x10a11f130  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,492 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 56, product_id: 10, quantity: 4, amount: 400.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3809b0  session: 0x10a11f130  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,492 - logic_logger - INFO
....Order[56] {Update - Adjusting order: item_count, amount_total} id: 56, notes: Moving an Order to another Customer adjusts both balances, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3571e0  session: 0x10a11f130  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,493 - logic_logger - INFO
......Customer[56] {Update - Adjusting customer: balance} id: 56, name: C1 Moving an Order to another Cus 1797310594480976000, balance:  [0E-10-->] 400.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1fb750  session: 0x10a11f130  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,493 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f130)   										 - 2026-12-14 20:56:34,494 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f130)   										 - 2026-12-14 20:56:34,494 - logic_logger - INFO
....Order[56] {AfterFlush Event} id: 56, notes: Moving an Order to another Customer adjusts both balances, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3571e0  session: 0x10a11f130  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,494 - logic_logger - INFO
....Order[56] {AfterFlush Event} id: 56, notes: Moving an Order to another Customer adjusts both balances, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3571e0  session: 0x10a11f130  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,494 - logic_logger - INFO
....Order[56] {AfterFlush Event} id: 56, notes: Moving an Order to another Customer adjusts both balances, customer_id: 56, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3571e0  session: 0x10a11f130  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,495 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11fce0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,498 - logic_logger - INFO
..Order[56] {Update - client} id: 56, notes: Moving an Order to another Customer adjusts both balances, customer_id:  [56-->] 57, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354050  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,498 - logic_logger - INFO
....Customer[57] {Update - Adjusting customer: balance, balance} id: 57, name: C2 Moving an Order to another Cus 1797310594483926000, balance:  [0E-10-->] 400.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1fb2d0  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,499 - logic_logger - INFO
....Customer[56] {Update - Adjusting Old customer} id: 56, name: C1 Moving an Order to another Cus 1797310594480976000, balance:  [400.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a377650  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,499 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fce0)   										 - 2026-12-14 20:56:34,500 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fce0)   										 - 2026-12-14 20:56:34,500 - logic_logger - INFO
..Order[56] {AfterFlush Event} id: 56, notes: Moving an Order to another Customer adjusts both balances, customer_id:  [56-->] 57, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354050  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,500 - logic_logger - INFO
..Order[56] {AfterFlush Event} id: 56, notes: Moving an Order to another Customer adjusts both balances, customer_id:  [56-->] 57, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354050  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,500 - logic_logger - INFO
..Order[56] {AfterFlush Event} id: 56, notes: Moving an Order to another Customer adjusts both balances, customer_id:  [56-->] 57, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354050  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,500 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Moving an Item to another Order adjusts both totals (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f7020) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,511 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a354390  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,511 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354390  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,511 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354390  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,511 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7020)   										 - 2026-12-14 20:56:34,512 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7020)   										 - 2026-12-14 20:56:34,512 - logic_logger - INFO
..Order[57] {AfterFlush Event} id: 57, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354390  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,512 - logic_logger - INFO
..Order[57] {AfterFlush Event} id: 57, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354390  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,513 - logic_logger - INFO
..Order[57] {AfterFlush Event} id: 57, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354390  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,513 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f7570) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,515 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 57, product_id: 10, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a381bd0  session: 0x10a1f7570  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,515 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 57, product_id: 10, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a381bd0  session: 0x10a1f7570  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,516 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 57, product_id: 10, quantity: 4, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a381bd0  session: 0x10a1f7570  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,516 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 57, product_id: 10, quantity: 4, amount: 400.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a381bd0  session: 0x10a1f7570  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,516 - logic_logger - INFO
....Order[57] {Update - Adjusting order: item_count, amount_total} id: 57, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357040  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,516 - logic_logger - INFO
......Customer[58] {Update - Adjusting customer: balance} id: 58, name: C1 Moving an Item to another Orde 1797310594507352000, balance:  [0E-10-->] 400.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35d650  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,517 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7570)   										 - 2026-12-14 20:56:34,517 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7570)   										 - 2026-12-14 20:56:34,518 - logic_logger - INFO
....Order[57] {AfterFlush Event} id: 57, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357040  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,518 - logic_logger - INFO
....Order[57] {AfterFlush Event} id: 57, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357040  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,518 - logic_logger - INFO
....Order[57] {AfterFlush Event} id: 57, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357040  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,518 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f68b0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,521 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a3564e0  session: 0x10a1f68b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,521 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3564e0  session: 0x10a1f68b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,521 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3564e0  session: 0x10a1f68b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,521 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f68b0)   										 - 2026-12-14 20:56:34,522 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f68b0)   										 - 2026-12-14 20:56:34,522 - logic_logger - INFO
..Order[58] {AfterFlush Event} id: 58, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3564e0  session: 0x10a1f68b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,522 - logic_logger - INFO
..Order[58] {AfterFlush Event} id: 58, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3564e0  session: 0x10a1f68b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,522 - logic_logger - INFO
..Order[58] {AfterFlush Event} id: 58, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3564e0  session: 0x10a1f68b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,522 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f69c0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,525 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 58, product_id: 10, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a1ea5d0  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,525 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 58, product_id: 10, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a1ea5d0  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,525 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 58, product_id: 10, quantity: 1, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a1ea5d0  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,526 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 58, product_id: 10, quantity: 1, amount: 100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a1ea5d0  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,526 - logic_logger - INFO
....Order[58] {Update - Adjusting order: item_count, amount_total} id: 58, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356f70  session: 0x10a1f69c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,526 - logic_logger - INFO
......Customer[58] {Update - Adjusting customer: balance} id: 58, name: C1 Moving an Item to another Orde 1797310594507352000, balance:  [400.0000000000-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35f750  session: 0x10a1f69c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,526 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f69c0)   										 - 2026-12-14 20:56:34,527 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f69c0)   										 - 2026-12-14 20:56:34,527 - logic_logger - INFO
....Order[58] {AfterFlush Event} id: 58, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356f70  session: 0x10a1f69c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,528 - logic_logger - INFO
....Order[58] {AfterFlush Event} id: 58, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356f70  session: 0x10a1f69c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,528 - logic_logger - INFO
....Order[58] {AfterFlush Event} id: 58, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356f70  session: 0x10a1f69c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,528 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5040) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,531 - logic_logger - INFO
..Item[59] {Update - client} id: 59, order_id:  [57-->] 58, product_id: 10, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a4410  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,531 - logic_logger - INFO
..Item[59] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 59, order_id:  [57-->] 58, product_id: 10, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a4410  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,531 - logic_logger - INFO
....Order[58] {Update - Adjusting order: item_count, item_count, amount_total, amount_total} id: 58, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ad0  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,531 - logic_logger - INFO
......Customer[58] {Update - Adjusting customer: balance} id: 58, name: C1 Moving an Item to another Orde 1797310594507352000, balance:  [500.0000000000-->] 900.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a3b8c50  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,532 - logic_logger - INFO
....Order[57] {Update - Adjusting Old order} id: 57, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [400.0000000000-->] 0E-10, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355a50  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,532 - logic_logger - INFO
......Customer[58] {Update - Adjusting customer: balance} id: 58, name: C1 Moving an Item to another Orde 1797310594507352000, balance:  [900.0000000000-->] 500.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a3b8c50  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,533 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5040)   										 - 2026-12-14 20:56:34,533 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5040)   										 - 2026-12-14 20:56:34,534 - logic_logger - INFO
....Order[58] {AfterFlush Event} id: 58, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ad0  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,534 - logic_logger - INFO
....Order[58] {AfterFlush Event} id: 58, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ad0  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,534 - logic_logger - INFO
....Order[58] {AfterFlush Event} id: 58, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 500.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ad0  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,534 - logic_logger - INFO
....Order[57] {AfterFlush Event} id: 57, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [400.0000000000-->] 0E-10, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355a50  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,534 - logic_logger - INFO
....Order[57] {AfterFlush Event} id: 57, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [400.0000000000-->] 0E-10, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355a50  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,534 - logic_logger - INFO
....Order[57] {AfterFlush Event} id: 57, notes: Moving an Item to another Order adjusts both totals, customer_id: 58, CreatedOn: None, date_shipped: None, amount_total:  [400.0000000000-->] 0E-10, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355a50  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,534 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Cancelling an Order removes it from the balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11fbd0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,547 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a13ef70  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,547 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a13ef70  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,547 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a13ef70  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,547 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fbd0)   										 - 2026-12-14 20:56:34,548 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fbd0)   										 - 2026-12-14 20:56:34,548 - logic_logger - INFO
..Order[59] {AfterFlush Event} id: 59, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a13ef70  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,548 - logic_logger - INFO
..Order[59] {AfterFlush Event} id: 59, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a13ef70  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,548 - logic_logger - INFO
..Order[59] {AfterFlush Event} id: 59, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a13ef70  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,548 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f350) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,551 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 59, product_id: 10, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a33b2f0  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,551 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 59, product_id: 10, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a33b2f0  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,551 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 59, product_id: 10, quantity: 4, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a33b2f0  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,552 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 59, product_id: 10, quantity: 4, amount: 400.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a33b2f0  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,552 - logic_logger - INFO
....Order[59] {Update - Adjusting order: item_count, amount_total} id: 59, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19a5b0  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,552 - logic_logger - INFO
......Customer[59] {Update - Adjusting customer: balance} id: 59, name: C1 Cancelling an Order removes it 1797310594543280000, balance:  [0E-10-->] 400.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1fae50  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,552 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f350)   										 - 2026-12-14 20:56:34,553 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f350)   										 - 2026-12-14 20:56:34,553 - logic_logger - INFO
....Order[59] {AfterFlush Event} id: 59, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19a5b0  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,553 - logic_logger - INFO
....Order[59] {AfterFlush Event} id: 59, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19a5b0  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,553 - logic_logger - INFO
....Order[59] {AfterFlush Event} id: 59, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19a5b0  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,553 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f9b0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,557 - logic_logger - INFO
..Order[59] {Update - client} id: 59, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b520  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,557 - logic_logger - INFO
..Order[59] {State fulfillment_status: Started --cancel--> Cancelled} id: 59, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b520  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,557 - logic_logger - INFO
....Customer[59] {Update - Adjusting customer: balance} id: 59, name: C1 Cancelling an Order removes it 1797310594543280000, balance:  [400.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109f4eb50  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,557 - logic_logger - INFO
....Item[61] {Update - Cascading order.fulfillment_status (,...)} id: 61, order_id: 59, product_id: 10, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3832f0  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,558 - logic_logger - INFO
....Item[61] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 61, order_id: 59, product_id: 10, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3832f0  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,558 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,558 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,559 - logic_logger - INFO
..Order[59] {AfterFlush Event} id: 59, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b520  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,559 - logic_logger - INFO
..Order[59] {AfterFlush Event} id: 59, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b520  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,559 - logic_logger - INFO
..Order[59] {AfterFlush Event} id: 59, notes: Cancelling an Order removes it from the balance, customer_id: 59, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b520  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,559 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Shipping an Order removes it from the balance ✅ (0.03 s)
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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.unit_price as Copy(product.unit_price)  
    16. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Shipping an Order removes it from the balance (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f69c0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,569 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a19b5f0  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,569 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b5f0  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,569 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b5f0  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,569 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f69c0)   										 - 2026-12-14 20:56:34,570 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f69c0)   										 - 2026-12-14 20:56:34,570 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b5f0  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,570 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b5f0  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,570 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b5f0  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,570 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f68b0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,573 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 60, product_id: 10, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a3819f0  session: 0x10a1f68b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,573 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 60, product_id: 10, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a3819f0  session: 0x10a1f68b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,573 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 60, product_id: 10, quantity: 4, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3819f0  session: 0x10a1f68b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,574 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 60, product_id: 10, quantity: 4, amount: 400.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3819f0  session: 0x10a1f68b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,574 - logic_logger - INFO
....Order[60] {Update - Adjusting order: item_count, amount_total} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b1e0  session: 0x10a1f68b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,574 - logic_logger - INFO
......Customer[60] {Update - Adjusting customer: balance} id: 60, name: C1 Shipping an Order removes it f 1797310594565385000, balance:  [0E-10-->] 400.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35ebd0  session: 0x10a1f68b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,574 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f68b0)   										 - 2026-12-14 20:56:34,575 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f68b0)   										 - 2026-12-14 20:56:34,575 - logic_logger - INFO
....Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b1e0  session: 0x10a1f68b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,576 - logic_logger - INFO
....Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b1e0  session: 0x10a1f68b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,576 - logic_logger - INFO
....Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b1e0  session: 0x10a1f68b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,576 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f7570) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,579 - logic_logger - INFO
..Order[60] {Update - client} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,579 - logic_logger - INFO
..Order[60] {State fulfillment_status: Started --submit--> Submitted} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,580 - logic_logger - INFO
..Order[60] {Formula date_submitted} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,580 - logic_logger - INFO
....Item[62] {Update - Cascading order.fulfillment_status (,...)} id: 62, order_id: 60, product_id: 10, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a5310  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,580 - logic_logger - INFO
....Item[62] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 62, order_id: 60, product_id: 10, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a5310  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,580 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7570)   										 - 2026-12-14 20:56:34,580 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7570)   										 - 2026-12-14 20:56:34,581 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,581 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,581 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,581 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f4f30) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,583 - logic_logger - INFO
..Order[60] {Update - client} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,583 - logic_logger - INFO
..Order[60] {State payment_status: Unpaid --invoice--> Invoiced} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,584 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f4f30)   										 - 2026-12-14 20:56:34,584 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f4f30)   										 - 2026-12-14 20:56:34,584 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,584 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,584 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,584 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f4c00) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,587 - logic_logger - INFO
..Order[60] {Update - client} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354120  session: 0x10a1f4c00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,587 - logic_logger - INFO
..Order[60] {State payment_status: Invoiced --pay--> Paid} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354120  session: 0x10a1f4c00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,587 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f4c00)   										 - 2026-12-14 20:56:34,588 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f4c00)   										 - 2026-12-14 20:56:34,588 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354120  session: 0x10a1f4c00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,588 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354120  session: 0x10a1f4c00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,588 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354120  session: 0x10a1f4c00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,588 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f9b0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,590 - logic_logger - INFO
..Order[60] {Update - client} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status: Submitted, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b860  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,590 - logic_logger - INFO
..Order[60] {State fulfillment_status: Submitted --ship--> Shipped} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped: None, amount_total: 400.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b860  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,591 - logic_logger - INFO
..Order[60] {Formula date_shipped} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 400.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b860  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,591 - logic_logger - INFO
....Customer[60] {Update - Adjusting customer: balance} id: 60, name: C1 Shipping an Order removes it f 1797310594565385000, balance:  [400.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a23cb50  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,591 - logic_logger - INFO
....Item[62] {Update - Cascading order.fulfillment_status (,...)} id: 62, order_id: 60, product_id: 10, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a380550  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,592 - logic_logger - INFO
....Item[62] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 62, order_id: 60, product_id: 10, quantity: 4, amount: 400.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a380550  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,592 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,592 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,592 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 400.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b860  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,592 - logic_logger - INFO
..Order[60] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 400.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b860  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,592 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 400.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b860  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,592 - logic_logger - INFO
..Order[60] {AfterFlush Event} id: 60, notes: Shipping an Order removes it from the balance, customer_id: 60, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 400.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.580150, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b860  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,592 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Unit price is copied from the Product (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11fbd0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,601 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Unit price is copied from the Product, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a19b1e0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,601 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Unit price is copied from the Product, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,601 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Unit price is copied from the Product, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,601 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fbd0)   										 - 2026-12-14 20:56:34,602 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fbd0)   										 - 2026-12-14 20:56:34,602 - logic_logger - INFO
..Order[61] {AfterFlush Event} id: 61, notes: Unit price is copied from the Product, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,603 - logic_logger - INFO
..Order[61] {AfterFlush Event} id: 61, notes: Unit price is copied from the Product, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,603 - logic_logger - INFO
..Order[61] {AfterFlush Event} id: 61, notes: Unit price is copied from the Product, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,603 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,605 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 61, product_id: 11, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a380a50  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,606 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 61, product_id: 11, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a380a50  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,606 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 61, product_id: 11, quantity: 2, amount: None, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x10a380a50  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,606 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 61, product_id: 11, quantity: 2, amount: 100.00, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x10a380a50  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,606 - logic_logger - INFO
....Order[61] {Update - Adjusting order: item_count, amount_total} id: 61, notes: Unit price is copied from the Product, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,606 - logic_logger - INFO
......Customer[61] {Update - Adjusting customer: balance} id: 61, name: C1 Unit price is copied from the  1797310594597497000, balance:  [0E-10-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1fa150  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,607 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f790)   										 - 2026-12-14 20:56:34,607 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f790)   										 - 2026-12-14 20:56:34,608 - logic_logger - INFO
....Order[61] {AfterFlush Event} id: 61, notes: Unit price is copied from the Product, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,608 - logic_logger - INFO
....Order[61] {AfterFlush Event} id: 61, notes: Unit price is copied from the Product, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,608 - logic_logger - INFO
....Order[61] {AfterFlush Event} id: 61, notes: Unit price is copied from the Product, customer_id: 61, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,608 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Changing the Product re-copies the unit price (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f6ad0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,619 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a19b380  session: 0x10a1f6ad0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,619 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b380  session: 0x10a1f6ad0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,619 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b380  session: 0x10a1f6ad0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,619 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6ad0)   										 - 2026-12-14 20:56:34,620 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6ad0)   										 - 2026-12-14 20:56:34,620 - logic_logger - INFO
..Order[62] {AfterFlush Event} id: 62, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b380  session: 0x10a1f6ad0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,620 - logic_logger - INFO
..Order[62] {AfterFlush Event} id: 62, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b380  session: 0x10a1f6ad0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,620 - logic_logger - INFO
..Order[62] {AfterFlush Event} id: 62, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b380  session: 0x10a1f6ad0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,620 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6cf0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,623 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 62, product_id: 11, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a381e50  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,623 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 62, product_id: 11, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a381e50  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,623 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 62, product_id: 11, quantity: 2, amount: None, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x10a381e50  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,624 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 62, product_id: 11, quantity: 2, amount: 100.00, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x10a381e50  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,624 - logic_logger - INFO
....Order[62] {Update - Adjusting order: item_count, amount_total} id: 62, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b5f0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,624 - logic_logger - INFO
......Customer[62] {Update - Adjusting customer: balance} id: 62, name: C1 Changing the Product re-copies 1797310594615005000, balance:  [0E-10-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a3742d0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,624 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6cf0)   										 - 2026-12-14 20:56:34,625 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6cf0)   										 - 2026-12-14 20:56:34,625 - logic_logger - INFO
....Order[62] {AfterFlush Event} id: 62, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b5f0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,625 - logic_logger - INFO
....Order[62] {AfterFlush Event} id: 62, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b5f0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,625 - logic_logger - INFO
....Order[62] {AfterFlush Event} id: 62, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b5f0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,625 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5040) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,629 - logic_logger - INFO
..Item[64] {Update - client} id: 64, order_id: 62, product_id:  [11-->] 10, quantity: 2, amount: 100.0000000000, unit_price: 50.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a6990  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,629 - logic_logger - INFO
..Item[64] {copy_rules for role: product - green, unit_price} id: 64, order_id: 62, product_id:  [11-->] 10, quantity: 2, amount: 100.0000000000, unit_price:  [50.0000000000-->] 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a6990  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,629 - logic_logger - INFO
..Item[64] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 64, order_id: 62, product_id:  [11-->] 10, quantity: 2, amount: 100.0000000000, unit_price:  [50.0000000000-->] 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a6990  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,629 - logic_logger - INFO
..Item[64] {Formula amount} id: 64, order_id: 62, product_id:  [11-->] 10, quantity: 2, amount:  [100.0000000000-->] 200.00, unit_price:  [50.0000000000-->] 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a6990  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,629 - logic_logger - INFO
....Order[62] {Update - Adjusting order: amount_total} id: 62, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,629 - logic_logger - INFO
......Customer[62] {Update - Adjusting customer: balance} id: 62, name: C1 Changing the Product re-copies 1797310594615005000, balance:  [100.0000000000-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a375c50  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,630 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5040)   										 - 2026-12-14 20:56:34,630 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5040)   										 - 2026-12-14 20:56:34,631 - logic_logger - INFO
....Order[62] {AfterFlush Event} id: 62, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,631 - logic_logger - INFO
....Order[62] {AfterFlush Event} id: 62, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,631 - logic_logger - INFO
....Order[62] {AfterFlush Event} id: 62, notes: Changing the Product re-copies the unit price, customer_id: 62, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,631 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.unit_price as Copy(product.unit_price)  
    16. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Shipping an Order publishes it (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11f790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,644 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a198530  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,644 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,645 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,645 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f790)   										 - 2026-12-14 20:56:34,646 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f790)   										 - 2026-12-14 20:56:34,646 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,646 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,646 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,646 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f350) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,649 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 63, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a1e9f90  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,649 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 63, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a1e9f90  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,649 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 63, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a1e9f90  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,650 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 63, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a1e9f90  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,650 - logic_logger - INFO
....Order[63] {Update - Adjusting order: item_count, amount_total} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,650 - logic_logger - INFO
......Customer[63] {Update - Adjusting customer: balance} id: 63, name: C1 Shipping an Order publishes it 1797310594640510000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a23c9d0  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,650 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f350)   										 - 2026-12-14 20:56:34,651 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f350)   										 - 2026-12-14 20:56:34,651 - logic_logger - INFO
....Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,651 - logic_logger - INFO
....Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,651 - logic_logger - INFO
....Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,651 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f9b0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,655 - logic_logger - INFO
..Order[63] {Update - client} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,655 - logic_logger - INFO
..Order[63] {State fulfillment_status: Started --submit--> Submitted} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,655 - logic_logger - INFO
..Order[63] {Formula date_submitted} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,655 - logic_logger - INFO
....Item[65] {Update - Cascading order.fulfillment_status (,...)} id: 65, order_id: 63, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a382b70  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,656 - logic_logger - INFO
....Item[65] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 65, order_id: 63, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a382b70  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,656 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,656 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,656 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,656 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,656 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,656 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5040) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,659 - logic_logger - INFO
..Order[63] {Update - client} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,659 - logic_logger - INFO
..Order[63] {State payment_status: Unpaid --invoice--> Invoiced} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,659 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5040)   										 - 2026-12-14 20:56:34,660 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5040)   										 - 2026-12-14 20:56:34,660 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,660 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,660 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,660 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f68b0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,662 - logic_logger - INFO
..Order[63] {Update - client} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a1f68b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,662 - logic_logger - INFO
..Order[63] {State payment_status: Invoiced --pay--> Paid} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a1f68b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,662 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f68b0)   										 - 2026-12-14 20:56:34,663 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f68b0)   										 - 2026-12-14 20:56:34,663 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a1f68b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,663 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a1f68b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,663 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a1f68b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,663 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f4f30) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,666 - logic_logger - INFO
..Order[63] {Update - client} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198120  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,666 - logic_logger - INFO
..Order[63] {State fulfillment_status: Submitted --ship--> Shipped} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198120  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,666 - logic_logger - INFO
..Order[63] {Formula date_shipped} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198120  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,666 - logic_logger - INFO
....Customer[63] {Update - Adjusting customer: balance} id: 63, name: C1 Shipping an Order publishes it 1797310594640510000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a3763d0  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,666 - logic_logger - INFO
....Item[65] {Update - Cascading order.fulfillment_status (,...)} id: 65, order_id: 63, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3834d0  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,667 - logic_logger - INFO
....Item[65] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 65, order_id: 63, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3834d0  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,667 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f4f30)   										 - 2026-12-14 20:56:34,667 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f4f30)   										 - 2026-12-14 20:56:34,667 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198120  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,667 - logic_logger - INFO
..Order[63] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198120  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,668 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198120  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,668 - logic_logger - INFO
..Order[63] {AfterFlush Event} id: 63, notes: Shipping an Order publishes it, customer_id: 63, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.655846, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198120  session: 0x10a1f4f30  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,668 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Submitting an Order does not publish (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f7790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,674 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a19b040  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,674 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b040  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,675 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b040  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,675 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7790)   										 - 2026-12-14 20:56:34,676 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7790)   										 - 2026-12-14 20:56:34,676 - logic_logger - INFO
..Order[64] {AfterFlush Event} id: 64, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b040  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,676 - logic_logger - INFO
..Order[64] {AfterFlush Event} id: 64, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b040  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,676 - logic_logger - INFO
..Order[64] {AfterFlush Event} id: 64, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b040  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,676 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f7240) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,679 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 64, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a3818b0  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,679 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 64, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a3818b0  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,679 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 64, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3818b0  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,679 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 64, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3818b0  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,680 - logic_logger - INFO
....Order[64] {Update - Adjusting order: item_count, amount_total} id: 64, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,680 - logic_logger - INFO
......Customer[64] {Update - Adjusting customer: balance} id: 64, name: C1 Submitting an Order does not p 1797310594670832000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a376450  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,680 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7240)   										 - 2026-12-14 20:56:34,681 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7240)   										 - 2026-12-14 20:56:34,681 - logic_logger - INFO
....Order[64] {AfterFlush Event} id: 64, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,681 - logic_logger - INFO
....Order[64] {AfterFlush Event} id: 64, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,681 - logic_logger - INFO
....Order[64] {AfterFlush Event} id: 64, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,681 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6690) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,685 - logic_logger - INFO
..Order[64] {Update - client} id: 64, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356c30  session: 0x10a1f6690  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,685 - logic_logger - INFO
..Order[64] {State fulfillment_status: Started --submit--> Submitted} id: 64, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356c30  session: 0x10a1f6690  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,685 - logic_logger - INFO
..Order[64] {Formula date_submitted} id: 64, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.685590, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356c30  session: 0x10a1f6690  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,685 - logic_logger - INFO
....Item[66] {Update - Cascading order.fulfillment_status (,...)} id: 66, order_id: 64, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a6a30  session: 0x10a1f6690  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,686 - logic_logger - INFO
....Item[66] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 66, order_id: 64, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a6a30  session: 0x10a1f6690  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,686 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6690)   										 - 2026-12-14 20:56:34,686 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6690)   										 - 2026-12-14 20:56:34,686 - logic_logger - INFO
..Order[64] {AfterFlush Event} id: 64, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.685590, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356c30  session: 0x10a1f6690  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,686 - logic_logger - INFO
..Order[64] {AfterFlush Event} id: 64, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.685590, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356c30  session: 0x10a1f6690  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,686 - logic_logger - INFO
..Order[64] {AfterFlush Event} id: 64, notes: Submitting an Order does not publish, customer_id: 64, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.685590, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356c30  session: 0x10a1f6690  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,686 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A shipped Order is not published again ✅ (0.05 s)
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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
    13. Constraint Order.order_locked  
  Item  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    16. Derive Item.unit_price as Copy(product.unit_price)  
    17. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: A shipped Order is not published again (7 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f6be0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,693 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a356a90  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,693 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356a90  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,693 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356a90  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,693 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6be0)   										 - 2026-12-14 20:56:34,694 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6be0)   										 - 2026-12-14 20:56:34,694 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356a90  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,694 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356a90  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,694 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356a90  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,694 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f48d0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,697 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 65, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a381310  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,697 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 65, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a381310  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,697 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 65, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a381310  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,698 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 65, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a381310  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,698 - logic_logger - INFO
....Order[65] {Update - Adjusting order: item_count, amount_total} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3575f0  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,698 - logic_logger - INFO
......Customer[65] {Update - Adjusting customer: balance} id: 65, name: C1 A shipped Order is not publish 1797310594689209000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35f0d0  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,698 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f48d0)   										 - 2026-12-14 20:56:34,699 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f48d0)   										 - 2026-12-14 20:56:34,699 - logic_logger - INFO
....Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3575f0  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,700 - logic_logger - INFO
....Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3575f0  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,700 - logic_logger - INFO
....Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3575f0  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,700 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f67a0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,719 - logic_logger - INFO
..Order[65] {Update - client} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b040  session: 0x10a1f67a0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,719 - logic_logger - INFO
..Order[65] {State fulfillment_status: Started --submit--> Submitted} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b040  session: 0x10a1f67a0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,719 - logic_logger - INFO
..Order[65] {Formula date_submitted} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b040  session: 0x10a1f67a0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,720 - logic_logger - INFO
....Item[67] {Update - Cascading order.fulfillment_status (,...)} id: 67, order_id: 65, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a1223f0  session: 0x10a1f67a0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,720 - logic_logger - INFO
....Item[67] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 67, order_id: 65, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a1223f0  session: 0x10a1f67a0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,720 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f67a0)   										 - 2026-12-14 20:56:34,720 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f67a0)   										 - 2026-12-14 20:56:34,721 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b040  session: 0x10a1f67a0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,721 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b040  session: 0x10a1f67a0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,721 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b040  session: 0x10a1f67a0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,721 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f9b0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,724 - logic_logger - INFO
..Order[65] {Update - client} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,724 - logic_logger - INFO
..Order[65] {State payment_status: Unpaid --invoice--> Invoiced} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,724 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,724 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,725 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,725 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,725 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,725 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f350) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,727 - logic_logger - INFO
..Order[65] {Update - client} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,727 - logic_logger - INFO
..Order[65] {State payment_status: Invoiced --pay--> Paid} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,728 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f350)   										 - 2026-12-14 20:56:34,728 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f350)   										 - 2026-12-14 20:56:34,728 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,728 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,728 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,728 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,731 - logic_logger - INFO
..Order[65] {Update - client} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,731 - logic_logger - INFO
..Order[65] {State fulfillment_status: Submitted --ship--> Shipped} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,731 - logic_logger - INFO
..Order[65] {Formula date_shipped} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,731 - logic_logger - INFO
....Customer[65] {Update - Adjusting customer: balance} id: 65, name: C1 A shipped Order is not publish 1797310594689209000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1fa450  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,731 - logic_logger - INFO
....Item[67] {Update - Cascading order.fulfillment_status (,...)} id: 67, order_id: 65, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a381b30  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,732 - logic_logger - INFO
....Item[67] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 67, order_id: 65, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a381b30  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,732 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f790)   										 - 2026-12-14 20:56:34,732 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f790)   										 - 2026-12-14 20:56:34,733 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,733 - logic_logger - INFO
..Order[65] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,733 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,733 - logic_logger - INFO
..Order[65] {AfterFlush Event} id: 65, notes: A shipped Order is not published again, customer_id: 65, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,733 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11fbd0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,736 - logic_logger - INFO
..Order[65] {Update - client} id: 65, notes:  [A shipped Order is not published again-->] late note, customer_id: 65, CreatedOn: None, date_shipped: 2026-12-14, amount_total: 200.0000000000, fulfillment_status: Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19af70  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,736 - logic_logger - INFO
..Order[65] {Constraint Failure (Order.order_locked): Order 65 is Shipped: it can be changed only by its actions} id: 65, notes:  [A shipped Order is not published again-->] late note, customer_id: 65, CreatedOn: None, date_shipped: 2026-12-14, amount_total: 200.0000000000, fulfillment_status: Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:34.720010, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19af70  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,736 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: New Order is Started (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f6e00) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,744 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: New Order is Started, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a356c30  session: 0x10a1f6e00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,744 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: New Order is Started, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356c30  session: 0x10a1f6e00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,744 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: New Order is Started, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356c30  session: 0x10a1f6e00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,744 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6e00)   										 - 2026-12-14 20:56:34,745 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6e00)   										 - 2026-12-14 20:56:34,745 - logic_logger - INFO
..Order[66] {AfterFlush Event} id: 66, notes: New Order is Started, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356c30  session: 0x10a1f6e00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,745 - logic_logger - INFO
..Order[66] {AfterFlush Event} id: 66, notes: New Order is Started, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356c30  session: 0x10a1f6e00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,745 - logic_logger - INFO
..Order[66] {AfterFlush Event} id: 66, notes: New Order is Started, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356c30  session: 0x10a1f6e00  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,745 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5590) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,749 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 66, product_id: 10, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a380a50  session: 0x10a1f5590  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,749 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 66, product_id: 10, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a380a50  session: 0x10a1f5590  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,749 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 66, product_id: 10, quantity: 1, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a380a50  session: 0x10a1f5590  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,749 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 66, product_id: 10, quantity: 1, amount: 100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a380a50  session: 0x10a1f5590  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,749 - logic_logger - INFO
....Order[66] {Update - Adjusting order: item_count, amount_total} id: 66, notes: New Order is Started, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356a90  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,749 - logic_logger - INFO
......Customer[66] {Update - Adjusting customer: balance} id: 66, name: C1 New Order is Started 1797310594740259000, balance:  [0E-10-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a375450  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,750 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5590)   										 - 2026-12-14 20:56:34,750 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5590)   										 - 2026-12-14 20:56:34,751 - logic_logger - INFO
....Order[66] {AfterFlush Event} id: 66, notes: New Order is Started, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356a90  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,751 - logic_logger - INFO
....Order[66] {AfterFlush Event} id: 66, notes: New Order is Started, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356a90  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,751 - logic_logger - INFO
....Order[66] {AfterFlush Event} id: 66, notes: New Order is Started, customer_id: 66, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356a90  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,751 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Submit without green goes to Submitted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f4f30) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,760 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a3575f0  session: 0x10a1f4f30  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,761 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3575f0  session: 0x10a1f4f30  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,761 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3575f0  session: 0x10a1f4f30  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,761 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f4f30)   										 - 2026-12-14 20:56:34,762 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f4f30)   										 - 2026-12-14 20:56:34,762 - logic_logger - INFO
..Order[67] {AfterFlush Event} id: 67, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3575f0  session: 0x10a1f4f30  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,762 - logic_logger - INFO
..Order[67] {AfterFlush Event} id: 67, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3575f0  session: 0x10a1f4f30  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,762 - logic_logger - INFO
..Order[67] {AfterFlush Event} id: 67, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3575f0  session: 0x10a1f4f30  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,762 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,765 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 67, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a21ba70  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,765 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 67, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a21ba70  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,765 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 67, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a21ba70  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,766 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 67, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a21ba70  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,766 - logic_logger - INFO
....Order[67] {Update - Adjusting order: item_count, amount_total} id: 67, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b790  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,766 - logic_logger - INFO
......Customer[67] {Update - Adjusting customer: balance} id: 67, name: C1 Submit without green goes to S 1797310594756879000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a171150  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,766 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f790)   										 - 2026-12-14 20:56:34,767 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f790)   										 - 2026-12-14 20:56:34,767 - logic_logger - INFO
....Order[67] {AfterFlush Event} id: 67, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b790  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,768 - logic_logger - INFO
....Order[67] {AfterFlush Event} id: 67, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b790  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,768 - logic_logger - INFO
....Order[67] {AfterFlush Event} id: 67, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b790  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,768 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f350) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,771 - logic_logger - INFO
..Order[67] {Update - client} id: 67, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,771 - logic_logger - INFO
..Order[67] {State fulfillment_status: Started --submit--> Submitted} id: 67, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,772 - logic_logger - INFO
..Order[67] {Formula date_submitted} id: 67, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.772181, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,772 - logic_logger - INFO
....Item[69] {Update - Cascading order.fulfillment_status (,...)} id: 69, order_id: 67, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a380550  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,772 - logic_logger - INFO
....Item[69] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 69, order_id: 67, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a380550  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,772 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f350)   										 - 2026-12-14 20:56:34,772 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f350)   										 - 2026-12-14 20:56:34,773 - logic_logger - INFO
..Order[67] {AfterFlush Event} id: 67, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.772181, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,773 - logic_logger - INFO
..Order[67] {AfterFlush Event} id: 67, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.772181, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,773 - logic_logger - INFO
..Order[67] {AfterFlush Event} id: 67, notes: Submit without green goes to Submitted, customer_id: 67, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.772181, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b380  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,773 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Submit with over 10 green goes to Discount Review (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f7020) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,783 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a198530  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,784 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,784 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,784 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7020)   										 - 2026-12-14 20:56:34,785 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7020)   										 - 2026-12-14 20:56:34,785 - logic_logger - INFO
..Order[68] {AfterFlush Event} id: 68, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,785 - logic_logger - INFO
..Order[68] {AfterFlush Event} id: 68, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,785 - logic_logger - INFO
..Order[68] {AfterFlush Event} id: 68, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,785 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f4d10) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,788 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 68, product_id: 12, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a3839d0  session: 0x10a1f4d10  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,788 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 68, product_id: 12, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a3839d0  session: 0x10a1f4d10  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,788 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 68, product_id: 12, quantity: 11, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a3839d0  session: 0x10a1f4d10  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,789 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 68, product_id: 12, quantity: 11, amount: 110.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a3839d0  session: 0x10a1f4d10  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,789 - logic_logger - INFO
....Order[68] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 68, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a1f4d10  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,789 - logic_logger - INFO
......Customer[68] {Update - Adjusting customer: balance} id: 68, name: C1 Submit with over 10 green goes 1797310594779926000, balance:  [0E-10-->] 110.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a376650  session: 0x10a1f4d10  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,789 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f4d10)   										 - 2026-12-14 20:56:34,790 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f4d10)   										 - 2026-12-14 20:56:34,790 - logic_logger - INFO
....Order[68] {AfterFlush Event} id: 68, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a1f4d10  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,791 - logic_logger - INFO
....Order[68] {AfterFlush Event} id: 68, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a1f4d10  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,791 - logic_logger - INFO
....Order[68] {AfterFlush Event} id: 68, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a1f4d10  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,791 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6e00) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,794 - logic_logger - INFO
..Order[68] {Update - client} id: 68, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f6e00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,794 - logic_logger - INFO
..Order[68] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 68, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f6e00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,795 - logic_logger - INFO
..Order[68] {Formula date_submitted} id: 68, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.795169, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f6e00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,795 - logic_logger - INFO
....Item[70] {Update - Cascading order.fulfillment_status (,...)} id: 70, order_id: 68, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a123570  session: 0x10a1f6e00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,795 - logic_logger - INFO
....Item[70] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 70, order_id: 68, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a123570  session: 0x10a1f6e00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,795 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6e00)   										 - 2026-12-14 20:56:34,795 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6e00)   										 - 2026-12-14 20:56:34,796 - logic_logger - INFO
..Order[68] {AfterFlush Event} id: 68, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.795169, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f6e00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,796 - logic_logger - INFO
..Order[68] {AfterFlush Event} id: 68, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.795169, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f6e00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,796 - logic_logger - INFO
..Order[68] {AfterFlush Event} id: 68, notes: Submit with over 10 green goes to Discount Review, customer_id: 68, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.795169, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355d90  session: 0x10a1f6e00  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,796 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Exactly 10 green units go to Submitted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f6be0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,804 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a19b930  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,804 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,804 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,805 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6be0)   										 - 2026-12-14 20:56:34,805 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6be0)   										 - 2026-12-14 20:56:34,806 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,806 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,806 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,806 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6250) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,809 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 69, product_id: 12, quantity: 10, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a381d10  session: 0x10a1f6250  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,809 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 69, product_id: 12, quantity: 10, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a381d10  session: 0x10a1f6250  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,809 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 69, product_id: 12, quantity: 10, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a381d10  session: 0x10a1f6250  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,809 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 69, product_id: 12, quantity: 10, amount: 100.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a381d10  session: 0x10a1f6250  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,809 - logic_logger - INFO
....Order[69] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 69, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 10, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354530  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,810 - logic_logger - INFO
......Customer[69] {Update - Adjusting customer: balance} id: 69, name: C1 Exactly 10 green units go to S 1797310594800545000, balance:  [0E-10-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35efd0  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,810 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6250)   										 - 2026-12-14 20:56:34,811 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6250)   										 - 2026-12-14 20:56:34,811 - logic_logger - INFO
....Order[69] {AfterFlush Event} id: 69, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 10, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354530  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,811 - logic_logger - INFO
....Order[69] {AfterFlush Event} id: 69, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 10, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354530  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,811 - logic_logger - INFO
....Order[69] {AfterFlush Event} id: 69, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 10, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354530  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,811 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f58c0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,815 - logic_logger - INFO
..Order[69] {Update - client} id: 69, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total: 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 10, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f58c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,815 - logic_logger - INFO
..Order[69] {State fulfillment_status: Started --submit--> Submitted} id: 69, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total: 100.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 10, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f58c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,815 - logic_logger - INFO
..Order[69] {Formula date_submitted} id: 69, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total: 100.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 10, date_submitted:  [None-->] 2026-12-14 20:56:34.815852, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f58c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,815 - logic_logger - INFO
....Item[71] {Update - Cascading order.fulfillment_status (,...)} id: 71, order_id: 69, product_id: 12, quantity: 10, amount: 100.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a3a5450  session: 0x10a1f58c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,816 - logic_logger - INFO
....Item[71] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 71, order_id: 69, product_id: 12, quantity: 10, amount: 100.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a3a5450  session: 0x10a1f58c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,816 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f58c0)   										 - 2026-12-14 20:56:34,816 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f58c0)   										 - 2026-12-14 20:56:34,816 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total: 100.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 10, date_submitted:  [None-->] 2026-12-14 20:56:34.815852, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f58c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,816 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total: 100.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 10, date_submitted:  [None-->] 2026-12-14 20:56:34.815852, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f58c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,816 - logic_logger - INFO
..Order[69] {AfterFlush Event} id: 69, notes: Exactly 10 green units go to Submitted, customer_id: 69, CreatedOn: None, date_shipped: None, amount_total: 100.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 10, date_submitted:  [None-->] 2026-12-14 20:56:34.815852, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f58c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,816 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submit without Items is rejected ✅ (0.02 s)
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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. State Rule Order.fulfillment_status (action: fulfillment_action)  
    9. Constraint Order.item_required_to_submit  
```
**Logic Log** in Scenario: Submit without Items is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11f130) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,826 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Submit without Items is rejected, customer_id: 70, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a19b930  session: 0x10a11f130  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,826 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Submit without Items is rejected, customer_id: 70, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f130  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,827 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Submit without Items is rejected, customer_id: 70, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f130  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,827 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f130)   										 - 2026-12-14 20:56:34,828 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f130)   										 - 2026-12-14 20:56:34,828 - logic_logger - INFO
..Order[70] {AfterFlush Event} id: 70, notes: Submit without Items is rejected, customer_id: 70, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f130  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,828 - logic_logger - INFO
..Order[70] {AfterFlush Event} id: 70, notes: Submit without Items is rejected, customer_id: 70, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f130  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,828 - logic_logger - INFO
..Order[70] {AfterFlush Event} id: 70, notes: Submit without Items is rejected, customer_id: 70, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f130  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,828 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11fce0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,832 - logic_logger - INFO
..Order[70] {Update - client} id: 70, notes: Submit without Items is rejected, customer_id: 70, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198530  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,832 - logic_logger - INFO
..Order[70] {State fulfillment_status: Started --submit--> Submitted} id: 70, notes: Submit without Items is rejected, customer_id: 70, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198530  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,832 - logic_logger - INFO
..Order[70] {Formula date_submitted} id: 70, notes: Submit without Items is rejected, customer_id: 70, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.832985, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198530  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,833 - logic_logger - INFO
..Order[70] {Constraint Failure (Order.item_required_to_submit): Order 70 must have at least one Item to submit} id: 70, notes: Submit without Items is rejected, customer_id: 70, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:34.832985, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198530  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,833 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Manager approves the discount (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f58c0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,842 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a354530  session: 0x10a1f58c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,842 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354530  session: 0x10a1f58c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,842 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354530  session: 0x10a1f58c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,842 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f58c0)   										 - 2026-12-14 20:56:34,843 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f58c0)   										 - 2026-12-14 20:56:34,843 - logic_logger - INFO
..Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354530  session: 0x10a1f58c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,844 - logic_logger - INFO
..Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354530  session: 0x10a1f58c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,844 - logic_logger - INFO
..Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354530  session: 0x10a1f58c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,844 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5f20) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,847 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 71, product_id: 12, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a382a30  session: 0x10a1f5f20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,847 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 71, product_id: 12, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a382a30  session: 0x10a1f5f20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,847 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 71, product_id: 12, quantity: 11, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a382a30  session: 0x10a1f5f20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,847 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 71, product_id: 12, quantity: 11, amount: 110.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a382a30  session: 0x10a1f5f20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,847 - logic_logger - INFO
....Order[71] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,847 - logic_logger - INFO
......Customer[71] {Update - Adjusting customer: balance} id: 71, name: C1 Manager approves the discount 1797310594838460000, balance:  [0E-10-->] 110.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a375850  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,848 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5f20)   										 - 2026-12-14 20:56:34,848 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5f20)   										 - 2026-12-14 20:56:34,849 - logic_logger - INFO
....Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,849 - logic_logger - INFO
....Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,849 - logic_logger - INFO
....Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,849 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6690) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,852 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 71, product_id: 10, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a381e50  session: 0x10a1f6690  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,852 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 71, product_id: 10, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a381e50  session: 0x10a1f6690  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,852 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 71, product_id: 10, quantity: 1, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a381e50  session: 0x10a1f6690  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,853 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 71, product_id: 10, quantity: 1, amount: 100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a381e50  session: 0x10a1f6690  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,853 - logic_logger - INFO
....Order[71] {Update - Adjusting order: item_count, amount_total} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [110.0000000000-->] 210.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355570  session: 0x10a1f6690  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,853 - logic_logger - INFO
......Customer[71] {Update - Adjusting customer: balance} id: 71, name: C1 Manager approves the discount 1797310594838460000, balance:  [110.0000000000-->] 210.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a377dd0  session: 0x10a1f6690  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,853 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6690)   										 - 2026-12-14 20:56:34,854 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6690)   										 - 2026-12-14 20:56:34,854 - logic_logger - INFO
....Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [110.0000000000-->] 210.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355570  session: 0x10a1f6690  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,854 - logic_logger - INFO
....Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [110.0000000000-->] 210.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355570  session: 0x10a1f6690  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,854 - logic_logger - INFO
....Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [110.0000000000-->] 210.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355570  session: 0x10a1f6690  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,854 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5bf0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,858 - logic_logger - INFO
..Order[71] {Update - client} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356a90  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,858 - logic_logger - INFO
..Order[71] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356a90  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,858 - logic_logger - INFO
..Order[71] {Formula date_submitted} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.858812, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356a90  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,858 - logic_logger - INFO
....Item[72] {Update - Cascading order.fulfillment_status (,...)} id: 72, order_id: 71, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a33b2f0  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,859 - logic_logger - INFO
....Item[72] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 72, order_id: 71, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a33b2f0  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,859 - logic_logger - INFO
....Item[73] {Update - Cascading order.fulfillment_status (,...)} id: 73, order_id: 71, product_id: 10, quantity: 1, amount: 100.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a33a0d0  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,859 - logic_logger - INFO
....Item[73] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 73, order_id: 71, product_id: 10, quantity: 1, amount: 100.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a33a0d0  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,859 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5bf0)   										 - 2026-12-14 20:56:34,859 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5bf0)   										 - 2026-12-14 20:56:34,859 - logic_logger - INFO
..Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.858812, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356a90  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,859 - logic_logger - INFO
..Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.858812, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356a90  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,859 - logic_logger - INFO
..Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.858812, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356a90  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,860 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5590) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,888 - logic_logger - INFO
..Order[71] {Update - client} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.858812, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3553d0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,888 - logic_logger - INFO
..Order[71] {State fulfillment_status: Discount Review --approve_discount--> Submitted} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.858812, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3553d0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,888 - logic_logger - INFO
..Order[71] {Formula approved_by} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.858812, approved_by:  [None-->] u2, date_approved: None, discount_percent: 0.0000  row: 0x10a3553d0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,889 - logic_logger - INFO
..Order[71] {Formula date_approved} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.858812, approved_by:  [None-->] u2, date_approved:  [None-->] 2026-12-14 20:56:34.889183, discount_percent: 0.0000  row: 0x10a3553d0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,889 - logic_logger - INFO
..Order[71] {Formula discount_percent} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total: 210.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.858812, approved_by:  [None-->] u2, date_approved:  [None-->] 2026-12-14 20:56:34.889183, discount_percent:  [0.0000-->] 10.0000  row: 0x10a3553d0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,889 - logic_logger - INFO
....Item[72] {Update - Cascading order.discount_percent (,...)} id: 72, order_id: 71, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a3a44b0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,889 - logic_logger - INFO
....Item[72] {Formula discount_percent} id: 72, order_id: 71, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent:  [0.0000-->] 10.0000  row: 0x10a3a44b0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,890 - logic_logger - INFO
....Item[72] {Formula amount} id: 72, order_id: 71, product_id: 12, quantity: 11, amount:  [110.0000000000-->] 99.00, unit_price: 10.0000000000, green: True, discount_percent:  [0.0000-->] 10.0000  row: 0x10a3a44b0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,890 - logic_logger - INFO
......Order[71] {Update - Adjusting order: amount_total} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 199.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.858812, approved_by: u2, date_approved: 2026-12-14 20:56:34.889183, discount_percent: 10.0000  row: 0x10a3553d0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,890 - logic_logger - INFO
......Order[71] {Event nesting suppressed: State} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 199.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.858812, approved_by: u2, date_approved: 2026-12-14 20:56:34.889183, discount_percent: 10.0000  row: 0x10a3553d0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,890 - logic_logger - INFO
......Order[71] {Formula date_approved} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 199.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.858812, approved_by: u2, date_approved:  [2026-12-14 20:56:34.889183-->] 2026-12-14 20:56:34.890642, discount_percent: 10.0000  row: 0x10a3553d0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,890 - logic_logger - INFO
........Customer[71] {Update - Adjusting customer: balance} id: 71, name: C1 Manager approves the discount 1797310594838460000, balance:  [210.0000000000-->] 199.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35d150  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,890 - logic_logger - INFO
....Item[73] {Update - Cascading order.discount_percent (,...)} id: 73, order_id: 71, product_id: 10, quantity: 1, amount: 100.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a6210  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,891 - logic_logger - INFO
....Item[73] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 73, order_id: 71, product_id: 10, quantity: 1, amount: 100.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a6210  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,891 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5590)   										 - 2026-12-14 20:56:34,891 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5590)   										 - 2026-12-14 20:56:34,892 - logic_logger - INFO
..Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 199.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.858812, approved_by:  [None-->] u2, date_approved:  [None-->] 2026-12-14 20:56:34.890642, discount_percent:  [0.0000-->] 10.0000  row: 0x10a3553d0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,892 - logic_logger - INFO
..Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 199.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.858812, approved_by:  [None-->] u2, date_approved:  [None-->] 2026-12-14 20:56:34.890642, discount_percent:  [0.0000-->] 10.0000  row: 0x10a3553d0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,892 - logic_logger - INFO
..Order[71] {AfterFlush Event} id: 71, notes: Manager approves the discount, customer_id: 71, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 199.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 2, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.858812, approved_by:  [None-->] u2, date_approved:  [None-->] 2026-12-14 20:56:34.890642, discount_percent:  [0.0000-->] 10.0000  row: 0x10a3553d0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,892 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Manager rejects the discount at full price (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11f350) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,916 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a198530  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,916 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,916 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,916 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f350)   										 - 2026-12-14 20:56:34,917 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f350)   										 - 2026-12-14 20:56:34,917 - logic_logger - INFO
..Order[72] {AfterFlush Event} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,917 - logic_logger - INFO
..Order[72] {AfterFlush Event} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,917 - logic_logger - INFO
..Order[72] {AfterFlush Event} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a198530  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,917 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f9b0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,921 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 72, product_id: 12, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a3818b0  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,921 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 72, product_id: 12, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a3818b0  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,921 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 72, product_id: 12, quantity: 11, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a3818b0  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,921 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 72, product_id: 12, quantity: 11, amount: 110.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a3818b0  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,921 - logic_logger - INFO
....Order[72] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,921 - logic_logger - INFO
......Customer[72] {Update - Adjusting customer: balance} id: 72, name: C1 Manager rejects the discount a 1797310594912122000, balance:  [0E-10-->] 110.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a3775d0  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,922 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,922 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,923 - logic_logger - INFO
....Order[72] {AfterFlush Event} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,923 - logic_logger - INFO
....Order[72] {AfterFlush Event} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,923 - logic_logger - INFO
....Order[72] {AfterFlush Event} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198e20  session: 0x10a11f9b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,923 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f7570) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,926 - logic_logger - INFO
..Order[72] {Update - client} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,926 - logic_logger - INFO
..Order[72] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,927 - logic_logger - INFO
..Order[72] {Formula date_submitted} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.927414, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,927 - logic_logger - INFO
....Item[74] {Update - Cascading order.fulfillment_status (,...)} id: 74, order_id: 72, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a382670  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,927 - logic_logger - INFO
....Item[74] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 74, order_id: 72, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a382670  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,927 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7570)   										 - 2026-12-14 20:56:34,928 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7570)   										 - 2026-12-14 20:56:34,928 - logic_logger - INFO
..Order[72] {AfterFlush Event} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.927414, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,928 - logic_logger - INFO
..Order[72] {AfterFlush Event} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.927414, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,928 - logic_logger - INFO
..Order[72] {AfterFlush Event} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.927414, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a1f7570  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,928 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f7020) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,931 - logic_logger - INFO
..Order[72] {Update - client} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.927414, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,931 - logic_logger - INFO
..Order[72] {State fulfillment_status: Discount Review --reject_discount--> Submitted} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.927414, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,931 - logic_logger - INFO
....Item[74] {Update - Cascading order.fulfillment_status (,...)} id: 74, order_id: 72, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a382df0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,932 - logic_logger - INFO
....Item[74] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 74, order_id: 72, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a382df0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,932 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7020)   										 - 2026-12-14 20:56:34,932 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7020)   										 - 2026-12-14 20:56:34,932 - logic_logger - INFO
..Order[72] {AfterFlush Event} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.927414, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,932 - logic_logger - INFO
..Order[72] {AfterFlush Event} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.927414, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,932 - logic_logger - INFO
..Order[72] {AfterFlush Event} id: 72, notes: Manager rejects the discount at full price, customer_id: 72, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.927414, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,932 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.discount_decision_by_manager  
  Item  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.unit_price as Copy(product.unit_price)  
    16. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Non-manager approval is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11f9b0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,946 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a19b1e0  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,947 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,947 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,947 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,948 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f9b0)   										 - 2026-12-14 20:56:34,948 - logic_logger - INFO
..Order[73] {AfterFlush Event} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,948 - logic_logger - INFO
..Order[73] {AfterFlush Event} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,948 - logic_logger - INFO
..Order[73] {AfterFlush Event} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,948 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,951 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 73, product_id: 12, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a3823f0  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,951 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 73, product_id: 12, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a3823f0  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,951 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 73, product_id: 12, quantity: 11, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a3823f0  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,952 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 73, product_id: 12, quantity: 11, amount: 110.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a3823f0  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,952 - logic_logger - INFO
....Order[73] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,952 - logic_logger - INFO
......Customer[73] {Update - Adjusting customer: balance} id: 73, name: C1 Non-manager approval is reject 1797310594942503000, balance:  [0E-10-->] 110.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a0a3e50  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,953 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f790)   										 - 2026-12-14 20:56:34,953 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f790)   										 - 2026-12-14 20:56:34,954 - logic_logger - INFO
....Order[73] {AfterFlush Event} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,954 - logic_logger - INFO
....Order[73] {AfterFlush Event} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,954 - logic_logger - INFO
....Order[73] {AfterFlush Event} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b930  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,954 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11fbd0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,958 - logic_logger - INFO
..Order[73] {Update - client} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,958 - logic_logger - INFO
..Order[73] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,958 - logic_logger - INFO
..Order[73] {Formula date_submitted} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.958714, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,958 - logic_logger - INFO
....Item[75] {Update - Cascading order.fulfillment_status (,...)} id: 75, order_id: 73, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a3836b0  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,959 - logic_logger - INFO
....Item[75] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 75, order_id: 73, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a3836b0  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,959 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fbd0)   										 - 2026-12-14 20:56:34,959 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fbd0)   										 - 2026-12-14 20:56:34,959 - logic_logger - INFO
..Order[73] {AfterFlush Event} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.958714, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,959 - logic_logger - INFO
..Order[73] {AfterFlush Event} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.958714, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,959 - logic_logger - INFO
..Order[73] {AfterFlush Event} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.958714, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,959 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5bf0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,962 - logic_logger - INFO
..Order[73] {Update - client} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.958714, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356b60  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,962 - logic_logger - INFO
..Order[73] {State fulfillment_status: Discount Review --approve_discount--> Submitted} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.958714, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356b60  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,963 - logic_logger - INFO
..Order[73] {Formula approved_by} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.958714, approved_by:  [None-->] admin, date_approved: None, discount_percent: 0.0000  row: 0x10a356b60  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,963 - logic_logger - INFO
..Order[73] {Formula date_approved} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.958714, approved_by:  [None-->] admin, date_approved:  [None-->] 2026-12-14 20:56:34.963201, discount_percent: 0.0000  row: 0x10a356b60  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,963 - logic_logger - INFO
..Order[73] {Formula discount_percent} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.958714, approved_by:  [None-->] admin, date_approved:  [None-->] 2026-12-14 20:56:34.963201, discount_percent:  [0.0000-->] 10.0000  row: 0x10a356b60  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,963 - logic_logger - INFO
..Order[73] {Constraint Failure (Order.discount_decision_by_manager): Only a manager may approve or reject a discount} id: 73, notes: Non-manager approval is rejected, customer_id: 73, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.958714, approved_by:  [None-->] admin, date_approved:  [None-->] 2026-12-14 20:56:34.963201, discount_percent:  [0.0000-->] 10.0000  row: 0x10a356b60  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,963 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.discount_decision_by_manager  
  Item  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.unit_price as Copy(product.unit_price)  
    16. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Non-manager rejection is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f5040) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,972 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a355570  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,972 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,972 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,972 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5040)   										 - 2026-12-14 20:56:34,973 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5040)   										 - 2026-12-14 20:56:34,974 - logic_logger - INFO
..Order[74] {AfterFlush Event} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,974 - logic_logger - INFO
..Order[74] {AfterFlush Event} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,974 - logic_logger - INFO
..Order[74] {AfterFlush Event} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,974 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6250) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,977 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 74, product_id: 12, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a3805f0  session: 0x10a1f6250  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,977 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 74, product_id: 12, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a3805f0  session: 0x10a1f6250  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,977 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 74, product_id: 12, quantity: 11, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a3805f0  session: 0x10a1f6250  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,977 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 74, product_id: 12, quantity: 11, amount: 110.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a3805f0  session: 0x10a1f6250  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,977 - logic_logger - INFO
....Order[74] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3560d0  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,978 - logic_logger - INFO
......Customer[74] {Update - Adjusting customer: balance} id: 74, name: C1 Non-manager rejection is rejec 1797310594968658000, balance:  [0E-10-->] 110.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a374dd0  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,978 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6250)   										 - 2026-12-14 20:56:34,979 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6250)   										 - 2026-12-14 20:56:34,979 - logic_logger - INFO
....Order[74] {AfterFlush Event} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3560d0  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,979 - logic_logger - INFO
....Order[74] {AfterFlush Event} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3560d0  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,979 - logic_logger - INFO
....Order[74] {AfterFlush Event} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3560d0  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,979 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f48d0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,983 - logic_logger - INFO
..Order[74] {Update - client} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356d00  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,983 - logic_logger - INFO
..Order[74] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356d00  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,983 - logic_logger - INFO
..Order[74] {Formula date_submitted} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.983815, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356d00  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,983 - logic_logger - INFO
....Item[76] {Update - Cascading order.fulfillment_status (,...)} id: 76, order_id: 74, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a3a5ef0  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,984 - logic_logger - INFO
....Item[76] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 76, order_id: 74, product_id: 12, quantity: 11, amount: 110.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a3a5ef0  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,984 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f48d0)   										 - 2026-12-14 20:56:34,984 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f48d0)   										 - 2026-12-14 20:56:34,984 - logic_logger - INFO
..Order[74] {AfterFlush Event} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.983815, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356d00  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,984 - logic_logger - INFO
..Order[74] {AfterFlush Event} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.983815, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356d00  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,984 - logic_logger - INFO
..Order[74] {AfterFlush Event} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted:  [None-->] 2026-12-14 20:56:34.983815, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356d00  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,984 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6cf0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,987 - logic_logger - INFO
..Order[74] {Update - client} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.983815, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354870  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,987 - logic_logger - INFO
..Order[74] {State fulfillment_status: Discount Review --reject_discount--> Submitted} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.983815, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354870  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,987 - logic_logger - INFO
..Order[74] {Constraint Failure (Order.discount_decision_by_manager): Only a manager may approve or reject a discount} id: 74, notes: Non-manager rejection is rejected, customer_id: 74, CreatedOn: None, date_shipped: None, amount_total: 110.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 11, date_submitted: 2026-12-14 20:56:34.983815, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354870  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:34,988 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.paid_before_ship  
  Item  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.unit_price as Copy(product.unit_price)  
    16. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Ship before payment is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f5e10) (sqlalchemy before_flush)			 - 2026-12-14 20:56:34,995 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a356a90  session: 0x10a1f5e10  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,995 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356a90  session: 0x10a1f5e10  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,995 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356a90  session: 0x10a1f5e10  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,995 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5e10)   										 - 2026-12-14 20:56:34,996 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5e10)   										 - 2026-12-14 20:56:34,996 - logic_logger - INFO
..Order[75] {AfterFlush Event} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356a90  session: 0x10a1f5e10  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,997 - logic_logger - INFO
..Order[75] {AfterFlush Event} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356a90  session: 0x10a1f5e10  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,997 - logic_logger - INFO
..Order[75] {AfterFlush Event} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356a90  session: 0x10a1f5e10  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:34,997 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11fce0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,000 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 75, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a33afd0  session: 0x10a11fce0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,000 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 75, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a33afd0  session: 0x10a11fce0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,000 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 75, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a33afd0  session: 0x10a11fce0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,000 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 75, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a33afd0  session: 0x10a11fce0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,000 - logic_logger - INFO
....Order[75] {Update - Adjusting order: item_count, amount_total} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,000 - logic_logger - INFO
......Customer[75] {Update - Adjusting customer: balance} id: 75, name: C1 Ship before payment is rejecte 1797310594990934000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a376bd0  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,001 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fce0)   										 - 2026-12-14 20:56:35,001 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fce0)   										 - 2026-12-14 20:56:35,002 - logic_logger - INFO
....Order[75] {AfterFlush Event} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,002 - logic_logger - INFO
....Order[75] {AfterFlush Event} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,002 - logic_logger - INFO
....Order[75] {AfterFlush Event} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19bad0  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,002 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f350) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,005 - logic_logger - INFO
..Order[75] {Update - client} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198530  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,006 - logic_logger - INFO
..Order[75] {State fulfillment_status: Started --submit--> Submitted} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198530  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,006 - logic_logger - INFO
..Order[75] {Formula date_submitted} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.006469, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198530  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,006 - logic_logger - INFO
....Item[77] {Update - Cascading order.fulfillment_status (,...)} id: 77, order_id: 75, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a382170  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,006 - logic_logger - INFO
....Item[77] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 77, order_id: 75, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a382170  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,006 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f350)   										 - 2026-12-14 20:56:35,007 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f350)   										 - 2026-12-14 20:56:35,007 - logic_logger - INFO
..Order[75] {AfterFlush Event} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.006469, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198530  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,007 - logic_logger - INFO
..Order[75] {AfterFlush Event} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.006469, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198530  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,007 - logic_logger - INFO
..Order[75] {AfterFlush Event} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.006469, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a198530  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,007 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f130) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,009 - logic_logger - INFO
..Order[75] {Update - client} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.006469, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357d40  session: 0x10a11f130  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,010 - logic_logger - INFO
..Order[75] {State fulfillment_status: Submitted --ship--> Shipped} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.006469, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357d40  session: 0x10a11f130  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,010 - logic_logger - INFO
..Order[75] {Formula date_shipped} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.006469, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357d40  session: 0x10a11f130  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,010 - logic_logger - INFO
....Customer[75] {Update - Adjusting customer: balance} id: 75, name: C1 Ship before payment is rejecte 1797310594990934000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1fafd0  session: 0x10a11f130  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,010 - logic_logger - INFO
..Order[75] {Constraint Failure (Order.paid_before_ship): Order 75 must be Paid before it ships (it is Unpaid)} id: 75, notes: Ship before payment is rejected, customer_id: 75, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.006469, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357d40  session: 0x10a11f130  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,011 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Ship after payment sets date_shipped ✅ (0.03 s)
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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.unit_price as Copy(product.unit_price)  
    16. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Ship after payment sets date_shipped (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f6cf0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,020 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a356ea0  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,020 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356ea0  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,020 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356ea0  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,020 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6cf0)   										 - 2026-12-14 20:56:35,021 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6cf0)   										 - 2026-12-14 20:56:35,021 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356ea0  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,021 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356ea0  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,021 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356ea0  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,021 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f4270) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,024 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 76, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a383c50  session: 0x10a1f4270  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,024 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 76, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a383c50  session: 0x10a1f4270  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,025 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 76, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a383c50  session: 0x10a1f4270  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,025 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 76, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a383c50  session: 0x10a1f4270  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,025 - logic_logger - INFO
....Order[76] {Update - Adjusting order: item_count, amount_total} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354870  session: 0x10a1f4270  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,025 - logic_logger - INFO
......Customer[76] {Update - Adjusting customer: balance} id: 76, name: C1 Ship after payment sets date_s 1797310595016117000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a17e4d0  session: 0x10a1f4270  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,026 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f4270)   										 - 2026-12-14 20:56:35,026 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f4270)   										 - 2026-12-14 20:56:35,027 - logic_logger - INFO
....Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354870  session: 0x10a1f4270  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,027 - logic_logger - INFO
....Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354870  session: 0x10a1f4270  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,027 - logic_logger - INFO
....Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354870  session: 0x10a1f4270  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,027 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5f20) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,030 - logic_logger - INFO
..Order[76] {Update - client} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355640  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,030 - logic_logger - INFO
..Order[76] {State fulfillment_status: Started --submit--> Submitted} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355640  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,031 - logic_logger - INFO
..Order[76] {Formula date_submitted} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355640  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,031 - logic_logger - INFO
....Item[78] {Update - Cascading order.fulfillment_status (,...)} id: 78, order_id: 76, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a4050  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,031 - logic_logger - INFO
....Item[78] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 78, order_id: 76, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a4050  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,031 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5f20)   										 - 2026-12-14 20:56:35,031 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5f20)   										 - 2026-12-14 20:56:35,032 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355640  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,032 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355640  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,032 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355640  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,032 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5590) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,034 - logic_logger - INFO
..Order[76] {Update - client} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3554a0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,034 - logic_logger - INFO
..Order[76] {State payment_status: Unpaid --invoice--> Invoiced} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3554a0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,035 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5590)   										 - 2026-12-14 20:56:35,035 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5590)   										 - 2026-12-14 20:56:35,035 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3554a0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,035 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3554a0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,035 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3554a0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,035 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f58c0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,038 - logic_logger - INFO
..Order[76] {Update - client} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354600  session: 0x10a1f58c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,038 - logic_logger - INFO
..Order[76] {State payment_status: Invoiced --pay--> Paid} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354600  session: 0x10a1f58c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,038 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f58c0)   										 - 2026-12-14 20:56:35,039 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f58c0)   										 - 2026-12-14 20:56:35,039 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354600  session: 0x10a1f58c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,039 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354600  session: 0x10a1f58c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,039 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354600  session: 0x10a1f58c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,039 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5bf0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,041 - logic_logger - INFO
..Order[76] {Update - client} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354940  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,042 - logic_logger - INFO
..Order[76] {State fulfillment_status: Submitted --ship--> Shipped} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354940  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,042 - logic_logger - INFO
..Order[76] {Formula date_shipped} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354940  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,042 - logic_logger - INFO
....Customer[76] {Update - Adjusting customer: balance} id: 76, name: C1 Ship after payment sets date_s 1797310595016117000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a17de50  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,042 - logic_logger - INFO
....Item[78] {Update - Cascading order.fulfillment_status (,...)} id: 78, order_id: 76, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a1e9ef0  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,043 - logic_logger - INFO
....Item[78] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 78, order_id: 76, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a1e9ef0  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,043 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5bf0)   										 - 2026-12-14 20:56:35,043 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5bf0)   										 - 2026-12-14 20:56:35,044 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354940  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,044 - logic_logger - INFO
..Order[76] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354940  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,044 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354940  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,044 - logic_logger - INFO
..Order[76] {AfterFlush Event} id: 76, notes: Ship after payment sets date_shipped, customer_id: 76, CreatedOn: None, date_shipped:  [None-->] 2026-12-14, amount_total: 200.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.031339, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354940  session: 0x10a1f5bf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,044 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Ship from Started is not allowed (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11f9b0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,054 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Ship from Started is not allowed, customer_id: 77, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a19b930  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,054 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Ship from Started is not allowed, customer_id: 77, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,054 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Ship from Started is not allowed, customer_id: 77, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,055 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f9b0)   										 - 2026-12-14 20:56:35,055 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f9b0)   										 - 2026-12-14 20:56:35,056 - logic_logger - INFO
..Order[77] {AfterFlush Event} id: 77, notes: Ship from Started is not allowed, customer_id: 77, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,056 - logic_logger - INFO
..Order[77] {AfterFlush Event} id: 77, notes: Ship from Started is not allowed, customer_id: 77, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,056 - logic_logger - INFO
..Order[77] {AfterFlush Event} id: 77, notes: Ship from Started is not allowed, customer_id: 77, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f9b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,056 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11fbd0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,059 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 77, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a383d90  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,059 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 77, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a383d90  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,059 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 77, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a383d90  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,059 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 77, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a383d90  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,059 - logic_logger - INFO
....Order[77] {Update - Adjusting order: item_count, amount_total} id: 77, notes: Ship from Started is not allowed, customer_id: 77, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357520  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,059 - logic_logger - INFO
......Customer[77] {Update - Adjusting customer: balance} id: 77, name: C1 Ship from Started is not allow 1797310595050648000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1fa4d0  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,060 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fbd0)   										 - 2026-12-14 20:56:35,060 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fbd0)   										 - 2026-12-14 20:56:35,061 - logic_logger - INFO
....Order[77] {AfterFlush Event} id: 77, notes: Ship from Started is not allowed, customer_id: 77, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357520  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,061 - logic_logger - INFO
....Order[77] {AfterFlush Event} id: 77, notes: Ship from Started is not allowed, customer_id: 77, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357520  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,061 - logic_logger - INFO
....Order[77] {AfterFlush Event} id: 77, notes: Ship from Started is not allowed, customer_id: 77, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357520  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,061 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Cancel a Started Order (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f7790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,073 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a356ea0  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,073 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356ea0  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,073 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356ea0  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,074 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7790)   										 - 2026-12-14 20:56:35,074 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7790)   										 - 2026-12-14 20:56:35,075 - logic_logger - INFO
..Order[78] {AfterFlush Event} id: 78, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356ea0  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,075 - logic_logger - INFO
..Order[78] {AfterFlush Event} id: 78, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356ea0  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,075 - logic_logger - INFO
..Order[78] {AfterFlush Event} id: 78, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356ea0  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,075 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6be0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,078 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 78, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a380a50  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,078 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 78, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a380a50  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,078 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 78, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a380a50  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,079 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 78, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a380a50  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,079 - logic_logger - INFO
....Order[78] {Update - Adjusting order: item_count, amount_total} id: 78, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357110  session: 0x10a1f6be0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,079 - logic_logger - INFO
......Customer[78] {Update - Adjusting customer: balance} id: 78, name: C1 Cancel a Started Order 1797310595069843000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a3773d0  session: 0x10a1f6be0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,079 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6be0)   										 - 2026-12-14 20:56:35,080 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6be0)   										 - 2026-12-14 20:56:35,080 - logic_logger - INFO
....Order[78] {AfterFlush Event} id: 78, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357110  session: 0x10a1f6be0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,080 - logic_logger - INFO
....Order[78] {AfterFlush Event} id: 78, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357110  session: 0x10a1f6be0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,080 - logic_logger - INFO
....Order[78] {AfterFlush Event} id: 78, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357110  session: 0x10a1f6be0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,080 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6250) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,084 - logic_logger - INFO
..Order[78] {Update - client} id: 78, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357790  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,084 - logic_logger - INFO
..Order[78] {State fulfillment_status: Started --cancel--> Cancelled} id: 78, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357790  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,084 - logic_logger - INFO
....Customer[78] {Update - Adjusting customer: balance} id: 78, name: C1 Cancel a Started Order 1797310595069843000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35e450  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,084 - logic_logger - INFO
....Item[80] {Update - Cascading order.fulfillment_status (,...)} id: 80, order_id: 78, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a49b0  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,085 - logic_logger - INFO
....Item[80] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 80, order_id: 78, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a49b0  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,085 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6250)   										 - 2026-12-14 20:56:35,085 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6250)   										 - 2026-12-14 20:56:35,085 - logic_logger - INFO
..Order[78] {AfterFlush Event} id: 78, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357790  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,085 - logic_logger - INFO
..Order[78] {AfterFlush Event} id: 78, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357790  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,086 - logic_logger - INFO
..Order[78] {AfterFlush Event} id: 78, notes: Cancel a Started Order, customer_id: 78, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357790  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,086 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Setting the state directly is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11fbd0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,095 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Setting the state directly is rejected, customer_id: 79, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a19b1e0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,095 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Setting the state directly is rejected, customer_id: 79, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,095 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Setting the state directly is rejected, customer_id: 79, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,095 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fbd0)   										 - 2026-12-14 20:56:35,096 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fbd0)   										 - 2026-12-14 20:56:35,096 - logic_logger - INFO
..Order[79] {AfterFlush Event} id: 79, notes: Setting the state directly is rejected, customer_id: 79, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,096 - logic_logger - INFO
..Order[79] {AfterFlush Event} id: 79, notes: Setting the state directly is rejected, customer_id: 79, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,096 - logic_logger - INFO
..Order[79] {AfterFlush Event} id: 79, notes: Setting the state directly is rejected, customer_id: 79, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b1e0  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,096 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f350) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,099 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 79, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a05e850  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,099 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 79, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a05e850  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,099 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 79, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a05e850  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,100 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 79, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a05e850  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,100 - logic_logger - INFO
....Order[79] {Update - Adjusting order: item_count, amount_total} id: 79, notes: Setting the state directly is rejected, customer_id: 79, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3568f0  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,100 - logic_logger - INFO
......Customer[79] {Update - Adjusting customer: balance} id: 79, name: C1 Setting the state directly is  1797310595090612000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a12ddd0  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,100 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f350)   										 - 2026-12-14 20:56:35,101 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f350)   										 - 2026-12-14 20:56:35,101 - logic_logger - INFO
....Order[79] {AfterFlush Event} id: 79, notes: Setting the state directly is rejected, customer_id: 79, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3568f0  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,101 - logic_logger - INFO
....Order[79] {AfterFlush Event} id: 79, notes: Setting the state directly is rejected, customer_id: 79, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3568f0  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,102 - logic_logger - INFO
....Order[79] {AfterFlush Event} id: 79, notes: Setting the state directly is rejected, customer_id: 79, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3568f0  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,102 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Green quantity counts green Items only (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11fdf0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,114 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a356d00  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,114 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356d00  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,114 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356d00  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,114 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fdf0)   										 - 2026-12-14 20:56:35,115 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fdf0)   										 - 2026-12-14 20:56:35,115 - logic_logger - INFO
..Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356d00  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,115 - logic_logger - INFO
..Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356d00  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,115 - logic_logger - INFO
..Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356d00  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,115 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f7790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,118 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 80, product_id: 12, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a383c50  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,118 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 80, product_id: 12, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a383c50  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,118 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 80, product_id: 12, quantity: 4, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a383c50  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,119 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 80, product_id: 12, quantity: 4, amount: 40.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a383c50  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,119 - logic_logger - INFO
....Order[80] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3560d0  session: 0x10a1f7790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,119 - logic_logger - INFO
......Customer[80] {Update - Adjusting customer: balance} id: 80, name: C1 Green quantity counts green It 1797310595110374000, balance:  [0E-10-->] 40.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a374750  session: 0x10a1f7790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,120 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7790)   										 - 2026-12-14 20:56:35,120 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7790)   										 - 2026-12-14 20:56:35,121 - logic_logger - INFO
....Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3560d0  session: 0x10a1f7790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,121 - logic_logger - INFO
....Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3560d0  session: 0x10a1f7790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,121 - logic_logger - INFO
....Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3560d0  session: 0x10a1f7790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,121 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6cf0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,124 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 80, product_id: 10, quantity: 3, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a382a30  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,124 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 80, product_id: 10, quantity: 3, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a382a30  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,124 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 80, product_id: 10, quantity: 3, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a382a30  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,124 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 80, product_id: 10, quantity: 3, amount: 300.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a382a30  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,124 - logic_logger - INFO
....Order[80] {Update - Adjusting order: item_count, amount_total} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 340.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,125 - logic_logger - INFO
......Customer[80] {Update - Adjusting customer: balance} id: 80, name: C1 Green quantity counts green It 1797310595110374000, balance:  [40.0000000000-->] 340.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a375050  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,125 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6cf0)   										 - 2026-12-14 20:56:35,125 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6cf0)   										 - 2026-12-14 20:56:35,126 - logic_logger - INFO
....Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 340.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,126 - logic_logger - INFO
....Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 340.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,126 - logic_logger - INFO
....Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 340.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,126 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5590) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,133 - logic_logger - INFO
..Item[82] {Update - client} id: 82, order_id: 80, product_id: 12, quantity:  [4-->] 6, amount: 40.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a3a4ff0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,133 - logic_logger - INFO
..Item[82] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 82, order_id: 80, product_id: 12, quantity:  [4-->] 6, amount: 40.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a3a4ff0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,133 - logic_logger - INFO
..Item[82] {Formula amount} id: 82, order_id: 80, product_id: 12, quantity:  [4-->] 6, amount:  [40.0000000000-->] 60.00, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a3a4ff0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,133 - logic_logger - INFO
....Order[80] {Update - Adjusting order: green_quantity, amount_total} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [340.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 2, green_quantity:  [4-->] 6, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,133 - logic_logger - INFO
......Customer[80] {Update - Adjusting customer: balance} id: 80, name: C1 Green quantity counts green It 1797310595110374000, balance:  [340.0000000000-->] 360.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35e350  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,134 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5590)   										 - 2026-12-14 20:56:35,134 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5590)   										 - 2026-12-14 20:56:35,135 - logic_logger - INFO
....Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [340.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 2, green_quantity:  [4-->] 6, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,135 - logic_logger - INFO
....Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [340.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 2, green_quantity:  [4-->] 6, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,135 - logic_logger - INFO
....Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [340.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 2, green_quantity:  [4-->] 6, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357ee0  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,135 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6030) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,140 - logic_logger - INFO
..Item[82] {Delete - client} id: 82, order_id: 80, product_id: 12, quantity: 6, amount: 60.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a3a4870  session: 0x10a1f6030  ins_upd_dlt: dlt, initial: dlt - 2026-12-14 20:56:35,140 - logic_logger - INFO
....Order[80] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity:  [6-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19ba00  session: 0x10a1f6030  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,141 - logic_logger - INFO
......Customer[80] {Update - Adjusting customer: balance} id: 80, name: C1 Green quantity counts green It 1797310595110374000, balance:  [360.0000000000-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a17e4d0  session: 0x10a1f6030  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,141 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6030)   										 - 2026-12-14 20:56:35,142 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6030)   										 - 2026-12-14 20:56:35,142 - logic_logger - INFO
....Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity:  [6-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19ba00  session: 0x10a1f6030  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,142 - logic_logger - INFO
....Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity:  [6-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19ba00  session: 0x10a1f6030  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,142 - logic_logger - INFO
....Order[80] {AfterFlush Event} id: 80, notes: Green quantity counts green Items only, customer_id: 80, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity:  [6-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19ba00  session: 0x10a1f6030  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,142 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Green quantity follows a Product change ✅ (0.02 s)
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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Green quantity follows a Product change (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11f350) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,151 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a19b930  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,151 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,151 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,151 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f350)   										 - 2026-12-14 20:56:35,152 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f350)   										 - 2026-12-14 20:56:35,152 - logic_logger - INFO
..Order[81] {AfterFlush Event} id: 81, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,152 - logic_logger - INFO
..Order[81] {AfterFlush Event} id: 81, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,152 - logic_logger - INFO
..Order[81] {AfterFlush Event} id: 81, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19b930  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,152 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11fbd0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,155 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 81, product_id: 12, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a381270  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,156 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 81, product_id: 12, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a381270  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,156 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 81, product_id: 12, quantity: 4, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a381270  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,156 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 81, product_id: 12, quantity: 4, amount: 40.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a381270  session: 0x10a11fbd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,156 - logic_logger - INFO
....Order[81] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 81, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355570  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,156 - logic_logger - INFO
......Customer[81] {Update - Adjusting customer: balance} id: 81, name: C1 Green quantity follows a Produ 1797310595147146000, balance:  [0E-10-->] 40.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a3762d0  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,157 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fbd0)   										 - 2026-12-14 20:56:35,157 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fbd0)   										 - 2026-12-14 20:56:35,158 - logic_logger - INFO
....Order[81] {AfterFlush Event} id: 81, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355570  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,158 - logic_logger - INFO
....Order[81] {AfterFlush Event} id: 81, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355570  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,158 - logic_logger - INFO
....Order[81] {AfterFlush Event} id: 81, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 40.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 4, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355570  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,158 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11fce0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,162 - logic_logger - INFO
..Item[84] {Update - client} id: 84, order_id: 81, product_id:  [12-->] 10, quantity: 4, amount: 40.0000000000, unit_price: 10.0000000000, green: True, discount_percent: 0.0000  row: 0x10a3834d0  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,162 - logic_logger - INFO
..Item[84] {copy_rules for role: product - green, unit_price} id: 84, order_id: 81, product_id:  [12-->] 10, quantity: 4, amount: 40.0000000000, unit_price:  [10.0000000000-->] 100.0000000000, green:  [True-->] False, discount_percent: 0.0000  row: 0x10a3834d0  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,162 - logic_logger - INFO
..Item[84] {Formula amount} id: 84, order_id: 81, product_id:  [12-->] 10, quantity: 4, amount:  [40.0000000000-->] 400.00, unit_price:  [10.0000000000-->] 100.0000000000, green:  [True-->] False, discount_percent: 0.0000  row: 0x10a3834d0  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,162 - logic_logger - INFO
....Order[81] {Update - Adjusting order: green_quantity, amount_total} id: 81, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity:  [4-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355640  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,162 - logic_logger - INFO
......Customer[81] {Update - Adjusting customer: balance} id: 81, name: C1 Green quantity follows a Produ 1797310595147146000, balance:  [40.0000000000-->] 400.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a12dbd0  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,163 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fce0)   										 - 2026-12-14 20:56:35,163 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fce0)   										 - 2026-12-14 20:56:35,164 - logic_logger - INFO
....Order[81] {AfterFlush Event} id: 81, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity:  [4-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355640  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,164 - logic_logger - INFO
....Order[81] {AfterFlush Event} id: 81, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity:  [4-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355640  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,164 - logic_logger - INFO
....Order[81] {AfterFlush Event} id: 81, notes: Green quantity follows a Product change, customer_id: 81, CreatedOn: None, date_shipped: None, amount_total:  [40.0000000000-->] 400.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity:  [4-->] 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355640  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,164 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Item count follows inserts and deletes (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f7790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,175 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a3560d0  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,175 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3560d0  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,175 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3560d0  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,175 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7790)   										 - 2026-12-14 20:56:35,176 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7790)   										 - 2026-12-14 20:56:35,177 - logic_logger - INFO
..Order[82] {AfterFlush Event} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3560d0  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,177 - logic_logger - INFO
..Order[82] {AfterFlush Event} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3560d0  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,177 - logic_logger - INFO
..Order[82] {AfterFlush Event} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a3560d0  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,177 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5040) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,180 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 82, product_id: 10, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a382ad0  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,180 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 82, product_id: 10, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a382ad0  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,180 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 82, product_id: 10, quantity: 1, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a382ad0  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,180 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 82, product_id: 10, quantity: 1, amount: 100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a382ad0  session: 0x10a1f5040  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,180 - logic_logger - INFO
....Order[82] {Update - Adjusting order: item_count, amount_total} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,180 - logic_logger - INFO
......Customer[82] {Update - Adjusting customer: balance} id: 82, name: C1 Item count follows inserts and 1797310595171626000, balance:  [0E-10-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a23c950  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,181 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5040)   										 - 2026-12-14 20:56:35,181 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5040)   										 - 2026-12-14 20:56:35,182 - logic_logger - INFO
....Order[82] {AfterFlush Event} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,182 - logic_logger - INFO
....Order[82] {AfterFlush Event} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,182 - logic_logger - INFO
....Order[82] {AfterFlush Event} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f5040  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,182 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5f20) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,185 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 82, product_id: 11, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a1236b0  session: 0x10a1f5f20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,185 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 82, product_id: 11, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a1236b0  session: 0x10a1f5f20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,185 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 82, product_id: 11, quantity: 1, amount: None, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x10a1236b0  session: 0x10a1f5f20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,186 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 82, product_id: 11, quantity: 1, amount: 50.00, unit_price: 50.0000000000, green: False, discount_percent: 0  row: 0x10a1236b0  session: 0x10a1f5f20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,186 - logic_logger - INFO
....Order[82] {Update - Adjusting order: item_count, amount_total} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356270  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,186 - logic_logger - INFO
......Customer[82] {Update - Adjusting customer: balance} id: 82, name: C1 Item count follows inserts and 1797310595171626000, balance:  [100.0000000000-->] 150.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1fa850  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,186 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5f20)   										 - 2026-12-14 20:56:35,187 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5f20)   										 - 2026-12-14 20:56:35,187 - logic_logger - INFO
....Order[82] {AfterFlush Event} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356270  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,187 - logic_logger - INFO
....Order[82] {AfterFlush Event} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356270  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,187 - logic_logger - INFO
....Order[82] {AfterFlush Event} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total:  [100.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356270  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,187 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6250) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,192 - logic_logger - INFO
..Item[86] {Delete - client} id: 86, order_id: 82, product_id: 11, quantity: 1, amount: 50.0000000000, unit_price: 50.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a4730  session: 0x10a1f6250  ins_upd_dlt: dlt, initial: dlt - 2026-12-14 20:56:35,193 - logic_logger - INFO
....Order[82] {Update - Adjusting order: item_count, amount_total} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total:  [150.0000000000-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3542c0  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,193 - logic_logger - INFO
......Customer[82] {Update - Adjusting customer: balance} id: 82, name: C1 Item count follows inserts and 1797310595171626000, balance:  [150.0000000000-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x109f4dcd0  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,194 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6250)   										 - 2026-12-14 20:56:35,194 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6250)   										 - 2026-12-14 20:56:35,195 - logic_logger - INFO
....Order[82] {AfterFlush Event} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total:  [150.0000000000-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3542c0  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,195 - logic_logger - INFO
....Order[82] {AfterFlush Event} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total:  [150.0000000000-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3542c0  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,195 - logic_logger - INFO
....Order[82] {AfterFlush Event} id: 82, notes: Item count follows inserts and deletes, customer_id: 82, CreatedOn: None, date_shipped: None, amount_total:  [150.0000000000-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [2-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3542c0  session: 0x10a1f6250  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,195 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. Constraint Order.discount_by_approval  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Order discount set directly is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11f350) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,203 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Order discount set directly is rejected, customer_id: 83, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a356680  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,203 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Order discount set directly is rejected, customer_id: 83, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356680  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,203 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Order discount set directly is rejected, customer_id: 83, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356680  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,204 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f350)   										 - 2026-12-14 20:56:35,204 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f350)   										 - 2026-12-14 20:56:35,205 - logic_logger - INFO
..Order[83] {AfterFlush Event} id: 83, notes: Order discount set directly is rejected, customer_id: 83, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356680  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,205 - logic_logger - INFO
..Order[83] {AfterFlush Event} id: 83, notes: Order discount set directly is rejected, customer_id: 83, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356680  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,205 - logic_logger - INFO
..Order[83] {AfterFlush Event} id: 83, notes: Order discount set directly is rejected, customer_id: 83, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a356680  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,205 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11fdf0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,208 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 83, product_id: 12, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a1236b0  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,208 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 83, product_id: 12, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a1236b0  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,208 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 83, product_id: 12, quantity: 2, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a1236b0  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,209 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 83, product_id: 12, quantity: 2, amount: 20.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a1236b0  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,209 - logic_logger - INFO
....Order[83] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 83, notes: Order discount set directly is rejected, customer_id: 83, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a11fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,209 - logic_logger - INFO
......Customer[83] {Update - Adjusting customer: balance} id: 83, name: C1 Order discount set directly is 1797310595199544000, balance:  [0E-10-->] 20.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a14fe50  session: 0x10a11fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,209 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fdf0)   										 - 2026-12-14 20:56:35,210 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fdf0)   										 - 2026-12-14 20:56:35,210 - logic_logger - INFO
....Order[83] {AfterFlush Event} id: 83, notes: Order discount set directly is rejected, customer_id: 83, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a11fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,211 - logic_logger - INFO
....Order[83] {AfterFlush Event} id: 83, notes: Order discount set directly is rejected, customer_id: 83, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a11fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,211 - logic_logger - INFO
....Order[83] {AfterFlush Event} id: 83, notes: Order discount set directly is rejected, customer_id: 83, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a11fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,211 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,214 - logic_logger - INFO
..Order[83] {Update - client} id: 83, notes: Order discount set directly is rejected, customer_id: 83, CreatedOn: None, date_shipped: None, amount_total: 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent:  [0.0000-->] 10  row: 0x10a357860  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,214 - logic_logger - INFO
..Order[83] {Constraint Failure (Order.discount_by_approval): Order 83: the discount is set only by Approve Discount} id: 83, notes: Order discount set directly is rejected, customer_id: 83, CreatedOn: None, date_shipped: None, amount_total: 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent:  [0.0000-->] 10  row: 0x10a357860  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,215 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Item discount set directly is rejected ✅ (0.02 s)
&emsp;  Scenario: Item discount set directly is rejected  
&emsp;&emsp;    Given a Customer "C1" with credit limit 1000  
&emsp;&emsp;    And an Order "O1" for "C1" with 2 "Green Part"  
&emsp;&emsp;    When Item "O1-1" discount_percent is set directly to 10  
&emsp;&emsp;    Then the change is rejected with "follows its Order"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Item discount set directly is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    15. Constraint Item.item_discount_follows_order  
```
**Logic Log** in Scenario: Item discount set directly is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f7020) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,222 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Item discount set directly is rejected, customer_id: 84, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a355570  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,222 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Item discount set directly is rejected, customer_id: 84, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,222 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Item discount set directly is rejected, customer_id: 84, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,222 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7020)   										 - 2026-12-14 20:56:35,223 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7020)   										 - 2026-12-14 20:56:35,224 - logic_logger - INFO
..Order[84] {AfterFlush Event} id: 84, notes: Item discount set directly is rejected, customer_id: 84, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,224 - logic_logger - INFO
..Order[84] {AfterFlush Event} id: 84, notes: Item discount set directly is rejected, customer_id: 84, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,224 - logic_logger - INFO
..Order[84] {AfterFlush Event} id: 84, notes: Item discount set directly is rejected, customer_id: 84, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f7020  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,224 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f7240) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,227 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 84, product_id: 12, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a382e90  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,227 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 84, product_id: 12, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a382e90  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,227 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 84, product_id: 12, quantity: 2, amount: None, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a382e90  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,227 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 84, product_id: 12, quantity: 2, amount: 20.00, unit_price: 10.0000000000, green: True, discount_percent: 0  row: 0x10a382e90  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,227 - logic_logger - INFO
....Order[84] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 84, notes: Item discount set directly is rejected, customer_id: 84, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356b60  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,227 - logic_logger - INFO
......Customer[84] {Update - Adjusting customer: balance} id: 84, name: C1 Item discount set directly is  1797310595218491000, balance:  [0E-10-->] 20.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a374e50  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,228 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7240)   										 - 2026-12-14 20:56:35,228 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7240)   										 - 2026-12-14 20:56:35,229 - logic_logger - INFO
....Order[84] {AfterFlush Event} id: 84, notes: Item discount set directly is rejected, customer_id: 84, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356b60  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,229 - logic_logger - INFO
....Order[84] {AfterFlush Event} id: 84, notes: Item discount set directly is rejected, customer_id: 84, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356b60  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,229 - logic_logger - INFO
....Order[84] {AfterFlush Event} id: 84, notes: Item discount set directly is rejected, customer_id: 84, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 20.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity:  [0-->] 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356b60  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,229 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f4270) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,233 - logic_logger - INFO
..Item[88] {Update - client} id: 88, order_id: 84, product_id: 12, quantity: 2, amount: 20.0000000000, unit_price: 10.0000000000, green: True, discount_percent:  [0.0000-->] 10  row: 0x10a3a6490  session: 0x10a1f4270  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,233 - logic_logger - INFO
..Item[88] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 88, order_id: 84, product_id: 12, quantity: 2, amount: 20.0000000000, unit_price: 10.0000000000, green: True, discount_percent:  [0.0000-->] 10  row: 0x10a3a6490  session: 0x10a1f4270  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,233 - logic_logger - INFO
..Item[88] {Formula amount} id: 88, order_id: 84, product_id: 12, quantity: 2, amount:  [20.0000000000-->] 18.00, unit_price: 10.0000000000, green: True, discount_percent:  [0.0000-->] 10  row: 0x10a3a6490  session: 0x10a1f4270  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,233 - logic_logger - INFO
....Order[84] {Update - Adjusting order: amount_total} id: 84, notes: Item discount set directly is rejected, customer_id: 84, CreatedOn: None, date_shipped: None, amount_total:  [20.0000000000-->] 18.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 2, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357c70  session: 0x10a1f4270  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,233 - logic_logger - INFO
......Customer[84] {Update - Adjusting customer: balance} id: 84, name: C1 Item discount set directly is  1797310595218491000, balance:  [20.0000000000-->] 18.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1fa2d0  session: 0x10a1f4270  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,233 - logic_logger - INFO
..Item[88] {Constraint Failure (Item.item_discount_follows_order): Item 88: the discount follows its Order (set only by Approve Discount)} id: 88, order_id: 84, product_id: 12, quantity: 2, amount:  [20.0000000000-->] 18.00, unit_price: 10.0000000000, green: True, discount_percent:  [0.0000-->] 10  row: 0x10a3a6490  session: 0x10a1f4270  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,234 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. Constraint Order.date_shipped_by_ship  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: date_shipped set directly is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11f790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,242 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: date_shipped set directly is rejected, customer_id: 85, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a354460  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,242 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: date_shipped set directly is rejected, customer_id: 85, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354460  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,242 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: date_shipped set directly is rejected, customer_id: 85, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354460  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,242 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f790)   										 - 2026-12-14 20:56:35,243 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f790)   										 - 2026-12-14 20:56:35,243 - logic_logger - INFO
..Order[85] {AfterFlush Event} id: 85, notes: date_shipped set directly is rejected, customer_id: 85, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354460  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,243 - logic_logger - INFO
..Order[85] {AfterFlush Event} id: 85, notes: date_shipped set directly is rejected, customer_id: 85, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354460  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,243 - logic_logger - INFO
..Order[85] {AfterFlush Event} id: 85, notes: date_shipped set directly is rejected, customer_id: 85, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354460  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,243 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f350) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,246 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 85, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a123110  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,246 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 85, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a123110  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,247 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 85, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a123110  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,247 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 85, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a123110  session: 0x10a11f350  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,247 - logic_logger - INFO
....Order[85] {Update - Adjusting order: item_count, amount_total} id: 85, notes: date_shipped set directly is rejected, customer_id: 85, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355a50  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,247 - logic_logger - INFO
......Customer[85] {Update - Adjusting customer: balance} id: 85, name: C1 date_shipped set directly is r 1797310595237788000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a0a2ad0  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,248 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f350)   										 - 2026-12-14 20:56:35,248 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f350)   										 - 2026-12-14 20:56:35,249 - logic_logger - INFO
....Order[85] {AfterFlush Event} id: 85, notes: date_shipped set directly is rejected, customer_id: 85, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355a50  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,249 - logic_logger - INFO
....Order[85] {AfterFlush Event} id: 85, notes: date_shipped set directly is rejected, customer_id: 85, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355a50  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,249 - logic_logger - INFO
....Order[85] {AfterFlush Event} id: 85, notes: date_shipped set directly is rejected, customer_id: 85, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355a50  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,249 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11fce0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,252 - logic_logger - INFO
..Order[85] {Update - client} id: 85, notes: date_shipped set directly is rejected, customer_id: 85, CreatedOn: None, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3569c0  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,252 - logic_logger - INFO
....Customer[85] {Update - Adjusting customer: balance} id: 85, name: C1 date_shipped set directly is r 1797310595237788000, balance:  [200.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a161bd0  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,253 - logic_logger - INFO
..Order[85] {Constraint Failure (Order.date_shipped_by_ship): Order 85: date_shipped is set only by Ship} id: 85, notes: date_shipped set directly is rejected, customer_id: 85, CreatedOn: None, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3569c0  session: 0x10a11fce0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,253 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Notes change while Started is accepted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f59d0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,260 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Notes change while Started is accepted, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a357e10  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,261 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Notes change while Started is accepted, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357e10  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,261 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Notes change while Started is accepted, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357e10  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,261 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f59d0)   										 - 2026-12-14 20:56:35,262 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f59d0)   										 - 2026-12-14 20:56:35,262 - logic_logger - INFO
..Order[86] {AfterFlush Event} id: 86, notes: Notes change while Started is accepted, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357e10  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,262 - logic_logger - INFO
..Order[86] {AfterFlush Event} id: 86, notes: Notes change while Started is accepted, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357e10  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,262 - logic_logger - INFO
..Order[86] {AfterFlush Event} id: 86, notes: Notes change while Started is accepted, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357e10  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,262 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f7240) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,265 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 86, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a381310  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,265 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 86, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a381310  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,265 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 86, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a381310  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,266 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 86, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a381310  session: 0x10a1f7240  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,266 - logic_logger - INFO
....Order[86] {Update - Adjusting order: item_count, amount_total} id: 86, notes: Notes change while Started is accepted, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3557e0  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,266 - logic_logger - INFO
......Customer[86] {Update - Adjusting customer: balance} id: 86, name: C1 Notes change while Started is  1797310595256849000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35cd50  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,266 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7240)   										 - 2026-12-14 20:56:35,267 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7240)   										 - 2026-12-14 20:56:35,267 - logic_logger - INFO
....Order[86] {AfterFlush Event} id: 86, notes: Notes change while Started is accepted, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3557e0  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,267 - logic_logger - INFO
....Order[86] {AfterFlush Event} id: 86, notes: Notes change while Started is accepted, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3557e0  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,267 - logic_logger - INFO
....Order[86] {AfterFlush Event} id: 86, notes: Notes change while Started is accepted, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3557e0  session: 0x10a1f7240  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,267 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6360) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,271 - logic_logger - INFO
..Order[86] {Update - client} id: 86, notes:  [Notes change while Started is accepted-->] rush, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3546d0  session: 0x10a1f6360  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,271 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6360)   										 - 2026-12-14 20:56:35,272 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6360)   										 - 2026-12-14 20:56:35,272 - logic_logger - INFO
..Order[86] {AfterFlush Event} id: 86, notes:  [Notes change while Started is accepted-->] rush, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3546d0  session: 0x10a1f6360  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,272 - logic_logger - INFO
..Order[86] {AfterFlush Event} id: 86, notes:  [Notes change while Started is accepted-->] rush, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3546d0  session: 0x10a1f6360  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,272 - logic_logger - INFO
..Order[86] {AfterFlush Event} id: 86, notes:  [Notes change while Started is accepted-->] rush, customer_id: 86, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3546d0  session: 0x10a1f6360  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,272 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Notes change after Submit is rejected ✅ (0.03 s)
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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.order_locked  
  Item  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.unit_price as Copy(product.unit_price)  
    16. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Notes change after Submit is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f48d0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,281 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a355160  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,281 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355160  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,281 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355160  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,281 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f48d0)   										 - 2026-12-14 20:56:35,282 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f48d0)   										 - 2026-12-14 20:56:35,283 - logic_logger - INFO
..Order[87] {AfterFlush Event} id: 87, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355160  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,283 - logic_logger - INFO
..Order[87] {AfterFlush Event} id: 87, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355160  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,283 - logic_logger - INFO
..Order[87] {AfterFlush Event} id: 87, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355160  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,283 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f69c0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,290 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 87, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a33b250  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,290 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 87, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a33b250  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,290 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 87, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a33b250  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,290 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 87, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a33b250  session: 0x10a1f69c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,290 - logic_logger - INFO
....Order[87] {Update - Adjusting order: item_count, amount_total} id: 87, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357d40  session: 0x10a1f69c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,291 - logic_logger - INFO
......Customer[87] {Update - Adjusting customer: balance} id: 87, name: C1 Notes change after Submit is r 1797310595276211000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1f98d0  session: 0x10a1f69c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,291 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f69c0)   										 - 2026-12-14 20:56:35,292 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f69c0)   										 - 2026-12-14 20:56:35,292 - logic_logger - INFO
....Order[87] {AfterFlush Event} id: 87, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357d40  session: 0x10a1f69c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,293 - logic_logger - INFO
....Order[87] {AfterFlush Event} id: 87, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357d40  session: 0x10a1f69c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,293 - logic_logger - INFO
....Order[87] {AfterFlush Event} id: 87, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357d40  session: 0x10a1f69c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,293 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f46b0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,298 - logic_logger - INFO
..Order[87] {Update - client} id: 87, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357520  session: 0x10a1f46b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,298 - logic_logger - INFO
..Order[87] {State fulfillment_status: Started --submit--> Submitted} id: 87, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357520  session: 0x10a1f46b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,299 - logic_logger - INFO
..Order[87] {Formula date_submitted} id: 87, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.299700, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357520  session: 0x10a1f46b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,299 - logic_logger - INFO
....Item[91] {Update - Cascading order.fulfillment_status (,...)} id: 91, order_id: 87, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a33b2f0  session: 0x10a1f46b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,300 - logic_logger - INFO
....Item[91] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 91, order_id: 87, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a33b2f0  session: 0x10a1f46b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,300 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f46b0)   										 - 2026-12-14 20:56:35,300 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f46b0)   										 - 2026-12-14 20:56:35,301 - logic_logger - INFO
..Order[87] {AfterFlush Event} id: 87, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.299700, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357520  session: 0x10a1f46b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,301 - logic_logger - INFO
..Order[87] {AfterFlush Event} id: 87, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.299700, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357520  session: 0x10a1f46b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,301 - logic_logger - INFO
..Order[87] {AfterFlush Event} id: 87, notes: Notes change after Submit is rejected, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.299700, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357520  session: 0x10a1f46b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,301 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11fbd0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,305 - logic_logger - INFO
..Order[87] {Update - client} id: 87, notes:  [Notes change after Submit is rejected-->] rush, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.299700, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356750  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,305 - logic_logger - INFO
..Order[87] {Constraint Failure (Order.order_locked): Order 87 is Submitted: it can be changed only by its actions} id: 87, notes:  [Notes change after Submit is rejected-->] rush, customer_id: 87, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.299700, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a356750  session: 0x10a11fbd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,305 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Item quantity after Submit is rejected ✅ (0.03 s)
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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    16. Constraint Item.item_locked  
```
**Logic Log** in Scenario: Item quantity after Submit is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f48d0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,315 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a355160  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,315 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355160  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,316 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355160  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,316 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f48d0)   										 - 2026-12-14 20:56:35,317 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f48d0)   										 - 2026-12-14 20:56:35,317 - logic_logger - INFO
..Order[88] {AfterFlush Event} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355160  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,318 - logic_logger - INFO
..Order[88] {AfterFlush Event} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355160  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,318 - logic_logger - INFO
..Order[88] {AfterFlush Event} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355160  session: 0x10a1f48d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,318 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5f20) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,321 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 88, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a3839d0  session: 0x10a1f5f20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,321 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 88, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a3839d0  session: 0x10a1f5f20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,322 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 88, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3839d0  session: 0x10a1f5f20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,322 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 88, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3839d0  session: 0x10a1f5f20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,322 - logic_logger - INFO
....Order[88] {Update - Adjusting order: item_count, amount_total} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357110  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,322 - logic_logger - INFO
......Customer[88] {Update - Adjusting customer: balance} id: 88, name: C1 Item quantity after Submit is  1797310595310012000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a0adbd0  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,323 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5f20)   										 - 2026-12-14 20:56:35,323 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5f20)   										 - 2026-12-14 20:56:35,324 - logic_logger - INFO
....Order[88] {AfterFlush Event} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357110  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,324 - logic_logger - INFO
....Order[88] {AfterFlush Event} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357110  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,324 - logic_logger - INFO
....Order[88] {AfterFlush Event} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357110  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,324 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f7020) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,329 - logic_logger - INFO
..Order[88] {Update - client} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355b20  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,329 - logic_logger - INFO
..Order[88] {State fulfillment_status: Started --submit--> Submitted} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355b20  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,330 - logic_logger - INFO
..Order[88] {Formula date_submitted} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.330357, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355b20  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,330 - logic_logger - INFO
....Item[92] {Update - Cascading order.fulfillment_status (,...)} id: 92, order_id: 88, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a123cf0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,330 - logic_logger - INFO
....Item[92] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 92, order_id: 88, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a123cf0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,331 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7020)   										 - 2026-12-14 20:56:35,331 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7020)   										 - 2026-12-14 20:56:35,331 - logic_logger - INFO
..Order[88] {AfterFlush Event} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.330357, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355b20  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,331 - logic_logger - INFO
..Order[88] {AfterFlush Event} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.330357, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355b20  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,331 - logic_logger - INFO
..Order[88] {AfterFlush Event} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.330357, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355b20  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,331 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5590) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,335 - logic_logger - INFO
..Item[92] {Update - client} id: 92, order_id: 88, product_id: 10, quantity:  [2-->] 3, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a123110  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,335 - logic_logger - INFO
..Item[92] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 92, order_id: 88, product_id: 10, quantity:  [2-->] 3, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a123110  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,335 - logic_logger - INFO
..Item[92] {Formula amount} id: 92, order_id: 88, product_id: 10, quantity:  [2-->] 3, amount:  [200.0000000000-->] 300.00, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a123110  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,335 - logic_logger - INFO
....Order[88] {Update - Adjusting order: amount_total} id: 88, notes: Item quantity after Submit is rejected, customer_id: 88, CreatedOn: None, date_shipped: None, amount_total:  [200.0000000000-->] 300.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.330357, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355a50  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,335 - logic_logger - INFO
......Customer[88] {Update - Adjusting customer: balance} id: 88, name: C1 Item quantity after Submit is  1797310595310012000, balance:  [200.0000000000-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a17f450  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,336 - logic_logger - INFO
..Item[92] {Constraint Failure (Item.item_locked): Item 92: its Order is no longer Started, so it can be changed only by the Order's actions} id: 92, order_id: 88, product_id: 10, quantity:  [2-->] 3, amount:  [200.0000000000-->] 300.00, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a123110  session: 0x10a1f5590  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,337 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.order_locked  
  Item  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.unit_price as Copy(product.unit_price)  
    16. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Adding an Item after Submit is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f7790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,346 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a354460  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,346 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354460  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,346 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354460  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,346 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7790)   										 - 2026-12-14 20:56:35,347 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7790)   										 - 2026-12-14 20:56:35,348 - logic_logger - INFO
..Order[89] {AfterFlush Event} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354460  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,348 - logic_logger - INFO
..Order[89] {AfterFlush Event} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354460  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,348 - logic_logger - INFO
..Order[89] {AfterFlush Event} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a354460  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,348 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f4e20) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,352 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 89, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a3a6a30  session: 0x10a1f4e20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,352 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 89, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a3a6a30  session: 0x10a1f4e20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,352 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 89, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3a6a30  session: 0x10a1f4e20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,352 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 89, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3a6a30  session: 0x10a1f4e20  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,352 - logic_logger - INFO
....Order[89] {Update - Adjusting order: item_count, amount_total} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357a00  session: 0x10a1f4e20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,352 - logic_logger - INFO
......Customer[89] {Update - Adjusting customer: balance} id: 89, name: C1 Adding an Item after Submit is 1797310595341563000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a3760d0  session: 0x10a1f4e20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,353 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f4e20)   										 - 2026-12-14 20:56:35,354 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f4e20)   										 - 2026-12-14 20:56:35,354 - logic_logger - INFO
....Order[89] {AfterFlush Event} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357a00  session: 0x10a1f4e20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,354 - logic_logger - INFO
....Order[89] {AfterFlush Event} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357a00  session: 0x10a1f4e20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,354 - logic_logger - INFO
....Order[89] {AfterFlush Event} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357a00  session: 0x10a1f4e20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,354 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6f10) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,359 - logic_logger - INFO
..Order[89] {Update - client} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b790  session: 0x10a1f6f10  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,359 - logic_logger - INFO
..Order[89] {State fulfillment_status: Started --submit--> Submitted} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b790  session: 0x10a1f6f10  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,359 - logic_logger - INFO
..Order[89] {Formula date_submitted} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.359677, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b790  session: 0x10a1f6f10  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,359 - logic_logger - INFO
....Item[93] {Update - Cascading order.fulfillment_status (,...)} id: 93, order_id: 89, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a380b90  session: 0x10a1f6f10  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,360 - logic_logger - INFO
....Item[93] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 93, order_id: 89, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a380b90  session: 0x10a1f6f10  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,360 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6f10)   										 - 2026-12-14 20:56:35,360 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6f10)   										 - 2026-12-14 20:56:35,360 - logic_logger - INFO
..Order[89] {AfterFlush Event} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.359677, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b790  session: 0x10a1f6f10  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,360 - logic_logger - INFO
..Order[89] {AfterFlush Event} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.359677, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b790  session: 0x10a1f6f10  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,360 - logic_logger - INFO
..Order[89] {AfterFlush Event} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.359677, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b790  session: 0x10a1f6f10  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,360 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11fdf0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,363 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 89, product_id: 10, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a3809b0  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,363 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 89, product_id: 10, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a3809b0  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,363 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 89, product_id: 10, quantity: 1, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3809b0  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,363 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 89, product_id: 10, quantity: 1, amount: 100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a3809b0  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,363 - logic_logger - INFO
....Order[89] {Update - Adjusting order: item_count, amount_total} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total:  [200.0000000000-->] 300.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.359677, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3568f0  session: 0x10a11fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,363 - logic_logger - INFO
......Customer[89] {Update - Adjusting customer: balance} id: 89, name: C1 Adding an Item after Submit is 1797310595341563000, balance:  [200.0000000000-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a17e0d0  session: 0x10a11fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,364 - logic_logger - INFO
....Order[89] {Constraint Failure (Order.order_locked): Order 89 is Submitted: it can be changed only by its actions} id: 89, notes: Adding an Item after Submit is rejected, customer_id: 89, CreatedOn: None, date_shipped: None, amount_total:  [200.0000000000-->] 300.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count:  [1-->] 2, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.359677, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3568f0  session: 0x10a11fdf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,364 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.green as Copy(product.green)  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: New Order is Unpaid (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f7790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,374 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: New Order is Unpaid, customer_id: 90, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a357e10  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,374 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: New Order is Unpaid, customer_id: 90, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357e10  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,375 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: New Order is Unpaid, customer_id: 90, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357e10  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,375 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7790)   										 - 2026-12-14 20:56:35,376 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7790)   										 - 2026-12-14 20:56:35,376 - logic_logger - INFO
..Order[90] {AfterFlush Event} id: 90, notes: New Order is Unpaid, customer_id: 90, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357e10  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,376 - logic_logger - INFO
..Order[90] {AfterFlush Event} id: 90, notes: New Order is Unpaid, customer_id: 90, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357e10  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,376 - logic_logger - INFO
..Order[90] {AfterFlush Event} id: 90, notes: New Order is Unpaid, customer_id: 90, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357e10  session: 0x10a1f7790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,376 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6cf0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,379 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 90, product_id: 10, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a382df0  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,379 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 90, product_id: 10, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a382df0  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,379 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 90, product_id: 10, quantity: 1, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a382df0  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,380 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 90, product_id: 10, quantity: 1, amount: 100.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a382df0  session: 0x10a1f6cf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,380 - logic_logger - INFO
....Order[90] {Update - Adjusting order: item_count, amount_total} id: 90, notes: New Order is Unpaid, customer_id: 90, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3553d0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,380 - logic_logger - INFO
......Customer[90] {Update - Adjusting customer: balance} id: 90, name: C1 New Order is Unpaid 1797310595370630000, balance:  [0E-10-->] 100.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a35e050  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,380 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6cf0)   										 - 2026-12-14 20:56:35,381 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6cf0)   										 - 2026-12-14 20:56:35,382 - logic_logger - INFO
....Order[90] {AfterFlush Event} id: 90, notes: New Order is Unpaid, customer_id: 90, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3553d0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,382 - logic_logger - INFO
....Order[90] {AfterFlush Event} id: 90, notes: New Order is Unpaid, customer_id: 90, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3553d0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,382 - logic_logger - INFO
....Order[90] {AfterFlush Event} id: 90, notes: New Order is Unpaid, customer_id: 90, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 100.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3553d0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,382 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.unit_price as Copy(product.unit_price)  
    16. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Invoice a Submitted Order, then pay it (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f59d0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,395 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a357a00  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,395 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357a00  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,395 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357a00  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,395 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f59d0)   										 - 2026-12-14 20:56:35,396 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f59d0)   										 - 2026-12-14 20:56:35,397 - logic_logger - INFO
..Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357a00  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,397 - logic_logger - INFO
..Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357a00  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,397 - logic_logger - INFO
..Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a357a00  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,397 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6be0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,400 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 91, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a380550  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,400 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 91, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a380550  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,400 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 91, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a380550  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,400 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 91, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a380550  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,400 - logic_logger - INFO
....Order[91] {Update - Adjusting order: item_count, amount_total} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355f30  session: 0x10a1f6be0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,400 - logic_logger - INFO
......Customer[91] {Update - Adjusting customer: balance} id: 91, name: C1 Invoice a Submitted Order, the 1797310595387743000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1fa250  session: 0x10a1f6be0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,401 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6be0)   										 - 2026-12-14 20:56:35,401 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6be0)   										 - 2026-12-14 20:56:35,402 - logic_logger - INFO
....Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355f30  session: 0x10a1f6be0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,402 - logic_logger - INFO
....Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355f30  session: 0x10a1f6be0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,402 - logic_logger - INFO
....Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a355f30  session: 0x10a1f6be0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,402 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f7020) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,405 - logic_logger - INFO
..Order[91] {Update - client} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3557e0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,405 - logic_logger - INFO
..Order[91] {State fulfillment_status: Started --submit--> Submitted} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3557e0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,406 - logic_logger - INFO
..Order[91] {Formula date_submitted} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3557e0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,406 - logic_logger - INFO
....Item[95] {Update - Cascading order.fulfillment_status (,...)} id: 95, order_id: 91, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a6e90  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,406 - logic_logger - INFO
....Item[95] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 95, order_id: 91, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a6e90  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,406 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f7020)   										 - 2026-12-14 20:56:35,407 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f7020)   										 - 2026-12-14 20:56:35,407 - logic_logger - INFO
..Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3557e0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,407 - logic_logger - INFO
..Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3557e0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,407 - logic_logger - INFO
..Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3557e0  session: 0x10a1f7020  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,407 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f5f20) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,410 - logic_logger - INFO
..Order[91] {Update - client} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,410 - logic_logger - INFO
..Order[91] {State payment_status: Unpaid --invoice--> Invoiced} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,410 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f5f20)   										 - 2026-12-14 20:56:35,410 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f5f20)   										 - 2026-12-14 20:56:35,411 - logic_logger - INFO
..Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,411 - logic_logger - INFO
..Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,411 - logic_logger - INFO
..Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a1f5f20  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,411 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f48d0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,415 - logic_logger - INFO
..Order[91] {Update - client} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b520  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,415 - logic_logger - INFO
..Order[91] {State payment_status: Invoiced --pay--> Paid} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b520  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,416 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f48d0)   										 - 2026-12-14 20:56:35,416 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f48d0)   										 - 2026-12-14 20:56:35,416 - logic_logger - INFO
..Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b520  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,416 - logic_logger - INFO
..Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b520  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,416 - logic_logger - INFO
..Order[91] {AfterFlush Event} id: 91, notes: Invoice a Submitted Order, then pay it, customer_id: 91, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, item_count: 1, green_quantity: 0, date_submitted: 2026-12-14 20:56:35.406413, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a19b520  session: 0x10a1f48d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,416 - logic_logger - INFO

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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.payment_status (action: payment_action)  
    12. Constraint Order.submitted_before_invoice  
  Item  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.unit_price as Copy(product.unit_price)  
    16. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Invoice before Submit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a11fdf0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,425 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Invoice before Submit is rejected, customer_id: 92, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a19ba00  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,425 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Invoice before Submit is rejected, customer_id: 92, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19ba00  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,425 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Invoice before Submit is rejected, customer_id: 92, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19ba00  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,425 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11fdf0)   										 - 2026-12-14 20:56:35,426 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11fdf0)   										 - 2026-12-14 20:56:35,426 - logic_logger - INFO
..Order[92] {AfterFlush Event} id: 92, notes: Invoice before Submit is rejected, customer_id: 92, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19ba00  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,427 - logic_logger - INFO
..Order[92] {AfterFlush Event} id: 92, notes: Invoice before Submit is rejected, customer_id: 92, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19ba00  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,427 - logic_logger - INFO
..Order[92] {AfterFlush Event} id: 92, notes: Invoice before Submit is rejected, customer_id: 92, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a19ba00  session: 0x10a11fdf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,427 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f790) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,430 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 92, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a1ba5d0  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,430 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 92, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a1ba5d0  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,430 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 92, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a1ba5d0  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,430 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 92, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a1ba5d0  session: 0x10a11f790  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,430 - logic_logger - INFO
....Order[92] {Update - Adjusting order: item_count, amount_total} id: 92, notes: Invoice before Submit is rejected, customer_id: 92, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357860  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,430 - logic_logger - INFO
......Customer[92] {Update - Adjusting customer: balance} id: 92, name: C1 Invoice before Submit is rejec 1797310595421553000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a33fd50  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,431 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a11f790)   										 - 2026-12-14 20:56:35,431 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a11f790)   										 - 2026-12-14 20:56:35,432 - logic_logger - INFO
....Order[92] {AfterFlush Event} id: 92, notes: Invoice before Submit is rejected, customer_id: 92, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357860  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,432 - logic_logger - INFO
....Order[92] {AfterFlush Event} id: 92, notes: Invoice before Submit is rejected, customer_id: 92, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357860  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,432 - logic_logger - INFO
....Order[92] {AfterFlush Event} id: 92, notes: Invoice before Submit is rejected, customer_id: 92, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357860  session: 0x10a11f790  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,432 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a11f350) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,435 - logic_logger - INFO
..Order[92] {Update - client} id: 92, notes: Invoice before Submit is rejected, customer_id: 92, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,435 - logic_logger - INFO
..Order[92] {State payment_status: Unpaid --invoice--> Invoiced} id: 92, notes: Invoice before Submit is rejected, customer_id: 92, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,436 - logic_logger - INFO
..Order[92] {Constraint Failure (Order.submitted_before_invoice): Order 92 must be Submitted before it is invoiced (it is Started)} id: 92, notes: Invoice before Submit is rejected, customer_id: 92, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status:  [Unpaid-->] Invoiced, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a354460  session: 0x10a11f350  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,436 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Pay before Invoice is rejected ✅ (0.02 s)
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
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): submitting = lambda row: row.fulfillment_action = [...]  
    3. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    4. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.date_shipped as Formula (set on when_condition) (5): shipping = lambda row: row.fulfillment_status ==  [...]  
    7. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products)  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.green as Copy(product.green)  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.unit_price as Copy(product.unit_price)  
    15. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
```
**Logic Log** in Scenario: Pay before Invoice is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a1f6be0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,445 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, item_count: None, green_quantity: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None  row: 0x10a355570  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,445 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity discount_percent } id: None, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,445 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,445 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6be0)   										 - 2026-12-14 20:56:35,446 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6be0)   										 - 2026-12-14 20:56:35,446 - logic_logger - INFO
..Order[93] {AfterFlush Event} id: 93, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,446 - logic_logger - INFO
..Order[93] {AfterFlush Event} id: 93, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,446 - logic_logger - INFO
..Order[93] {AfterFlush Event} id: 93, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, item_count: 0, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0  row: 0x10a355570  session: 0x10a1f6be0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,446 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f59d0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,449 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 93, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10a382990  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,449 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 93, product_id: 10, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10a382990  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,449 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 93, product_id: 10, quantity: 2, amount: None, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a382990  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,450 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 93, product_id: 10, quantity: 2, amount: 200.00, unit_price: 100.0000000000, green: False, discount_percent: 0  row: 0x10a382990  session: 0x10a1f59d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 20:56:35,450 - logic_logger - INFO
....Order[93] {Update - Adjusting order: item_count, amount_total} id: 93, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f59d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,450 - logic_logger - INFO
......Customer[93] {Update - Adjusting customer: balance} id: 93, name: C1 Pay before Invoice is rejected 1797310595441255000, balance:  [0E-10-->] 200.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a1fa4d0  session: 0x10a1f59d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,450 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f59d0)   										 - 2026-12-14 20:56:35,451 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f59d0)   										 - 2026-12-14 20:56:35,451 - logic_logger - INFO
....Order[93] {AfterFlush Event} id: 93, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f59d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,451 - logic_logger - INFO
....Order[93] {AfterFlush Event} id: 93, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f59d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,451 - logic_logger - INFO
....Order[93] {AfterFlush Event} id: 93, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count:  [0-->] 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a357930  session: 0x10a1f59d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,451 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a1f6cf0) (sqlalchemy before_flush)			 - 2026-12-14 20:56:35,455 - logic_logger - INFO
..Order[93] {Update - client} id: 93, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status: Started, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3546d0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,455 - logic_logger - INFO
..Order[93] {State fulfillment_status: Started --submit--> Submitted} id: 93, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3546d0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,455 - logic_logger - INFO
..Order[93] {Formula date_submitted} id: 93, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.455946, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3546d0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,455 - logic_logger - INFO
....Item[97] {Update - Cascading order.fulfillment_status (,...)} id: 97, order_id: 93, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a6e90  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,456 - logic_logger - INFO
....Item[97] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 97, order_id: 93, product_id: 10, quantity: 2, amount: 200.0000000000, unit_price: 100.0000000000, green: False, discount_percent: 0.0000  row: 0x10a3a6e90  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,456 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a1f6cf0)   										 - 2026-12-14 20:56:35,456 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a1f6cf0)   										 - 2026-12-14 20:56:35,456 - logic_logger - INFO
..Order[93] {AfterFlush Event} id: 93, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.455946, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3546d0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,456 - logic_logger - INFO
..Order[93] {AfterFlush Event} id: 93, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.455946, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3546d0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,456 - logic_logger - INFO
..Order[93] {AfterFlush Event} id: 93, notes: Pay before Invoice is rejected, customer_id: 93, CreatedOn: None, date_shipped: None, amount_total: 200.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, item_count: 1, green_quantity: 0, date_submitted:  [None-->] 2026-12-14 20:56:35.455946, approved_by: None, date_approved: None, discount_percent: 0.0000  row: 0x10a3546d0  session: 0x10a1f6cf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 20:56:35,456 - logic_logger - INFO

```
</details>

&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/basic_demo_states/test/api_logic_server_behave/behave_run.py completed at December 14, 2026 20:56:35  
Behave run time: 1.319 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | December 15, 2026 09:44 |
| Generator | `requirements_traceability_report.py` 2.41 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 41a5610aa4f5) |
| Tests last ran | December 14, 2026 20:56 |
| Project | basic_demo_states |
| Source commit | d0273b60 (uncommitted changes) |
| Project created | December 14, 2026 20:36:44 |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

