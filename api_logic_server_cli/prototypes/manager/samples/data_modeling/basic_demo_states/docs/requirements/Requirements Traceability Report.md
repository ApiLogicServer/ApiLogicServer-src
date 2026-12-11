# Requirements Traceability Report

This report shows requirements, the rules created from them, and the tests created from those rules.

This project began as natural-language requirements, fleshed out by AI into a running system of business rules that are *executable documentation*. This report is how you govern the result.

A governable system is one you can **read**, **trust**, and **maintain**: each requirement is listed beside the rules that implement it (*read*); the tests and logic logs show those rules running (*trust*); re-run it after any change and it flags the gaps — an untested requirement, an untraced rule, a channel no test checks (*maintain*).

It is generated from the project's own files, nothing written by hand, so it is as current as the last run and covers the whole project, not a sample. Open **Background** (below the summary) for what the terms mean, how to read the report, and what it can and can't tell you.


**Project:** basic_demo_states &nbsp;|&nbsp; **Generated:** December 10, 2026 16:32 &nbsp;|&nbsp; **Rules:** 22 &nbsp;|&nbsp; **Test scenarios:** 33 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.25

**Last test run:** December 10, 2026 16:32, took 1.2 s (0m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance

**✅ 4 requirement(s), all implemented; 4 tested; 33 of 33 scenarios passed; last run 0m ago.**

| | |
|---|---|
| Requirements | 4 (4 implemented) |
| Tested | 4 of 4 |
| Last test run | ✅ 33 passed, 0 failed (December 10, 2026 16:32, 0m ago); took 1.2 s |
| Rules | 22 (16 declarative, 1 Python functions, 5 Python events) |
| Rules shown running in a test log | 18 of 22 |
| Security | enabled (Keycloak provider); 10 role(s), 0 row-level grant(s) |
| Messages and APIs | 0 Kafka topic(s) in, 1 out; 0 HTTP endpoint(s) |
| Kafka | simulated, no broker: messages are tested through /consume_debug; live delivery not verified |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._

**About this project** _(from [readme.md](../../readme.md))_

Many documents are edited for a while, then something makes them count: submit, approve, ship. This sample shows that
pattern with an Order, in two independent states:

- **Fulfillment:** Started → (Discount Review) → Submitted → Shipped, or Cancelled.
- **Payment:** Unpaid → Invoiced → Paid.

The user does not set a state. They press an **action** button, and the rules decide the next state.

<details markdown>
<summary>Background: what this report is, and how to read it</summary>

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
| Use cases | 2: Order To Cash, Place Order |
| Implementation not traced to a requirement | `security/declare_security.py` |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 33 passed, 0 failed; took 1.2 s |
| Scenarios with a logic log | 31 of 33 |
| Rules seen in at least one scenario's log | 18 of 22 (4 not counted: the engine's log does not name `Order.after_flush_row_event → kafka_producer.send_row_to_kafka()`, `Rule.state(column=Order.fulfillment_status, action="fulfillment_action", transitions=FulfillmentTransition, conditions={"green": lambda row,`, `Rule.state(column=Order.payment_status, action="payment_action", transitions=PaymentTransition)`, `all classes.early_row_event → handle_all()`, so it cannot be matched) |

_Test results are as current as the last run (see the header). A gap is any requirement with no implementation or no test._

<details markdown>
<summary>How to read this table</summary>

Test results are read from `logs/behave.log`, so they are only as current as that run. Not recorded here: which version of a requirement the code was built against, and which clause of a requirement a given rule serves.

</details>



&nbsp;

### Traceability matrix

| Process | Use case | Requirement | Implemented by | Rules | Tests |
|---|---|---|---|---|---|
| Order To Cash | Place Order | Check Credit | [logic/logic_discovery/order_to_cash/place_order/check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) | 5 | ✅ 9 scenario(s): 9 passed |
| - | Order To Cash | App Integration | [logic/logic_discovery/order_to_cash/app_integration.py](../../logic/logic_discovery/order_to_cash/app_integration.py) | 1 | ✅ 2 scenario(s): 2 passed |
| - | Order To Cash | order_fulfillment | [logic/logic_discovery/order_to_cash/order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) | 13 | ✅ 19 scenario(s): 19 passed |
| - | Order To Cash | order_payment | [logic/logic_discovery/order_to_cash/order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py) | 2 | ✅ 3 scenario(s): 3 passed |


&nbsp;

### Rule coverage by tests

| Rule | Requirement | Seen in |
|---|---|---|
| `Order.after_flush_row_event → kafka_producer.send_row_to_kafka()` | App Integration | n/a - cannot be matched to the engine's log |
| `Rule.state(column=Order.fulfillment_status, action="fulfillment_action", transitions=FulfillmentTransition, conditions={"green": lambda row,` | order_fulfillment | n/a - cannot be matched to the engine's log |
| `Item.is_green = copy of Product.is_green` | order_fulfillment | 28: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +25 more |
| `Order.green_quantity = sum(Item.quantity) where is_green == True` | order_fulfillment | 28: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +25 more |
| `Order.item_count = count(Item)` | order_fulfillment | 28: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +25 more |
| `Order: item_count > 0` | order_fulfillment | 5: Submit needs at least one item; Only a manager may approve the discount; Shipping before payment is rejected; +2 more |
| `Order.early_row_event → _record_submit()` | order_fulfillment | 14: Shipped order is published to Kafka; Shipping an order removes it from the balance; Submit needs at least one item; +11 more |
| `Order: _current_user_is_manager()` | order_fulfillment | 5: Submit needs at least one item; Only a manager may approve the discount; Shipping before payment is rejected; +2 more |
| `Order.early_row_event → _approve_discount()` | order_fulfillment | 2: Only a manager may approve the discount; Approving the discount reduces green items by 10% |
| `Item.discount_percent = _item_discount_percent()` | order_fulfillment | 28: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +25 more |
| `Order: payment_status == 'Paid'` | order_fulfillment | 5: Submit needs at least one item; Only a manager may approve the discount; Shipping before payment is rejected; +2 more |
| `Order.early_row_event → _set_date_shipped()` | order_fulfillment | 5: Shipped order is published to Kafka; Shipping an order removes it from the balance; Shipping before payment is rejected; +2 more |
| `Order: logic_row.is_inserted() or logic_row.old_row.fulfillment_status == 'Started' or fulfillment_action is not None or not logic_row.are_attributes_changed([Order.notes, Order.customer_id, Order.item_count, Order.date_shipped, Order.discount_approved, Order.approved_by, Order.approved_on, Order.submitted_on])` | order_fulfillment | 5: Submit needs at least one item; Only a manager may approve the discount; Shipping before payment is rejected; +2 more |
| `Item: logic_row.is_inserted() or order.fulfillment_status == 'Started' or not logic_row.are_attributes_changed([Item.quantity, Item.product_id])` | order_fulfillment | 1: Submitted order cannot be changed |
| `Rule.state(column=Order.payment_status, action="payment_action", transitions=PaymentTransition)` | order_payment | n/a - cannot be matched to the engine's log |
| `Order: fulfillment_status == 'Submitted'` | order_payment | 5: Submit needs at least one item; Only a manager may approve the discount; Shipping before payment is rejected; +2 more |
| `Customer: balance <= credit_limit` | Check Credit | 1: Order over credit is rejected |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None and fulfillment_status != 'Cancelled'` | Check Credit | 31: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +28 more |
| `Order.amount_total = sum(Item.amount)` | Check Credit | 28: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +25 more |
| `Item.amount = D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100` | Check Credit | 28: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +25 more |
| `Item.unit_price = copy of Product.unit_price` | Check Credit | 28: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +25 more |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |

_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**22 rules** in 5 files: 16 declarative (sum, count, copy, formula and constraint expressions), 1 backed by a Python function, 5 events (Python).

_Declarative rules are read straight from their declarations. Functions and events are Python code, so for those the report shows the docstring — it does not analyze the code._

Each requirement is followed by the rules and handlers in the files that implement it. Logic diagrams are shown (click to expand) where they exist.


<details markdown>
<summary>Logic diagram: all rules</summary>

![logic diagram: all rules](logic_diagrams/logic_diagram.svg)

</details>

<details markdown>
<summary>How to create or refresh the logic diagrams</summary>

Needs Graphviz (`brew install graphviz`). Tell your AI assistant:

```
create logic diagram for each requirement
```

or run this from the Manager root (`genai-logic`):

```
python system/ApiLogicServer-Internal-Dev/logic_diagram_gv.py basic_demo_states --each
```

Each diagram is saved under `docs/requirements/<name>/logic_diagrams/`. Then regenerate this report (`python requirements_traceability_report.py run`, from `test/api_logic_server_behave`).

</details>

&nbsp;


#### Check Credit

Process: Order To Cash

Use case: Place Order

Tests: ✅ 9 scenario(s): 9 passed

```
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the unshipped, not Cancelled, Order amount_total
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price
    5. The Item unit_price is copied from the Product unit_price
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Customer: balance <= credit_limit` | constraint | declarative | Error: balance ({row.balance}) exceeds credit ({row.credit_limit}) | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None and fulfillment_status != 'Cancelled'` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Order.amount_total = sum(Item.amount)` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Item.amount = D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100` | formula | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Item.unit_price = copy of Product.unit_price` | copy | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |

<details markdown>
<summary>Logic diagram: check_credit</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: check_credit](check_credit/logic_diagrams/logic_diagram_check_credit.svg)

</td>
<td width="35%">

**Rules**

1. `unit_price = copy(unit_price)`<br>
2. `amount = D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100`<br>
3. `amount_total = sum(amount)`<br>
4. `balance = sum(amount_total where date_shipped, fulfillment_status)`<br>
5. constraint: `Customer`<br>
1. The Customer's balance is less than the credit limit<br>
2. The Customer's balance is the sum of the unshipped, not Cancelled, Order amount_total<br>
3. The Order's amount_total is the sum of the Item amount<br>
4. The Item amount is the quantity * unit_price<br>
5. The Item unit_price is copied from the Product unit_price

</td>
</tr></table>

</details>

#### App Integration

Use case: Order To Cash

Tests: ✅ 2 scenario(s): 2 passed

```
    1. Publish the Order to Kafka topic 'order_shipping' when it is Shipped.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Order.after_flush_row_event → kafka_producer.send_row_to_kafka()` | after_flush_row_event | event (Python) | (no docstring) | [app_integration.py](../../logic/logic_discovery/order_to_cash/app_integration.py) |

<details markdown>
<summary>Logic diagram: app_integration</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: app_integration](app_integration/logic_diagrams/logic_diagram_app_integration.svg)

</td>
<td width="35%">

**Rules**

1. `Order` → `send_row_to_kafka` (after_flush)<br>
1. Publish the Order to Kafka topic 'order_shipping' when it is Shipped.

</td>
</tr></table>

</details>

#### order_fulfillment

Use case: Order To Cash

Tests: ✅ 19 scenario(s): 19 passed

```
Order Fulfillment: an Order moves through fulfillment states, by actions (buttons on the Order form)
    1. A new Order is Started.
    2. Submit: a Started Order goes to Discount Review if it has more than 10 units of green Products, otherwise to Submitted.
       The Order must have at least one Item. Record when it was submitted.
    3. Approve Discount: a Discount Review Order goes to Submitted, and its green Items get a 10% discount.
       Only a manager may approve. Record who approved it (the user name) and when.
    4. Reject Discount: a Discount Review Order goes to Submitted, at full price. Only a manager may reject.
    5. Ship: a Submitted Order goes to Shipped, and sets date_shipped. It must be Paid first.
    6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.
    7. Once Submitted, the Order and its Items cannot be changed, except by these actions.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Rule.state(column=Order.fulfillment_status, action="fulfillment_action", transitions=FulfillmentTransition, conditions={"green": lambda row,` | state | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item.is_green = copy of Product.is_green` | copy | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.green_quantity = sum(Item.quantity) where is_green == True` | sum | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.item_count = count(Item)` | count | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: item_count > 0` | constraint | declarative | Error: Order {row.id} must have at least one Item to be submitted | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.early_row_event → _record_submit()` | early_row_event | event (Python) | Order event: on Submit, records when the Order was submitted (submitted_on). | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: _current_user_is_manager()` | constraint | declarative | Error: Only a manager may approve or reject a discount | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.early_row_event → _approve_discount()` | early_row_event | event (Python) | Order event: on Approve Discount, marks the discount approved (green Items' discount_percent re-derives) and records who approved it, and when. | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item.discount_percent = _item_discount_percent()` | formula | Python function | Derive discount_percent: the SysConfig green discount for a green Item of an Order whose discount was approved, else 0. | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: payment_status == 'Paid'` | constraint | declarative | Error: Order {row.id} must be Paid before it is Shipped (it is {row.payment_status}) | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.early_row_event → _set_date_shipped()` | early_row_event | event (Python) | Order event: on Ship (entering Shipped), sets date_shipped to today. | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: logic_row.is_inserted() or logic_row.old_row.fulfillment_status == 'Started' or fulfillment_action is not None or not logic_row.are_attributes_changed([Order.notes, Order.customer_id, Order.item_count, Order.date_shipped, Order.discount_approved, Order.approved_by, Order.approved_on, Order.submitted_on])` | constraint | declarative | Error: Order {row.id} is {row.fulfillment_status}: it can be changed only by its actions | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item: logic_row.is_inserted() or order.fulfillment_status == 'Started' or not logic_row.are_attributes_changed([Item.quantity, Item.product_id])` | constraint | declarative | Error: Item {row.id}: its Order is no longer Started, and can be changed only by its actions | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |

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
    s2 --> s3 : ship [payment_status Paid]
    s0 --> s4 : cancel
    s1 --> s4 : cancel
    s2 --> s4 : cancel
    s3 --> [*]
    s4 --> [*]
```

<details markdown>
<summary>Logic diagram: order_fulfillment</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: order_fulfillment](order_fulfillment/logic_diagrams/logic_diagram_order_fulfillment.svg)

</td>
<td width="35%">

**Rules**

1. `is_green = copy(is_green)`<br>
2. `discount_percent = _item_discount_percent(row)` — Derive discount_percent: the SysConfig green discount for a green Item of an Order whose discount was approved, else 0.<br>
3. `fulfillment_status = state(fulfillment_action, FulfillmentTransition) [green]`<br>
4. `green_quantity = sum(quantity where is_green)`<br>
5. `item_count = count(Item)`<br>
6. constraint: `Order`<br>
7. constraint: `Item`<br>
8. `Order` → `_record_submit` (early) — Order event: on Submit, records when the Order was submitted (submitted_on).<br>
9. `Order` → `_approve_discount` (early) — Order event: on Approve Discount, marks the discount approved (green Items' discount_percent re-derives)<br>
10. `Order` → `_set_date_shipped` (early) — Order event: on Ship (entering Shipped), sets date_shipped to today.<br>
1. A new Order is Started.<br>
2. Submit: a Started Order goes to Discount Review if it has more than 10 units of green Products, otherwise to Submitted.<br>
3. Approve Discount: a Discount Review Order goes to Submitted, and its green Items get a 10% discount.<br>
4. Reject Discount: a Discount Review Order goes to Submitted, at full price. Only a manager may reject.<br>
5. Ship: a Submitted Order goes to Shipped, and sets date_shipped. It must be Paid first.<br>
6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.<br>
7. Once Submitted, the Order and its Items cannot be changed, except by these actions.

</td>
</tr></table>

</details>

#### order_payment

Use case: Order To Cash

Tests: ✅ 3 scenario(s): 3 passed

```
Order Payment: an Order moves through payment states, by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced. It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Rule.state(column=Order.payment_status, action="payment_action", transitions=PaymentTransition)` | state | declarative |  | [order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py) |
| `Order: fulfillment_status == 'Submitted'` | constraint | declarative | Error: Order {row.id} must be Submitted before it is Invoiced (it is {row.fulfillment_status}) | [order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py) |

**States: Order.payment_status** (from [logic/logic_discovery/order_to_cash/order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py)). Declared by `Rule.state`, 3 transitions.

```mermaid
stateDiagram-v2
    state "Unpaid" as s0
    state "Invoiced" as s1
    state "Paid" as s2
    [*] --> s0
    s0 --> s1 : invoice [fulfillment_status Submitted]
    s1 --> s2 : pay
    s2 --> [*]
```

<details markdown>
<summary>Logic diagram: order_payment</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: order_payment](order_payment/logic_diagrams/logic_diagram_order_payment.svg)

</td>
<td width="35%">

**Rules**

1. `payment_status = state(payment_action, PaymentTransition)`<br>
2. constraint: `Order`<br>
1. A new Order is Unpaid.<br>
2. Invoice: an Unpaid Order goes to Invoiced. It must be Submitted (fulfillment) first.<br>
3. Pay: an Invoiced Order goes to Paid.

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

| Table | Column | Rule | Definition |
|---|---|---|---|
| Item | is_green | copy | `Item.is_green = copy of Product.is_green` |
| Order | green_quantity | sum | `Order.green_quantity = sum(Item.quantity) where is_green == True` |
| Order | item_count | count | `Order.item_count = count(Item)` |
| Item | discount_percent | formula | `Item.discount_percent = _item_discount_percent()` |
| Customer | balance | sum | `Customer.balance = sum(Order.amount_total) where date_shipped is None and fulfillment_status != 'Cancelled'` |
| Order | amount_total | sum | `Order.amount_total = sum(Item.amount)` |
| Item | amount | formula | `Item.amount = D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100` |
| Item | unit_price | copy | `Item.unit_price = copy of Product.unit_price` |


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
| ⬅ out | Kafka | `order_shipping` | ⚠ message checked in the log, not on the topic | Order.after_flush_row_event → kafka_producer.send_row_to_kafka() - (no docstring) |  |  | App Integration |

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

**✅ 33 scenario(s): 33 passed, 0 failed; took 1.2 s** (from the last run, `logs/behave.log`).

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
- App Integration
- Check Credit
- order_fulfillment
- order_payment

```

_Tests with other names still run and appear below; they just aren't linked to a requirement._

**2. You can also define tests manually.** Add a `<name>.feature` file (Gherkin) under `test/api_logic_server_behave/features/` and its steps under `features/steps/`. The steps call the running API, so tests exercise the same rules as any client. See `docs/training/testing.md` for the patterns that keep tests repeatable.

**Or run them yourself** (server running, from `test/api_logic_server_behave`):

```

python behave_run.py --outfile=logs/behave.log
python requirements_traceability_report.py run

```

</details>

&nbsp;
&nbsp;

### Feature: App Integration  

&nbsp;
&nbsp;

#### Scenario: Shipped order is published to Kafka ✅ (0.07 s)
&emsp;  Scenario: Shipped order is published to Kafka  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    When the order is submitted, invoiced, paid and shipped  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the logic log contains "Sending Order to Kafka topic 'order_shipping'"  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipped order is published to Kafka
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. RowEvent Order._record_submit() name: record_submit  
    9. RowEvent Order._set_date_shipped() name: set_date_shipped  
  Item  
    10. Derive Item.discount_percent as Formula (1): <function>  
    11. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Shipped order is published to Kafka (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bd07790) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,173 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdaec30  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,173 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaec30  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,173 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaec30  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,173 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07790)   										 - 2026-12-10 16:32:02,174 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07790)   										 - 2026-12-10 16:32:02,175 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaec30  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,175 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaec30  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,175 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaec30  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,175 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07bd0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,182 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 8, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bd50e10  session: 0x10bd07bd0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,182 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 8, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bd50e10  session: 0x10bd07bd0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,183 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 8, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bd50e10  session: 0x10bd07bd0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,183 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 8, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bd50e10  session: 0x10bd07bd0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,183 - logic_logger - INFO
....Order[8] {Update - Adjusting order: item_count, amount_total} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,183 - logic_logger - INFO
......Customer[6] {Update - Adjusting customer: balance} id: 6, name: Test 1796949122138506000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10befbb50  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,184 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07bd0)   										 - 2026-12-10 16:32:02,184 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07bd0)   										 - 2026-12-10 16:32:02,185 - logic_logger - INFO
....Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,185 - logic_logger - INFO
....Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,185 - logic_logger - INFO
....Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,185 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07570) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,189 - logic_logger - INFO
..Order[8] {Update - client} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae000  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,189 - logic_logger - INFO
..Order[8] {State fulfillment_status: Started --submit--> Submitted} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae000  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,189 - logic_logger - INFO
....Item[8] {Update - Cascading order.fulfillment_status (,...)} id: 8, order_id: 8, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf380f0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,190 - logic_logger - INFO
....Item[8] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 8, order_id: 8, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf380f0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,190 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07570)   										 - 2026-12-10 16:32:02,190 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07570)   										 - 2026-12-10 16:32:02,190 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae000  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,190 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae000  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,190 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae000  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,190 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07130) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,193 - logic_logger - INFO
..Order[8] {Update - client} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdace20  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,193 - logic_logger - INFO
..Order[8] {State payment_status: Unpaid --invoice--> Invoiced} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdace20  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,194 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07130)   										 - 2026-12-10 16:32:02,194 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07130)   										 - 2026-12-10 16:32:02,194 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdace20  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,195 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdace20  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,195 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdace20  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,195 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07570) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,197 - logic_logger - INFO
..Order[8] {Update - client} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,197 - logic_logger - INFO
..Order[8] {State payment_status: Invoiced --pay--> Paid} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,198 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07570)   										 - 2026-12-10 16:32:02,198 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07570)   										 - 2026-12-10 16:32:02,198 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,198 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,198 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,198 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07bd0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,201 - logic_logger - INFO
..Order[8] {Update - client} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae000  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,201 - logic_logger - INFO
..Order[8] {State fulfillment_status: Submitted --ship--> Shipped} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae000  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,201 - logic_logger - INFO
....Customer[6] {Update - Adjusting customer: balance} id: 6, name: Test 1796949122138506000, balance:  [150.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10befa450  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,202 - logic_logger - INFO
....Item[8] {Update - Cascading order.fulfillment_status (,...)} id: 8, order_id: 8, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bd50e10  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,202 - logic_logger - INFO
....Item[8] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 8, order_id: 8, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bd50e10  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,202 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07bd0)   										 - 2026-12-10 16:32:02,202 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07bd0)   										 - 2026-12-10 16:32:02,203 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae000  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,203 - logic_logger - INFO
..Order[8] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae000  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,203 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae000  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,203 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.189858, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae000  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,203 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Unshipped order change is not published ✅ (0.02 s)
&emsp;  Scenario: Unshipped order change is not published  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    When the order notes are changed  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the logic log does not contain "Sending Order to Kafka topic"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Unshipped order change is not published
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    8. Derive Item.discount_percent as Formula (1): <function>  
    9. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
    11. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Unshipped order change is not published (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3c270) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,210 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdadf30  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,211 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,211 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,211 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,212 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,212 - logic_logger - INFO
..Order[9] {AfterFlush Event} id: 9, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,212 - logic_logger - INFO
..Order[9] {AfterFlush Event} id: 9, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,212 - logic_logger - INFO
..Order[9] {AfterFlush Event} id: 9, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,212 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c490) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,215 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 9, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bef6cb0  session: 0x10bf3c490  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,215 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 9, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bef6cb0  session: 0x10bf3c490  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,215 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 9, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef6cb0  session: 0x10bf3c490  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,216 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 9, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef6cb0  session: 0x10bf3c490  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,216 - logic_logger - INFO
....Order[9] {Update - Adjusting order: item_count, amount_total} id: 9, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,216 - logic_logger - INFO
......Customer[7] {Update - Adjusting customer: balance} id: 7, name: Test 1796949122206624000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bdeb6d0  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,216 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c490)   										 - 2026-12-10 16:32:02,217 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c490)   										 - 2026-12-10 16:32:02,217 - logic_logger - INFO
....Order[9] {AfterFlush Event} id: 9, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,217 - logic_logger - INFO
....Order[9] {AfterFlush Event} id: 9, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,217 - logic_logger - INFO
....Order[9] {AfterFlush Event} id: 9, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,217 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c5a0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,221 - logic_logger - INFO
..Order[9] {Update - client} id: 9, notes:  [test-->] changed 1796949122219898000, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadb20  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,221 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c5a0)   										 - 2026-12-10 16:32:02,222 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c5a0)   										 - 2026-12-10 16:32:02,222 - logic_logger - INFO
..Order[9] {AfterFlush Event} id: 9, notes:  [test-->] changed 1796949122219898000, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadb20  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,222 - logic_logger - INFO
..Order[9] {AfterFlush Event} id: 9, notes:  [test-->] changed 1796949122219898000, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadb20  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,222 - logic_logger - INFO
..Order[9] {AfterFlush Event} id: 9, notes:  [test-->] changed 1796949122219898000, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadb20  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,222 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Check Credit  

&nbsp;
&nbsp;

#### Scenario: Order within credit is accepted ✅ (0.02 s)
&emsp;  Scenario: Order within credit is accepted  
&emsp;&emsp;    Given a new customer with credit limit 1000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    When the order has 2 Gadget  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Gadget item unit_price is 150  
&emsp;&emsp;    And the Gadget item amount is 300  
&emsp;&emsp;    And the order amount_total is 300  
&emsp;&emsp;    And the customer balance is 300  
&emsp;&emsp;    And the logic log contains "Customer.balance"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order within credit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    8. Derive Item.discount_percent as Formula (1): <function>  
    9. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
    11. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Order within credit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bd07790) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,231 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdaea90  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,231 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaea90  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,231 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaea90  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,231 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07790)   										 - 2026-12-10 16:32:02,232 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07790)   										 - 2026-12-10 16:32:02,232 - logic_logger - INFO
..Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaea90  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,232 - logic_logger - INFO
..Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaea90  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,232 - logic_logger - INFO
..Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaea90  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,232 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07680) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,236 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 10, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bdc9130  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,236 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 10, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bdc9130  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,236 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 10, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bdc9130  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,236 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 10, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bdc9130  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,236 - logic_logger - INFO
....Order[10] {Update - Adjusting order: item_count, amount_total} id: 10, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bd07680  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,236 - logic_logger - INFO
......Customer[8] {Update - Adjusting customer: balance} id: 8, name: Test 1796949122226808000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bdea7d0  session: 0x10bd07680  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,237 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07680)   										 - 2026-12-10 16:32:02,237 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07680)   										 - 2026-12-10 16:32:02,238 - logic_logger - INFO
....Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bd07680  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,238 - logic_logger - INFO
....Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bd07680  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,238 - logic_logger - INFO
....Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bd07680  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,238 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Balance exactly at the credit limit is accepted ✅ (0.02 s)
&emsp;  Scenario: Balance exactly at the credit limit is accepted  
&emsp;&emsp;    Given a new customer with credit limit 300  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    When the order has 2 Gadget  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Balance exactly at the credit limit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    8. Derive Item.discount_percent as Formula (1): <function>  
    9. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
    11. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Balance exactly at the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3c490) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,254 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdae410  session: 0x10bf3c490  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,254 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae410  session: 0x10bf3c490  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,254 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae410  session: 0x10bf3c490  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,254 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c490)   										 - 2026-12-10 16:32:02,255 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c490)   										 - 2026-12-10 16:32:02,255 - logic_logger - INFO
..Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae410  session: 0x10bf3c490  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,255 - logic_logger - INFO
..Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae410  session: 0x10bf3c490  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,255 - logic_logger - INFO
..Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae410  session: 0x10bf3c490  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,255 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c270) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,259 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 11, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bef4b90  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,259 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 11, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bef4b90  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,259 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 11, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef4b90  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,260 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 11, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef4b90  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,260 - logic_logger - INFO
....Order[11] {Update - Adjusting order: item_count, amount_total} id: 11, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,260 - logic_logger - INFO
......Customer[9] {Update - Adjusting customer: balance} id: 9, name: Test 1796949122249921000, balance:  [0E-10-->] 300.0000000000, credit_limit: 300.0000000000, email: None, email_opt_out: None  row: 0x10bf12150  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,260 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,261 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,261 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,261 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,261 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,261 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order over credit is rejected ✅ (0.02 s)
&emsp;  Scenario: Order over credit is rejected  
&emsp;&emsp;    Given a new customer with credit limit 300  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 2 Gadget  
&emsp;&emsp;    When the order has 1 Widget  
&emsp;&emsp;    Then the request is rejected with "exceeds credit"  
&emsp;&emsp;    And the customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order over credit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
    2. Constraint Customer.credit_limit_check  
  Order  
    3. RowEvent Order._clear_action() name: payment_status_action_clear  
    4. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.item_count as Count(Item Where  - None)  
    7. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    9. Derive Item.discount_percent as Formula (1): <function>  
    10. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Order over credit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3caf0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,271 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdae0d0  session: 0x10bf3caf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,271 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bf3caf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,272 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bf3caf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,272 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3caf0)   										 - 2026-12-10 16:32:02,273 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3caf0)   										 - 2026-12-10 16:32:02,273 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bf3caf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,273 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bf3caf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,273 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bf3caf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,273 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07680) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,277 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 12, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bd8cb90  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,277 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 12, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bd8cb90  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,277 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 12, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bd8cb90  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,277 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 12, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bd8cb90  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,277 - logic_logger - INFO
....Order[12] {Update - Adjusting order: item_count, amount_total} id: 12, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bd07680  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,278 - logic_logger - INFO
......Customer[10] {Update - Adjusting customer: balance} id: 10, name: Test 1796949122267520000, balance:  [0E-10-->] 300.0000000000, credit_limit: 300.0000000000, email: None, email_opt_out: None  row: 0x10bef96d0  session: 0x10bd07680  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,278 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07680)   										 - 2026-12-10 16:32:02,278 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07680)   										 - 2026-12-10 16:32:02,279 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bd07680  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,279 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bd07680  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,279 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bd07680  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,279 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07bd0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,283 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 12, product_id: 2, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bef68f0  session: 0x10bd07bd0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,283 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 12, product_id: 2, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bef68f0  session: 0x10bd07bd0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,283 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 12, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000, is_green: False, discount_percent: 0  row: 0x10bef68f0  session: 0x10bd07bd0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,283 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 12, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000, is_green: False, discount_percent: 0  row: 0x10bef68f0  session: 0x10bd07bd0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,283 - logic_logger - INFO
....Order[12] {Update - Adjusting order: item_count, amount_total} id: 12, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 0  row: 0x10bdaf110  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,283 - logic_logger - INFO
......Customer[10] {Update - Adjusting customer: balance} id: 10, name: Test 1796949122267520000, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 300.0000000000, email: None, email_opt_out: None  row: 0x10bef8750  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,284 - logic_logger - INFO
......Customer[10] {Constraint Failure (Customer.credit_limit_check): balance (390.0000000000) exceeds credit (300.0000000000)} id: 10, name: Test 1796949122267520000, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 300.0000000000, email: None, email_opt_out: None  row: 0x10bef8750  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,284 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Item quantity change adjusts amounts and balance ✅ (0.03 s)
&emsp;  Scenario: Item quantity change adjusts amounts and balance  
&emsp;&emsp;    Given a new customer with credit limit 1000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 2 Gadget  
&emsp;&emsp;    When the Gadget quantity is changed to 3  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Gadget item amount is 450  
&emsp;&emsp;    And the order amount_total is 450  
&emsp;&emsp;    And the customer balance is 450  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Item quantity change adjusts amounts and balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    8. Derive Item.discount_percent as Formula (1): <function>  
    9. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
    11. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Item quantity change adjusts amounts and balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3ce20) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,295 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdadf30  session: 0x10bf3ce20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,295 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3ce20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,295 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3ce20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,295 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3ce20)   										 - 2026-12-10 16:32:02,296 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3ce20)   										 - 2026-12-10 16:32:02,296 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3ce20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,296 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3ce20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,296 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3ce20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,296 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d040) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,300 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 13, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bef6a30  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,300 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 13, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bef6a30  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,300 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 13, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef6a30  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,301 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 13, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef6a30  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,301 - logic_logger - INFO
....Order[13] {Update - Adjusting order: item_count, amount_total} id: 13, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaea90  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,301 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Test 1796949122290376000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bddcad0  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,301 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d040)   										 - 2026-12-10 16:32:02,302 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d040)   										 - 2026-12-10 16:32:02,302 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaea90  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,302 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaea90  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,302 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaea90  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,303 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c6b0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,306 - logic_logger - INFO
..Item[13] {Update - client} id: 13, order_id: 13, product_id: 1, quantity:  [2-->] 3, amount: 300.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf38b90  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,306 - logic_logger - INFO
..Item[13] {Formula amount} id: 13, order_id: 13, product_id: 1, quantity:  [2-->] 3, amount:  [300.0000000000-->] 450.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf38b90  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,307 - logic_logger - INFO
....Order[13] {Update - Adjusting order: amount_total} id: 13, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 450.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf450  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,307 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Test 1796949122290376000, balance:  [300.0000000000-->] 450.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bddc0d0  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,308 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c6b0)   										 - 2026-12-10 16:32:02,308 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c6b0)   										 - 2026-12-10 16:32:02,309 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 450.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf450  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,309 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 450.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf450  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,309 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 450.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf450  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,309 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting an item adjusts amounts and balance ✅ (0.06 s)
&emsp;  Scenario: Deleting an item adjusts amounts and balance  
&emsp;&emsp;    Given a new customer with credit limit 1000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 2 Gadget  
&emsp;&emsp;    And the order has 1 Widget  
&emsp;&emsp;    When the Widget item is deleted  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the order amount_total is 300  
&emsp;&emsp;    And the order item_count is 1  
&emsp;&emsp;    And the customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting an item adjusts amounts and balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    8. Derive Item.discount_percent as Formula (1): <function>  
    9. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
    11. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Deleting an item adjusts amounts and balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bd07790) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,325 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdadd90  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,325 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadd90  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,325 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadd90  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,325 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07790)   										 - 2026-12-10 16:32:02,326 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07790)   										 - 2026-12-10 16:32:02,326 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadd90  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,327 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadd90  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,327 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadd90  session: 0x10bd07790  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,327 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07570) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,330 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 14, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bef4b90  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,330 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 14, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bef4b90  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,330 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 14, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef4b90  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,331 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 14, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef4b90  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,331 - logic_logger - INFO
....Order[14] {Update - Adjusting order: item_count, amount_total} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,331 - logic_logger - INFO
......Customer[12] {Update - Adjusting customer: balance} id: 12, name: Test 1796949122320584000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bf13dd0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,331 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07570)   										 - 2026-12-10 16:32:02,332 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07570)   										 - 2026-12-10 16:32:02,332 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,332 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,332 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,332 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3cd10) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,336 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 14, product_id: 2, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bf3ab70  session: 0x10bf3cd10  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,336 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 14, product_id: 2, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bf3ab70  session: 0x10bf3cd10  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,336 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 14, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000, is_green: False, discount_percent: 0  row: 0x10bf3ab70  session: 0x10bf3cd10  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,336 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 14, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000, is_green: False, discount_percent: 0  row: 0x10bf3ab70  session: 0x10bf3cd10  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,337 - logic_logger - INFO
....Order[14] {Update - Adjusting order: item_count, amount_total} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 0  row: 0x10bdaf380  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,337 - logic_logger - INFO
......Customer[12] {Update - Adjusting customer: balance} id: 12, name: Test 1796949122320584000, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bcde150  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,337 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3cd10)   										 - 2026-12-10 16:32:02,338 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3cd10)   										 - 2026-12-10 16:32:02,338 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 0  row: 0x10bdaf380  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,338 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 0  row: 0x10bdaf380  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,338 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 0  row: 0x10bdaf380  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,338 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c490) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,363 - logic_logger - INFO
..Item[15] {Delete - client} id: 15, order_id: 14, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf3aad0  session: 0x10bf3c490  ins_upd_dlt: dlt, initial: dlt - 2026-12-10 16:32:02,363 - logic_logger - INFO
....Order[14] {Update - Adjusting order: item_count, amount_total} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [2-->] 1, green_quantity: 0  row: 0x10bdada50  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,364 - logic_logger - INFO
......Customer[12] {Update - Adjusting customer: balance} id: 12, name: Test 1796949122320584000, balance:  [390.0000000000-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bf2a450  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,364 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c490)   										 - 2026-12-10 16:32:02,365 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c490)   										 - 2026-12-10 16:32:02,365 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [2-->] 1, green_quantity: 0  row: 0x10bdada50  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,365 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [2-->] 1, green_quantity: 0  row: 0x10bdada50  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,365 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [2-->] 1, green_quantity: 0  row: 0x10bdada50  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,365 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing an item's product re-copies its price ✅ (0.03 s)
&emsp;  Scenario: Changing an item's product re-copies its price  
&emsp;&emsp;    Given a new customer with credit limit 1000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 2 Gadget  
&emsp;&emsp;    When the Gadget item product is changed to Widget  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Gadget item unit_price is 90  
&emsp;&emsp;    And the Gadget item amount is 180  
&emsp;&emsp;    And the customer balance is 180  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: Moving an item to another order adjusts both orders ✅ (0.05 s)
&emsp;  Scenario: Moving an item to another order adjusts both orders  
&emsp;&emsp;    Given a new customer with credit limit 1000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 2 Gadget  
&emsp;&emsp;    And the order has 1 Widget  
&emsp;&emsp;    And a second order for the customer  
&emsp;&emsp;    When the Widget item is moved to the second order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the order amount_total is 300  
&emsp;&emsp;    And the order item_count is 1  
&emsp;&emsp;    And the second order amount_total is 90  
&emsp;&emsp;    And the second order item_count is 1  
&emsp;&emsp;    And the customer balance is 390  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an item to another order adjusts both orders
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    8. Derive Item.discount_percent as Formula (1): <function>  
    9. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
    11. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Moving an item to another order adjusts both orders (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3ce20) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,413 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdaf110  session: 0x10bf3ce20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,413 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf110  session: 0x10bf3ce20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,413 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf110  session: 0x10bf3ce20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,413 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3ce20)   										 - 2026-12-10 16:32:02,414 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3ce20)   										 - 2026-12-10 16:32:02,415 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf110  session: 0x10bf3ce20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,415 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf110  session: 0x10bf3ce20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,415 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf110  session: 0x10bf3ce20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,415 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c5a0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,418 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 16, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bef5d10  session: 0x10bf3c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,418 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 16, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bef5d10  session: 0x10bf3c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,418 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 16, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef5d10  session: 0x10bf3c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,419 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 16, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef5d10  session: 0x10bf3c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,419 - logic_logger - INFO
....Order[16] {Update - Adjusting order: item_count, amount_total} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaec30  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,419 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1796949122409039000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bf10fd0  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,420 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c5a0)   										 - 2026-12-10 16:32:02,420 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c5a0)   										 - 2026-12-10 16:32:02,421 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaec30  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,421 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaec30  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,421 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaec30  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,421 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c9e0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,424 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 16, product_id: 2, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bef5950  session: 0x10bf3c9e0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,424 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 16, product_id: 2, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bef5950  session: 0x10bf3c9e0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,424 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 16, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000, is_green: False, discount_percent: 0  row: 0x10bef5950  session: 0x10bf3c9e0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,425 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 16, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000, is_green: False, discount_percent: 0  row: 0x10bef5950  session: 0x10bf3c9e0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,425 - logic_logger - INFO
....Order[16] {Update - Adjusting order: item_count, amount_total} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,425 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1796949122409039000, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bf13dd0  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,425 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c9e0)   										 - 2026-12-10 16:32:02,426 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c9e0)   										 - 2026-12-10 16:32:02,426 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,427 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,427 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,427 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d040) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,430 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdadf30  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,430 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,430 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,430 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d040)   										 - 2026-12-10 16:32:02,431 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d040)   										 - 2026-12-10 16:32:02,432 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,432 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,432 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,432 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d150) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,436 - logic_logger - INFO
..Item[18] {Update - client} id: 18, order_id:  [16-->] 17, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf38f50  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,436 - logic_logger - INFO
..Item[18] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 18, order_id:  [16-->] 17, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf38f50  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,436 - logic_logger - INFO
....Order[17] {Update - Adjusting order: item_count, item_count, amount_total, amount_total} id: 17, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdacd50  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,437 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1796949122409039000, balance:  [390.0000000000-->] 480.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bde9b50  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,437 - logic_logger - INFO
....Order[16] {Update - Adjusting Old order} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [2-->] 1, green_quantity: 0  row: 0x10bdae340  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,438 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1796949122409039000, balance:  [480.0000000000-->] 390.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bde9b50  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,438 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d150)   										 - 2026-12-10 16:32:02,439 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d150)   										 - 2026-12-10 16:32:02,439 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdacd50  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,439 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdacd50  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,439 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdacd50  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,439 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [2-->] 1, green_quantity: 0  row: 0x10bdae340  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,439 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [2-->] 1, green_quantity: 0  row: 0x10bdae340  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,439 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [2-->] 1, green_quantity: 0  row: 0x10bdae340  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,439 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an order to another customer adjusts both balances ✅ (0.03 s)
&emsp;  Scenario: Moving an order to another customer adjusts both balances  
&emsp;&emsp;    Given a new customer with credit limit 1000  
&emsp;&emsp;    And a second customer with credit limit 1000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 2 Gadget  
&emsp;&emsp;    When the order is moved to the second customer  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the customer balance is 0  
&emsp;&emsp;    And the second customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an order to another customer adjusts both balances
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    8. Derive Item.discount_percent as Formula (1): <function>  
    9. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
    11. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Moving an order to another customer adjusts both balances (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3c160) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,463 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdaf2b0  session: 0x10bf3c160  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,463 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3c160  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,463 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3c160  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,463 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c160)   										 - 2026-12-10 16:32:02,464 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c160)   										 - 2026-12-10 16:32:02,465 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3c160  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,465 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3c160  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,465 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3c160  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,465 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c270) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,468 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 18, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bf3b250  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,468 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 18, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bf3b250  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,468 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 18, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf3b250  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,469 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 18, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf3b250  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,469 - logic_logger - INFO
....Order[18] {Update - Adjusting order: item_count, amount_total} id: 18, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdadb20  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,469 - logic_logger - INFO
......Customer[15] {Update - Adjusting customer: balance} id: 15, name: Test 1796949122455534000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bcde150  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,470 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,470 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,471 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdadb20  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,471 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdadb20  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,471 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdadb20  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,471 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c490) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,475 - logic_logger - INFO
..Order[18] {Update - client} id: 18, notes: test, customer_id:  [15-->] 16, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdacd50  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,475 - logic_logger - INFO
....Customer[16] {Update - Adjusting customer: balance, balance} id: 16, name: Test2 1796949122458876000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bf28050  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,475 - logic_logger - INFO
....Customer[15] {Update - Adjusting Old customer} id: 15, name: Test 1796949122455534000, balance:  [300.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bf28550  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,476 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c490)   										 - 2026-12-10 16:32:02,476 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c490)   										 - 2026-12-10 16:32:02,476 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id:  [15-->] 16, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdacd50  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,477 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id:  [15-->] 16, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdacd50  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,477 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id:  [15-->] 16, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdacd50  session: 0x10bf3c490  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,477 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Shipping an order removes it from the balance ✅ (0.04 s)
&emsp;  Scenario: Shipping an order removes it from the balance  
&emsp;&emsp;    Given a new customer with credit limit 1000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 2 Gadget  
&emsp;&emsp;    When the order is submitted, invoiced, paid and shipped  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping an order removes it from the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. RowEvent Order._record_submit() name: record_submit  
    9. RowEvent Order._set_date_shipped() name: set_date_shipped  
  Item  
    10. Derive Item.discount_percent as Formula (1): <function>  
    11. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Shipping an order removes it from the balance (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3c160) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,490 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdaf1e0  session: 0x10bf3c160  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,490 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3c160  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,490 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3c160  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,490 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c160)   										 - 2026-12-10 16:32:02,491 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c160)   										 - 2026-12-10 16:32:02,491 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3c160  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,491 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3c160  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,491 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3c160  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,491 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d480) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,495 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 19, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bdcaad0  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,495 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 19, product_id: 1, quantity: 2, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bdcaad0  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,495 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 19, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bdcaad0  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,495 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 19, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bdcaad0  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,495 - logic_logger - INFO
....Order[19] {Update - Adjusting order: item_count, amount_total} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,496 - logic_logger - INFO
......Customer[17] {Update - Adjusting customer: balance} id: 17, name: Test 1796949122485588000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bef9b50  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,496 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d480)   										 - 2026-12-10 16:32:02,497 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d480)   										 - 2026-12-10 16:32:02,497 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,497 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,497 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,497 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c5a0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,501 - logic_logger - INFO
..Order[19] {Update - client} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,501 - logic_logger - INFO
..Order[19] {State fulfillment_status: Started --submit--> Submitted} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,502 - logic_logger - INFO
....Item[20] {Update - Cascading order.fulfillment_status (,...)} id: 20, order_id: 19, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf3ad50  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,502 - logic_logger - INFO
....Item[20] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 20, order_id: 19, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf3ad50  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,502 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c5a0)   										 - 2026-12-10 16:32:02,502 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c5a0)   										 - 2026-12-10 16:32:02,503 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,503 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,503 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,503 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3cf30) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,506 - logic_logger - INFO
..Order[19] {Update - client} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf5f0  session: 0x10bf3cf30  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,506 - logic_logger - INFO
..Order[19] {State payment_status: Unpaid --invoice--> Invoiced} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf5f0  session: 0x10bf3cf30  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,506 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3cf30)   										 - 2026-12-10 16:32:02,507 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3cf30)   										 - 2026-12-10 16:32:02,507 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf5f0  session: 0x10bf3cf30  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,507 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf5f0  session: 0x10bf3cf30  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,507 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf5f0  session: 0x10bf3cf30  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,507 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3cd10) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,510 - logic_logger - INFO
..Order[19] {Update - client} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadb20  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,510 - logic_logger - INFO
..Order[19] {State payment_status: Invoiced --pay--> Paid} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadb20  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,510 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3cd10)   										 - 2026-12-10 16:32:02,510 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3cd10)   										 - 2026-12-10 16:32:02,511 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadb20  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,511 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadb20  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,511 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadb20  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,511 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d6a0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,513 - logic_logger - INFO
..Order[19] {Update - client} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdada50  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,513 - logic_logger - INFO
..Order[19] {State fulfillment_status: Submitted --ship--> Shipped} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdada50  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,514 - logic_logger - INFO
....Customer[17] {Update - Adjusting customer: balance} id: 17, name: Test 1796949122485588000, balance:  [300.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10bb66250  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,514 - logic_logger - INFO
....Item[20] {Update - Cascading order.fulfillment_status (,...)} id: 20, order_id: 19, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf3a030  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,515 - logic_logger - INFO
....Item[20] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 20, order_id: 19, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf3a030  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,515 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d6a0)   										 - 2026-12-10 16:32:02,515 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d6a0)   										 - 2026-12-10 16:32:02,515 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 300.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdada50  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,516 - logic_logger - INFO
..Order[19] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 300.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdada50  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,516 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 300.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdada50  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,516 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 17, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 300.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.502270, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdada50  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,516 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Order Fulfillment  

&nbsp;
&nbsp;

#### Scenario: New order starts Started and Unpaid ✅ (0.01 s)
&emsp;  Scenario: New order starts Started and Unpaid  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    When a new order for the customer  
&emsp;&emsp;    Then the order fulfillment_status is "Started"  
&emsp;&emsp;    And the order payment_status is "Unpaid"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: New order starts Started and Unpaid
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
```
**Logic Log** in Scenario: New order starts Started and Unpaid (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3cf30) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,526 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdad090  session: 0x10bf3cf30  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,526 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3cf30  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,526 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3cf30  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,526 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3cf30)   										 - 2026-12-10 16:32:02,527 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3cf30)   										 - 2026-12-10 16:32:02,527 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3cf30  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,527 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3cf30  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,528 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3cf30  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,528 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submit needs at least one item ✅ (0.02 s)
&emsp;  Scenario: Submit needs at least one item  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    When sam performs submit on the order  
&emsp;&emsp;    Then the request is rejected with "must have at least one Item"  
&emsp;&emsp;    And the order fulfillment_status is "Started"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submit needs at least one item
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Constraint Order.submit_needs_items  
    6. RowEvent Order._record_submit() name: record_submit  
```
**Logic Log** in Scenario: Submit needs at least one item (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3d480) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,540 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdaf2b0  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,541 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,541 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,541 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d480)   										 - 2026-12-10 16:32:02,542 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d480)   										 - 2026-12-10 16:32:02,542 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,542 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,542 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,542 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c160) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,546 - logic_logger - INFO
..Order[21] {Update - client} id: 21, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3c160  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,546 - logic_logger - INFO
..Order[21] {State fulfillment_status: Started --submit--> Submitted} id: 21, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3c160  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,547 - logic_logger - INFO
..Order[21] {Constraint Failure (Order.submit_needs_items): Order 21 must have at least one Item to be submitted} id: 21, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.547023, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3c160  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,547 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submitting with 10 green units goes to Submitted ✅ (0.03 s)
&emsp;  Scenario: Submitting with 10 green units goes to Submitted  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 10 Green  
&emsp;&emsp;    When sam performs submit on the order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the order green_quantity is 10  
&emsp;&emsp;    And the order fulfillment_status is "Submitted"  
&emsp;&emsp;    And the order submitted_on is set  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submitting with 10 green units goes to Submitted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. RowEvent Order._record_submit() name: record_submit  
  Item  
    9. Derive Item.discount_percent as Formula (1): <function>  
    10. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Submitting with 10 green units goes to Submitted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3d480) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,557 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdafd40  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,557 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafd40  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,557 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafd40  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,557 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d480)   										 - 2026-12-10 16:32:02,558 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d480)   										 - 2026-12-10 16:32:02,558 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafd40  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,558 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafd40  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,558 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafd40  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,558 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d370) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,562 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 22, product_id: 5, quantity: 10, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bef63f0  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,562 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 22, product_id: 5, quantity: 10, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bef63f0  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,562 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 22, product_id: 5, quantity: 10, amount: None, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bef63f0  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,562 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 22, product_id: 5, quantity: 10, amount: 1090.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bef63f0  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,562 - logic_logger - INFO
....Order[22] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 22, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1090.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 10  row: 0x10bdaf790  session: 0x10bf3d370  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,562 - logic_logger - INFO
......Customer[20] {Update - Adjusting customer: balance} id: 20, name: Test 1796949122552853000, balance:  [0E-10-->] 1090.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bef8750  session: 0x10bf3d370  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,563 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d370)   										 - 2026-12-10 16:32:02,563 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d370)   										 - 2026-12-10 16:32:02,564 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1090.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 10  row: 0x10bdaf790  session: 0x10bf3d370  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,564 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1090.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 10  row: 0x10bdaf790  session: 0x10bf3d370  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,564 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1090.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 10  row: 0x10bdaf790  session: 0x10bf3d370  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,564 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3ce20) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,568 - logic_logger - INFO
..Order[22] {Update - client} id: 22, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1090.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 10  row: 0x10bdadf30  session: 0x10bf3ce20  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,568 - logic_logger - INFO
..Order[22] {State fulfillment_status: Started --submit--> Submitted} id: 22, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1090.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 10  row: 0x10bdadf30  session: 0x10bf3ce20  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,569 - logic_logger - INFO
....Item[21] {Update - Cascading order.fulfillment_status (,...)} id: 21, order_id: 22, product_id: 5, quantity: 10, amount: 1090.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bf3b250  session: 0x10bf3ce20  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,569 - logic_logger - INFO
....Item[21] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 21, order_id: 22, product_id: 5, quantity: 10, amount: 1090.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bf3b250  session: 0x10bf3ce20  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,569 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3ce20)   										 - 2026-12-10 16:32:02,569 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3ce20)   										 - 2026-12-10 16:32:02,570 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1090.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.569171, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 10  row: 0x10bdadf30  session: 0x10bf3ce20  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,570 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1090.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.569171, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 10  row: 0x10bdadf30  session: 0x10bf3ce20  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,570 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1090.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.569171, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 10  row: 0x10bdadf30  session: 0x10bf3ce20  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,570 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submitting with more than 10 green units goes to Discount Review ✅ (0.03 s)
&emsp;  Scenario: Submitting with more than 10 green units goes to Discount Review  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 11 Green  
&emsp;&emsp;    When sam performs submit on the order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Green item is_green is true  
&emsp;&emsp;    And the order green_quantity is 11  
&emsp;&emsp;    And the order fulfillment_status is "Discount Review"  
&emsp;&emsp;    And the logic log contains "fulfillment_status"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submitting with more than 10 green units goes to Discount Review
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. RowEvent Order._record_submit() name: record_submit  
  Item  
    9. Derive Item.discount_percent as Formula (1): <function>  
    10. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Submitting with more than 10 green units goes to Discount Review (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3c270) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,584 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdad980  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,584 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdad980  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,584 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdad980  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,584 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,585 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,586 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdad980  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,586 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdad980  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,586 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdad980  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,586 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d9d0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,589 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 23, product_id: 5, quantity: 11, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bf398b0  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,589 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 23, product_id: 5, quantity: 11, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bf398b0  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,589 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 23, product_id: 5, quantity: 11, amount: None, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bf398b0  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,590 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 23, product_id: 5, quantity: 11, amount: 1199.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bf398b0  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,590 - logic_logger - INFO
....Order[23] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 23, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1199.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 11  row: 0x10bdaf2b0  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,590 - logic_logger - INFO
......Customer[21] {Update - Adjusting customer: balance} id: 21, name: Test 1796949122579741000, balance:  [0E-10-->] 1199.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bdeae50  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,591 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d9d0)   										 - 2026-12-10 16:32:02,591 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d9d0)   										 - 2026-12-10 16:32:02,591 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1199.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 11  row: 0x10bdaf2b0  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,591 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1199.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 11  row: 0x10bdaf2b0  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,592 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1199.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 11  row: 0x10bdaf2b0  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,592 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c270) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,596 - logic_logger - INFO
..Order[23] {Update - client} id: 23, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1199.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 11  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,596 - logic_logger - INFO
..Order[23] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 23, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1199.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 11  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,596 - logic_logger - INFO
....Item[22] {Update - Cascading order.fulfillment_status (,...)} id: 22, order_id: 23, product_id: 5, quantity: 11, amount: 1199.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bf39090  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,597 - logic_logger - INFO
....Item[22] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 22, order_id: 23, product_id: 5, quantity: 11, amount: 1199.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bf39090  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,597 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,597 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,597 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1199.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.596642, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 11  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,597 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1199.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.596642, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 11  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,597 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1199.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.596642, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 11  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,597 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Green quantity follows quantity changes and deletes ✅ (0.04 s)
&emsp;  Scenario: Green quantity follows quantity changes and deletes  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 5 Green  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    When the Green quantity is changed to 8  
&emsp;&emsp;    Then the order green_quantity is 8  
&emsp;&emsp;    And the Green item is deleted  
&emsp;&emsp;    And the order green_quantity is 0  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Green quantity follows quantity changes and deletes
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    8. Derive Item.discount_percent as Formula (1): <function>  
    9. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
    11. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Green quantity follows quantity changes and deletes (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3d040) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,611 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdafba0  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,611 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafba0  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,612 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafba0  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,612 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d040)   										 - 2026-12-10 16:32:02,613 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d040)   										 - 2026-12-10 16:32:02,613 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafba0  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,613 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafba0  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,613 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafba0  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,613 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d480) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,616 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 24, product_id: 5, quantity: 5, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bf3b610  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,616 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 24, product_id: 5, quantity: 5, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bf3b610  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,616 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 24, product_id: 5, quantity: 5, amount: None, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bf3b610  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,617 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 24, product_id: 5, quantity: 5, amount: 545.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bf3b610  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,617 - logic_logger - INFO
....Order[24] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 545.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 5  row: 0x10bdaf860  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,617 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test 1796949122607329000, balance:  [0E-10-->] 545.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf130d0  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,618 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d480)   										 - 2026-12-10 16:32:02,618 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d480)   										 - 2026-12-10 16:32:02,619 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 545.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 5  row: 0x10bdaf860  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,619 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 545.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 5  row: 0x10bdaf860  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,619 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 545.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 5  row: 0x10bdaf860  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,619 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3dbf0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,622 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 24, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bdcbc50  session: 0x10bf3dbf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,622 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 24, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bdcbc50  session: 0x10bf3dbf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,622 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 24, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bdcbc50  session: 0x10bf3dbf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,623 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 24, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bdcbc50  session: 0x10bf3dbf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,623 - logic_logger - INFO
....Order[24] {Update - Adjusting order: item_count, amount_total} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [545.0000000000-->] 695.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 5  row: 0x10bdae680  session: 0x10bf3dbf0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,623 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test 1796949122607329000, balance:  [545.0000000000-->] 695.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf818d0  session: 0x10bf3dbf0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,623 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3dbf0)   										 - 2026-12-10 16:32:02,624 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3dbf0)   										 - 2026-12-10 16:32:02,624 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [545.0000000000-->] 695.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 5  row: 0x10bdae680  session: 0x10bf3dbf0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,624 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [545.0000000000-->] 695.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 5  row: 0x10bdae680  session: 0x10bf3dbf0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,624 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [545.0000000000-->] 695.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 5  row: 0x10bdae680  session: 0x10bf3dbf0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,624 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3dd00) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,628 - logic_logger - INFO
..Item[23] {Update - client} id: 23, order_id: 24, product_id: 5, quantity:  [5-->] 8, amount: 545.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bf6ddb0  session: 0x10bf3dd00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,628 - logic_logger - INFO
..Item[23] {Formula amount} id: 23, order_id: 24, product_id: 5, quantity:  [5-->] 8, amount:  [545.0000000000-->] 872.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bf6ddb0  session: 0x10bf3dd00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,629 - logic_logger - INFO
....Order[24] {Update - Adjusting order: green_quantity, amount_total} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [695.0000000000-->] 1022.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 2, green_quantity:  [5-->] 8  row: 0x10bdafd40  session: 0x10bf3dd00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,629 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test 1796949122607329000, balance:  [695.0000000000-->] 1022.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bd21250  session: 0x10bf3dd00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,630 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3dd00)   										 - 2026-12-10 16:32:02,630 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3dd00)   										 - 2026-12-10 16:32:02,631 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [695.0000000000-->] 1022.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 2, green_quantity:  [5-->] 8  row: 0x10bdafd40  session: 0x10bf3dd00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,631 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [695.0000000000-->] 1022.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 2, green_quantity:  [5-->] 8  row: 0x10bdafd40  session: 0x10bf3dd00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,631 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [695.0000000000-->] 1022.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 2, green_quantity:  [5-->] 8  row: 0x10bdafd40  session: 0x10bf3dd00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,631 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd067a0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,637 - logic_logger - INFO
..Item[23] {Delete - client} id: 23, order_id: 24, product_id: 5, quantity: 8, amount: 872.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bdcaad0  session: 0x10bd067a0  ins_upd_dlt: dlt, initial: dlt - 2026-12-10 16:32:02,637 - logic_logger - INFO
....Order[24] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [1022.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [2-->] 1, green_quantity:  [8-->] 0  row: 0x10bdad090  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,637 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test 1796949122607329000, balance:  [1022.0000000000-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf29450  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,638 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd067a0)   										 - 2026-12-10 16:32:02,638 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd067a0)   										 - 2026-12-10 16:32:02,638 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [1022.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [2-->] 1, green_quantity:  [8-->] 0  row: 0x10bdad090  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,638 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [1022.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [2-->] 1, green_quantity:  [8-->] 0  row: 0x10bdad090  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,638 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [1022.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [2-->] 1, green_quantity:  [8-->] 0  row: 0x10bdad090  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,638 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing an item to a green product counts its green units ✅ (0.03 s)
&emsp;  Scenario: Changing an item to a green product counts its green units  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 4 Widget  
&emsp;&emsp;    When the Widget item product is changed to Green  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Widget item is_green is true  
&emsp;&emsp;    And the order green_quantity is 4  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing an item to a green product counts its green units
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    8. Derive Item.discount_percent as Formula (1): <function>  
    9. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
    11. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Changing an item to a green product counts its green units (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3d480) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,649 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdaf790  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,649 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf790  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,650 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf790  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,650 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d480)   										 - 2026-12-10 16:32:02,651 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d480)   										 - 2026-12-10 16:32:02,651 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf790  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,651 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf790  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,651 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf790  session: 0x10bf3d480  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,651 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d040) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,655 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 25, product_id: 2, quantity: 4, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bef6850  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,655 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 25, product_id: 2, quantity: 4, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bef6850  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,656 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 25, product_id: 2, quantity: 4, amount: None, unit_price: 90.0000000000, is_green: False, discount_percent: 0  row: 0x10bef6850  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,656 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 25, product_id: 2, quantity: 4, amount: 360.0000000000, unit_price: 90.0000000000, is_green: False, discount_percent: 0  row: 0x10bef6850  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,656 - logic_logger - INFO
....Order[25] {Update - Adjusting order: item_count, amount_total} id: 25, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,656 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Test 1796949122644192000, balance:  [0E-10-->] 360.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bef8850  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,657 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d040)   										 - 2026-12-10 16:32:02,657 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d040)   										 - 2026-12-10 16:32:02,658 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,658 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,658 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,658 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3cc00) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,662 - logic_logger - INFO
..Item[25] {Update - client} id: 25, order_id: 25, product_id:  [2-->] 5, quantity: 4, amount: 360.0000000000, unit_price: 90.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf380f0  session: 0x10bf3cc00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,662 - logic_logger - INFO
..Item[25] {copy_rules for role: product - is_green, unit_price} id: 25, order_id: 25, product_id:  [2-->] 5, quantity: 4, amount: 360.0000000000, unit_price:  [90.0000000000-->] 109.0000000000, is_green:  [False-->] True, discount_percent: 0.0000  row: 0x10bf380f0  session: 0x10bf3cc00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,663 - logic_logger - INFO
..Item[25] {Formula amount} id: 25, order_id: 25, product_id:  [2-->] 5, quantity: 4, amount:  [360.0000000000-->] 436.0000000000, unit_price:  [90.0000000000-->] 109.0000000000, is_green:  [False-->] True, discount_percent: 0.0000  row: 0x10bf380f0  session: 0x10bf3cc00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,663 - logic_logger - INFO
....Order[25] {Update - Adjusting order: green_quantity, amount_total} id: 25, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity:  [0-->] 4  row: 0x10bdafee0  session: 0x10bf3cc00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,663 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Test 1796949122644192000, balance:  [360.0000000000-->] 436.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf100d0  session: 0x10bf3cc00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,663 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3cc00)   										 - 2026-12-10 16:32:02,664 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3cc00)   										 - 2026-12-10 16:32:02,664 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity:  [0-->] 4  row: 0x10bdafee0  session: 0x10bf3cc00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,664 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity:  [0-->] 4  row: 0x10bdafee0  session: 0x10bf3cc00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,664 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity:  [0-->] 4  row: 0x10bdafee0  session: 0x10bf3cc00  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,664 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing a green item to a non-green product ✅ (0.03 s)
&emsp;  Scenario: Changing a green item to a non-green product  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 4 Green  
&emsp;&emsp;    When the Green item product is changed to Widget  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Green item is_green is false  
&emsp;&emsp;    And the order green_quantity is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing a green item to a non-green product
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    8. Derive Item.discount_percent as Formula (1): <function>  
    9. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
    11. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Changing a green item to a non-green product (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3c270) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,678 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,678 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,679 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,679 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,680 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,680 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,680 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,680 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,680 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c5a0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,683 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 26, product_id: 5, quantity: 4, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bef7ed0  session: 0x10bf3c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,683 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 26, product_id: 5, quantity: 4, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bef7ed0  session: 0x10bf3c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,684 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 26, product_id: 5, quantity: 4, amount: None, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bef7ed0  session: 0x10bf3c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,684 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 26, product_id: 5, quantity: 4, amount: 436.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bef7ed0  session: 0x10bf3c5a0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,684 - logic_logger - INFO
....Order[26] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 26, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 4  row: 0x10bdad980  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,684 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: Test 1796949122674164000, balance:  [0E-10-->] 436.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf292d0  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,685 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c5a0)   										 - 2026-12-10 16:32:02,685 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c5a0)   										 - 2026-12-10 16:32:02,686 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 4  row: 0x10bdad980  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,686 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 4  row: 0x10bdad980  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,686 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 4  row: 0x10bdad980  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,686 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07bd0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,690 - logic_logger - INFO
..Item[26] {Update - client} id: 26, order_id: 26, product_id:  [5-->] 2, quantity: 4, amount: 436.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bf38b90  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,690 - logic_logger - INFO
..Item[26] {copy_rules for role: product - is_green, unit_price} id: 26, order_id: 26, product_id:  [5-->] 2, quantity: 4, amount: 436.0000000000, unit_price:  [109.0000000000-->] 90.0000000000, is_green:  [True-->] False, discount_percent: 0.0000  row: 0x10bf38b90  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,690 - logic_logger - INFO
..Item[26] {Formula amount} id: 26, order_id: 26, product_id:  [5-->] 2, quantity: 4, amount:  [436.0000000000-->] 360.0000000000, unit_price:  [109.0000000000-->] 90.0000000000, is_green:  [True-->] False, discount_percent: 0.0000  row: 0x10bf38b90  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,690 - logic_logger - INFO
....Order[26] {Update - Adjusting order: green_quantity, amount_total} id: 26, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [436.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity:  [4-->] 0  row: 0x10bdaf930  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,690 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: Test 1796949122674164000, balance:  [436.0000000000-->] 360.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf2a5d0  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,691 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07bd0)   										 - 2026-12-10 16:32:02,691 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07bd0)   										 - 2026-12-10 16:32:02,692 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [436.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity:  [4-->] 0  row: 0x10bdaf930  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,692 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [436.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity:  [4-->] 0  row: 0x10bdaf930  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,692 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [436.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity:  [4-->] 0  row: 0x10bdaf930  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,692 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only a manager may approve the discount ✅ (0.05 s)
&emsp;  Scenario: Only a manager may approve the discount  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 12 Green  
&emsp;&emsp;    And sam performs submit on the order  
&emsp;&emsp;    When s1 performs approve_discount on the order  
&emsp;&emsp;    Then the request is rejected with "Only a manager may approve or reject a discount"  
&emsp;&emsp;    And the order fulfillment_status is "Discount Review"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Only a manager may approve the discount
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. RowEvent Order._record_submit() name: record_submit  
    9. RowEvent Order._approve_discount() name: approve_discount  
    10. Constraint Order.discount_decision_by_manager  
  Item  
    11. Derive Item.discount_percent as Formula (1): <function>  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Only a manager may approve the discount (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3dbf0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,705 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdaf1e0  session: 0x10bf3dbf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,705 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3dbf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,705 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3dbf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,705 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3dbf0)   										 - 2026-12-10 16:32:02,706 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3dbf0)   										 - 2026-12-10 16:32:02,707 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3dbf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,707 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3dbf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,707 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf1e0  session: 0x10bf3dbf0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,707 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd079b0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,710 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 27, product_id: 5, quantity: 12, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bf39bd0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,710 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 27, product_id: 5, quantity: 12, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bf39bd0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,710 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 27, product_id: 5, quantity: 12, amount: None, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bf39bd0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,711 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 27, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bf39bd0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,711 - logic_logger - INFO
....Order[27] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10bdaf930  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,711 - logic_logger - INFO
......Customer[25] {Update - Adjusting customer: balance} id: 25, name: Test 1796949122700634000, balance:  [0E-10-->] 1308.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10be017d0  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,712 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd079b0)   										 - 2026-12-10 16:32:02,712 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd079b0)   										 - 2026-12-10 16:32:02,712 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10bdaf930  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,712 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10bdaf930  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,712 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10bdaf930  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,713 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07130) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,717 - logic_logger - INFO
..Order[27] {Update - client} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdacd50  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,717 - logic_logger - INFO
..Order[27] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdacd50  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,717 - logic_logger - INFO
....Item[27] {Update - Cascading order.fulfillment_status (,...)} id: 27, order_id: 27, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bf394f0  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,718 - logic_logger - INFO
....Item[27] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 27, order_id: 27, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bf394f0  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,718 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07130)   										 - 2026-12-10 16:32:02,718 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07130)   										 - 2026-12-10 16:32:02,718 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.717760, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdacd50  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,718 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.717760, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdacd50  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,718 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.717760, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdacd50  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,718 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d150) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,743 - logic_logger - INFO
..Order[27] {Update - client} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.717760, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdad090  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,743 - logic_logger - INFO
..Order[27] {State fulfillment_status: Discount Review --approve_discount--> Submitted} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.717760, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdad090  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,744 - logic_logger - INFO
..Order[27] {Constraint Failure (Order.discount_decision_by_manager): Only a manager may approve or reject a discount} id: 27, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.717760, discount_approved:  [False-->] True, approved_by:  [None-->] s1, approved_on:  [None-->] 2026-12-10 16:32:02.744435, item_count: 1, green_quantity: 12  row: 0x10bdad090  session: 0x10bf3d150  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,744 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Approving the discount reduces green items by 10% ✅ (0.05 s)
&emsp;  Scenario: Approving the discount reduces green items by 10%  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 12 Green  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    And sam performs submit on the order  
&emsp;&emsp;    When sam performs approve_discount on the order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the order fulfillment_status is "Submitted"  
&emsp;&emsp;    And the order approved_by is "sam"  
&emsp;&emsp;    And the order approved_on is set  
&emsp;&emsp;    And the Green item discount_percent is 10  
&emsp;&emsp;    And the Green item amount is 1177.2  
&emsp;&emsp;    And the Gadget item amount is 150  
&emsp;&emsp;    And the order amount_total is 1327.2  
&emsp;&emsp;    And the customer balance is 1327.2  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Approving the discount reduces green items by 10%
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. RowEvent Order._record_submit() name: record_submit  
    9. RowEvent Order._approve_discount() name: approve_discount  
  Item  
    10. Derive Item.discount_percent as Formula (1): <function>  
    11. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Approving the discount reduces green items by 10% (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3c270) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,754 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,754 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,755 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,755 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,756 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,756 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,756 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,756 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bf3c270  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,756 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3cd10) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,759 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 28, product_id: 5, quantity: 12, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bd2fe30  session: 0x10bf3cd10  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,759 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 28, product_id: 5, quantity: 12, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bd2fe30  session: 0x10bf3cd10  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,759 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 28, product_id: 5, quantity: 12, amount: None, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bd2fe30  session: 0x10bf3cd10  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,760 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 28, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bd2fe30  session: 0x10bf3cd10  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,760 - logic_logger - INFO
....Order[28] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10bf94050  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,760 - logic_logger - INFO
......Customer[26] {Update - Adjusting customer: balance} id: 26, name: Test 1796949122750300000, balance:  [0E-10-->] 1308.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf11cd0  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,761 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3cd10)   										 - 2026-12-10 16:32:02,761 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3cd10)   										 - 2026-12-10 16:32:02,761 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10bf94050  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,762 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10bf94050  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,762 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10bf94050  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,762 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d7b0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,765 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 28, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bdcbcf0  session: 0x10bf3d7b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,765 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 28, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bdcbcf0  session: 0x10bf3d7b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,765 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 28, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bdcbcf0  session: 0x10bf3d7b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,765 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 28, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bdcbcf0  session: 0x10bf3d7b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,765 - logic_logger - INFO
....Order[28] {Update - Adjusting order: item_count, amount_total} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1458.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 12  row: 0x10bf941f0  session: 0x10bf3d7b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,765 - logic_logger - INFO
......Customer[26] {Update - Adjusting customer: balance} id: 26, name: Test 1796949122750300000, balance:  [1308.0000000000-->] 1458.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf11ad0  session: 0x10bf3d7b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,766 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d7b0)   										 - 2026-12-10 16:32:02,766 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d7b0)   										 - 2026-12-10 16:32:02,767 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1458.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 12  row: 0x10bf941f0  session: 0x10bf3d7b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,767 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1458.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 12  row: 0x10bf941f0  session: 0x10bf3d7b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,767 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1458.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [1-->] 2, green_quantity: 12  row: 0x10bf941f0  session: 0x10bf3d7b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,767 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07130) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,771 - logic_logger - INFO
..Order[28] {Update - client} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 2, green_quantity: 12  row: 0x10bdae1a0  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,771 - logic_logger - INFO
..Order[28] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 2, green_quantity: 12  row: 0x10bdae1a0  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,772 - logic_logger - INFO
....Item[28] {Update - Cascading order.fulfillment_status (,...)} id: 28, order_id: 28, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bef7c50  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,772 - logic_logger - INFO
....Item[28] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 28, order_id: 28, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bef7c50  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,772 - logic_logger - INFO
....Item[29] {Update - Cascading order.fulfillment_status (,...)} id: 29, order_id: 28, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bef5130  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,772 - logic_logger - INFO
....Item[29] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 29, order_id: 28, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bef5130  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,772 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07130)   										 - 2026-12-10 16:32:02,772 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07130)   										 - 2026-12-10 16:32:02,773 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.772070, discount_approved: False, approved_by: None, approved_on: None, item_count: 2, green_quantity: 12  row: 0x10bdae1a0  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,773 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.772070, discount_approved: False, approved_by: None, approved_on: None, item_count: 2, green_quantity: 12  row: 0x10bdae1a0  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,773 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.772070, discount_approved: False, approved_by: None, approved_on: None, item_count: 2, green_quantity: 12  row: 0x10bdae1a0  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,773 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07ac0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,776 - logic_logger - INFO
..Order[28] {Update - client} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.772070, discount_approved: False, approved_by: None, approved_on: None, item_count: 2, green_quantity: 12  row: 0x10bdafad0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,776 - logic_logger - INFO
..Order[28] {State fulfillment_status: Discount Review --approve_discount--> Submitted} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.772070, discount_approved: False, approved_by: None, approved_on: None, item_count: 2, green_quantity: 12  row: 0x10bdafad0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,776 - logic_logger - INFO
....Item[28] {Update - Cascading order.discount_approved (,...)} id: 28, order_id: 28, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bd50f50  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,776 - logic_logger - INFO
....Item[28] {Formula discount_percent} id: 28, order_id: 28, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent:  [0.0000-->] 10.0000  row: 0x10bd50f50  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,777 - logic_logger - INFO
....Item[28] {Formula amount} id: 28, order_id: 28, product_id: 5, quantity: 12, amount:  [1308.0000000000-->] 1177.20000000000000, unit_price: 109.0000000000, is_green: True, discount_percent:  [0.0000-->] 10.0000  row: 0x10bd50f50  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,777 - logic_logger - INFO
......Order[28] {Update - Adjusting order: amount_total} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1458.0000000000-->] 1327.20000000000000, fulfillment_status: Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.772070, discount_approved: True, approved_by: sam, approved_on: 2026-12-10 16:32:02.776524, item_count: 2, green_quantity: 12  row: 0x10bdafad0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,777 - logic_logger - INFO
......Order[28] {Event nesting suppressed: State} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1458.0000000000-->] 1327.20000000000000, fulfillment_status: Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.772070, discount_approved: True, approved_by: sam, approved_on: 2026-12-10 16:32:02.776524, item_count: 2, green_quantity: 12  row: 0x10bdafad0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,777 - logic_logger - INFO
......Order[28] {Event nesting suppressed: _approve_discount} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1458.0000000000-->] 1327.20000000000000, fulfillment_status: Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.772070, discount_approved: True, approved_by: sam, approved_on: 2026-12-10 16:32:02.776524, item_count: 2, green_quantity: 12  row: 0x10bdafad0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,777 - logic_logger - INFO
........Customer[26] {Update - Adjusting customer: balance} id: 26, name: Test 1796949122750300000, balance:  [1458.0000000000-->] 1327.20000000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf287d0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,777 - logic_logger - INFO
....Item[29] {Update - Cascading order.discount_approved (,...)} id: 29, order_id: 28, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf3a490  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,778 - logic_logger - INFO
....Item[29] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 29, order_id: 28, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf3a490  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,778 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07ac0)   										 - 2026-12-10 16:32:02,778 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07ac0)   										 - 2026-12-10 16:32:02,778 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1458.0000000000-->] 1327.20000000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.772070, discount_approved:  [False-->] True, approved_by:  [None-->] sam, approved_on:  [None-->] 2026-12-10 16:32:02.776524, item_count: 2, green_quantity: 12  row: 0x10bdafad0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,778 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1458.0000000000-->] 1327.20000000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.772070, discount_approved:  [False-->] True, approved_by:  [None-->] sam, approved_on:  [None-->] 2026-12-10 16:32:02.776524, item_count: 2, green_quantity: 12  row: 0x10bdafad0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,778 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1458.0000000000-->] 1327.20000000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.772070, discount_approved:  [False-->] True, approved_by:  [None-->] sam, approved_on:  [None-->] 2026-12-10 16:32:02.776524, item_count: 2, green_quantity: 12  row: 0x10bdafad0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,779 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Rejecting the discount keeps full price ✅ (0.03 s)
&emsp;  Scenario: Rejecting the discount keeps full price  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 12 Green  
&emsp;&emsp;    And sam performs submit on the order  
&emsp;&emsp;    When sam performs reject_discount on the order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the order fulfillment_status is "Submitted"  
&emsp;&emsp;    And the Green item discount_percent is 0  
&emsp;&emsp;    And the order amount_total is 1308  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Rejecting the discount keeps full price
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. RowEvent Order._record_submit() name: record_submit  
  Item  
    9. Derive Item.discount_percent as Formula (1): <function>  
    10. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Rejecting the discount keeps full price (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bd079b0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,801 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdaec30  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,801 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaec30  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,802 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaec30  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,802 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd079b0)   										 - 2026-12-10 16:32:02,802 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd079b0)   										 - 2026-12-10 16:32:02,803 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaec30  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,803 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaec30  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,803 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaec30  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,803 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3cd10) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,806 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 29, product_id: 5, quantity: 12, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bef6850  session: 0x10bf3cd10  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,806 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 29, product_id: 5, quantity: 12, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bef6850  session: 0x10bf3cd10  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,806 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 29, product_id: 5, quantity: 12, amount: None, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bef6850  session: 0x10bf3cd10  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,807 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 29, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0  row: 0x10bef6850  session: 0x10bf3cd10  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,807 - logic_logger - INFO
....Order[29] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10bdafba0  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,807 - logic_logger - INFO
......Customer[27] {Update - Adjusting customer: balance} id: 27, name: Test 1796949122797646000, balance:  [0E-10-->] 1308.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf2aa50  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,807 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3cd10)   										 - 2026-12-10 16:32:02,808 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3cd10)   										 - 2026-12-10 16:32:02,808 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10bdafba0  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,808 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10bdafba0  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,808 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10bdafba0  session: 0x10bf3cd10  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,808 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c270) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,812 - logic_logger - INFO
..Order[29] {Update - client} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdae750  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,812 - logic_logger - INFO
..Order[29] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdae750  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,812 - logic_logger - INFO
....Item[30] {Update - Cascading order.fulfillment_status (,...)} id: 30, order_id: 29, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bf3bbb0  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,813 - logic_logger - INFO
....Item[30] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 30, order_id: 29, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bf3bbb0  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,813 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,813 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,813 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.812799, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdae750  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,813 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.812799, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdae750  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,813 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.812799, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdae750  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,813 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c5a0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,816 - logic_logger - INFO
..Order[29] {Update - client} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.812799, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdad980  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,816 - logic_logger - INFO
..Order[29] {State fulfillment_status: Discount Review --reject_discount--> Submitted} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.812799, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdad980  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,816 - logic_logger - INFO
....Item[30] {Update - Cascading order.fulfillment_status (,...)} id: 30, order_id: 29, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bf382d0  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,817 - logic_logger - INFO
....Item[30] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 30, order_id: 29, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, is_green: True, discount_percent: 0.0000  row: 0x10bf382d0  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,817 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c5a0)   										 - 2026-12-10 16:32:02,817 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c5a0)   										 - 2026-12-10 16:32:02,817 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.812799, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdad980  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,817 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.812799, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdad980  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,817 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.812799, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 12  row: 0x10bdad980  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,817 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Shipping before payment is rejected ✅ (0.03 s)
&emsp;  Scenario: Shipping before payment is rejected  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    And sam performs submit on the order  
&emsp;&emsp;    When sam performs ship on the order  
&emsp;&emsp;    Then the request is rejected with "must be Paid before it is Shipped"  
&emsp;&emsp;    And the order fulfillment_status is "Submitted"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping before payment is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. RowEvent Order._record_submit() name: record_submit  
    9. RowEvent Order._set_date_shipped() name: set_date_shipped  
    10. Constraint Order.ship_needs_payment  
  Item  
    11. Derive Item.discount_percent as Formula (1): <function>  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.unit_price as Copy(product.unit_price)  
    14. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Shipping before payment is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bd079b0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,830 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdae0d0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,830 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,830 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,830 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd079b0)   										 - 2026-12-10 16:32:02,831 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd079b0)   										 - 2026-12-10 16:32:02,831 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,831 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,831 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,831 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07bd0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,835 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 30, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bf3a8f0  session: 0x10bd07bd0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,835 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 30, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bf3a8f0  session: 0x10bd07bd0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,835 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 30, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf3a8f0  session: 0x10bd07bd0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,835 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 30, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf3a8f0  session: 0x10bd07bd0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,835 - logic_logger - INFO
....Order[30] {Update - Adjusting order: item_count, amount_total} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf930  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,836 - logic_logger - INFO
......Customer[28] {Update - Adjusting customer: balance} id: 28, name: Test 1796949122826074000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bdeb6d0  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,836 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07bd0)   										 - 2026-12-10 16:32:02,836 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07bd0)   										 - 2026-12-10 16:32:02,837 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf930  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,837 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf930  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,837 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf930  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,837 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d9d0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,841 - logic_logger - INFO
..Order[30] {Update - client} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae1a0  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,841 - logic_logger - INFO
..Order[30] {State fulfillment_status: Started --submit--> Submitted} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae1a0  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,841 - logic_logger - INFO
....Item[31] {Update - Cascading order.fulfillment_status (,...)} id: 31, order_id: 30, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bef4c30  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,842 - logic_logger - INFO
....Item[31] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 31, order_id: 30, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bef4c30  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,842 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d9d0)   										 - 2026-12-10 16:32:02,842 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d9d0)   										 - 2026-12-10 16:32:02,842 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.841781, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae1a0  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,842 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.841781, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae1a0  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,842 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.841781, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae1a0  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,842 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c270) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,845 - logic_logger - INFO
..Order[30] {Update - client} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.841781, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf520  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,845 - logic_logger - INFO
..Order[30] {State fulfillment_status: Submitted --ship--> Shipped} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.841781, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf520  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,846 - logic_logger - INFO
....Customer[28] {Update - Adjusting customer: balance} id: 28, name: Test 1796949122826074000, balance:  [150.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf295d0  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,846 - logic_logger - INFO
..Order[30] {Constraint Failure (Order.ship_needs_payment): Order 30 must be Paid before it is Shipped (it is Unpaid)} id: 30, notes: test, customer_id: 28, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.841781, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf520  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,846 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Paid order ships ✅ (0.04 s)
&emsp;  Scenario: Paid order ships  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    When the order is submitted, invoiced, paid and shipped  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the order fulfillment_status is "Shipped"  
&emsp;&emsp;    And the order date_shipped is set  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Paid order ships
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. RowEvent Order._record_submit() name: record_submit  
    9. RowEvent Order._set_date_shipped() name: set_date_shipped  
  Item  
    10. Derive Item.discount_percent as Formula (1): <function>  
    11. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Paid order ships (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3c8d0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,855 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bf94460  session: 0x10bf3c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,855 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94460  session: 0x10bf3c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,855 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94460  session: 0x10bf3c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,855 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c8d0)   										 - 2026-12-10 16:32:02,856 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c8d0)   										 - 2026-12-10 16:32:02,856 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94460  session: 0x10bf3c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,857 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94460  session: 0x10bf3c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,857 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94460  session: 0x10bf3c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,857 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d040) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,860 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 31, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bef72f0  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,860 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 31, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bef72f0  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,860 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 31, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef72f0  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,860 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 31, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef72f0  session: 0x10bf3d040  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,860 - logic_logger - INFO
....Order[31] {Update - Adjusting order: item_count, amount_total} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,861 - logic_logger - INFO
......Customer[29] {Update - Adjusting customer: balance} id: 29, name: Test 1796949122851323000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bb65b50  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,861 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d040)   										 - 2026-12-10 16:32:02,861 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d040)   										 - 2026-12-10 16:32:02,862 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,862 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,862 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bf3d040  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,862 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07bd0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,866 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,866 - logic_logger - INFO
..Order[31] {State fulfillment_status: Started --submit--> Submitted} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,866 - logic_logger - INFO
....Item[32] {Update - Cascading order.fulfillment_status (,...)} id: 32, order_id: 31, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bdca7b0  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,867 - logic_logger - INFO
....Item[32] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 32, order_id: 31, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bdca7b0  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,867 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07bd0)   										 - 2026-12-10 16:32:02,867 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07bd0)   										 - 2026-12-10 16:32:02,867 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,867 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,867 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07bd0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,867 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07ac0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,870 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdafad0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,870 - logic_logger - INFO
..Order[31] {State payment_status: Unpaid --invoice--> Invoiced} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdafad0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,870 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07ac0)   										 - 2026-12-10 16:32:02,871 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07ac0)   										 - 2026-12-10 16:32:02,871 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdafad0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,871 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdafad0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,871 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdafad0  session: 0x10bd07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,871 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07130) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,874 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad980  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,874 - logic_logger - INFO
..Order[31] {State payment_status: Invoiced --pay--> Paid} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad980  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,874 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07130)   										 - 2026-12-10 16:32:02,874 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07130)   										 - 2026-12-10 16:32:02,874 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad980  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,875 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad980  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,875 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad980  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,875 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d480) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,877 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,877 - logic_logger - INFO
..Order[31] {State fulfillment_status: Submitted --ship--> Shipped} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,877 - logic_logger - INFO
....Customer[29] {Update - Adjusting customer: balance} id: 29, name: Test 1796949122851323000, balance:  [150.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bef96d0  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,878 - logic_logger - INFO
....Item[32] {Update - Cascading order.fulfillment_status (,...)} id: 32, order_id: 31, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf38910  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,878 - logic_logger - INFO
....Item[32] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 32, order_id: 31, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf38910  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,878 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d480)   										 - 2026-12-10 16:32:02,878 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d480)   										 - 2026-12-10 16:32:02,879 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,879 - logic_logger - INFO
..Order[31] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,879 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,879 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 29, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.866764, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdadf30  session: 0x10bf3d480  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,879 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancelling a Started order ✅ (0.02 s)
&emsp;  Scenario: Cancelling a Started order  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    When sam performs cancel on the order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the order fulfillment_status is "Cancelled"  
&emsp;&emsp;    And the customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Cancelling a Started order
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    8. Derive Item.discount_percent as Formula (1): <function>  
    9. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
    11. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Cancelling a Started order (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3d9d0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,890 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdace20  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,890 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdace20  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,890 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdace20  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,890 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d9d0)   										 - 2026-12-10 16:32:02,891 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d9d0)   										 - 2026-12-10 16:32:02,892 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdace20  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,892 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdace20  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,892 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdace20  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,892 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c9e0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,895 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 32, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bf3af30  session: 0x10bf3c9e0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,895 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 32, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bf3af30  session: 0x10bf3c9e0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,895 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 32, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf3af30  session: 0x10bf3c9e0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,895 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 32, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf3af30  session: 0x10bf3c9e0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,895 - logic_logger - INFO
....Order[32] {Update - Adjusting order: item_count, amount_total} id: 32, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf94390  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,896 - logic_logger - INFO
......Customer[30] {Update - Adjusting customer: balance} id: 30, name: Test 1796949122886281000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf819d0  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,896 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c9e0)   										 - 2026-12-10 16:32:02,896 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c9e0)   										 - 2026-12-10 16:32:02,897 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf94390  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,897 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf94390  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,897 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf94390  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,897 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c6b0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,901 - logic_logger - INFO
..Order[32] {Update - client} id: 32, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad980  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,901 - logic_logger - INFO
..Order[32] {State fulfillment_status: Started --cancel--> Cancelled} id: 32, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad980  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,901 - logic_logger - INFO
....Customer[30] {Update - Adjusting customer: balance} id: 30, name: Test 1796949122886281000, balance:  [150.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bc07550  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,902 - logic_logger - INFO
....Item[33] {Update - Cascading order.fulfillment_status (,...)} id: 33, order_id: 32, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf38f50  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,902 - logic_logger - INFO
....Item[33] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 33, order_id: 32, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf38f50  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,902 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c6b0)   										 - 2026-12-10 16:32:02,902 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c6b0)   										 - 2026-12-10 16:32:02,903 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad980  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,903 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad980  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,903 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad980  session: 0x10bf3c6b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,903 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancel is not allowed once Shipped ✅ (0.03 s)
&emsp;  Scenario: Cancel is not allowed once Shipped  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    And the order is submitted, invoiced, paid and shipped  
&emsp;&emsp;    When sam performs cancel on the order  
&emsp;&emsp;    Then the request is rejected with "not allowed in fulfillment_status Shipped"  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Cancel is not allowed once Shipped
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. RowEvent Order._record_submit() name: record_submit  
    9. RowEvent Order._set_date_shipped() name: set_date_shipped  
  Item  
    10. Derive Item.discount_percent as Formula (1): <function>  
    11. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Cancel is not allowed once Shipped (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bd07680) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,913 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdae750  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,914 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,914 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,914 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07680)   										 - 2026-12-10 16:32:02,915 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07680)   										 - 2026-12-10 16:32:02,915 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,915 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,915 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07680  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,915 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07570) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,918 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 33, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bdca350  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,918 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 33, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bdca350  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,918 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 33, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bdca350  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,918 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 33, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bdca350  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,919 - logic_logger - INFO
....Order[33] {Update - Adjusting order: item_count, amount_total} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,919 - logic_logger - INFO
......Customer[31] {Update - Adjusting customer: balance} id: 31, name: Test 1796949122909927000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bddc750  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,919 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07570)   										 - 2026-12-10 16:32:02,919 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07570)   										 - 2026-12-10 16:32:02,920 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,920 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,920 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdaf2b0  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,920 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c9e0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,924 - logic_logger - INFO
..Order[33] {Update - client} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94050  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,924 - logic_logger - INFO
..Order[33] {State fulfillment_status: Started --submit--> Submitted} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94050  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,924 - logic_logger - INFO
....Item[34] {Update - Cascading order.fulfillment_status (,...)} id: 34, order_id: 33, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf6c4b0  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,925 - logic_logger - INFO
....Item[34] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 34, order_id: 33, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf6c4b0  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,925 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c9e0)   										 - 2026-12-10 16:32:02,925 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c9e0)   										 - 2026-12-10 16:32:02,925 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94050  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,925 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94050  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,925 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94050  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,925 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c5a0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,928 - logic_logger - INFO
..Order[33] {Update - client} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94600  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,928 - logic_logger - INFO
..Order[33] {State payment_status: Unpaid --invoice--> Invoiced} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94600  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,928 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c5a0)   										 - 2026-12-10 16:32:02,928 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c5a0)   										 - 2026-12-10 16:32:02,928 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94600  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,929 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94600  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,929 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94600  session: 0x10bf3c5a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,929 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c270) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,931 - logic_logger - INFO
..Order[33] {Update - client} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94460  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,931 - logic_logger - INFO
..Order[33] {State payment_status: Invoiced --pay--> Paid} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94460  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,931 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,932 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c270)   										 - 2026-12-10 16:32:02,932 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94460  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,932 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94460  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,932 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94460  session: 0x10bf3c270  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,932 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d6a0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,935 - logic_logger - INFO
..Order[33] {Update - client} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf520  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,935 - logic_logger - INFO
..Order[33] {State fulfillment_status: Submitted --ship--> Shipped} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf520  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,935 - logic_logger - INFO
....Customer[31] {Update - Adjusting customer: balance} id: 31, name: Test 1796949122909927000, balance:  [150.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf2bcd0  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,935 - logic_logger - INFO
....Item[34] {Update - Cascading order.fulfillment_status (,...)} id: 34, order_id: 33, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bef54f0  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,936 - logic_logger - INFO
....Item[34] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 34, order_id: 33, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bef54f0  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,936 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d6a0)   										 - 2026-12-10 16:32:02,936 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d6a0)   										 - 2026-12-10 16:32:02,936 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf520  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,936 - logic_logger - INFO
..Order[33] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf520  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,937 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf520  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,937 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 31, CreatedOn: None, date_shipped:  [None-->] 2026-12-10, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, submitted_on: 2026-12-10 16:32:02.924672, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdaf520  session: 0x10bf3d6a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,937 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: An action sent by PATCH (the action attribute) ✅ (0.02 s)
&emsp;  Scenario: An action sent by PATCH (the action attribute)  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    When sam sets the order fulfillment_action to submit  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the order fulfillment_status is "Submitted"  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: A rejected action sent by PATCH is a 400 with the reason ✅ (0.02 s)
&emsp;  Scenario: A rejected action sent by PATCH is a 400 with the reason  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    When sam sets the order fulfillment_action to ship  
&emsp;&emsp;    Then the request is rejected with "action ship is not allowed"  
&emsp;&emsp;    And the order fulfillment_status is "Started"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A rejected action sent by PATCH is a 400 with the reason
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    8. Derive Item.discount_percent as Formula (1): <function>  
    9. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
    11. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: A rejected action sent by PATCH is a 400 with the reason (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bd07570) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,968 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdafad0  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,969 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,969 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,969 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07570)   										 - 2026-12-10 16:32:02,970 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07570)   										 - 2026-12-10 16:32:02,970 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,970 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,970 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdafad0  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,970 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd079b0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,973 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 35, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bf382d0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,973 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 35, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bf382d0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,973 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 35, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf382d0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,973 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 35, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf382d0  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,974 - logic_logger - INFO
....Order[35] {Update - Adjusting order: item_count, amount_total} id: 35, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf94050  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,974 - logic_logger - INFO
......Customer[33] {Update - Adjusting customer: balance} id: 33, name: Test 1796949122964799000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bdeaad0  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,974 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd079b0)   										 - 2026-12-10 16:32:02,975 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd079b0)   										 - 2026-12-10 16:32:02,975 - logic_logger - INFO
....Order[35] {AfterFlush Event} id: 35, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf94050  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,975 - logic_logger - INFO
....Order[35] {AfterFlush Event} id: 35, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf94050  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,975 - logic_logger - INFO
....Order[35] {AfterFlush Event} id: 35, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf94050  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,975 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: State cannot be set directly ✅ (0.02 s)
&emsp;  Scenario: State cannot be set directly  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    When the order fulfillment_status is set directly to Submitted  
&emsp;&emsp;    Then the request is rejected with "use the action submit"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: State cannot be set directly
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
  Item  
    8. Derive Item.discount_percent as Formula (1): <function>  
    9. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
    11. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: State cannot be set directly (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3d370) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,988 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bf94870  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,988 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94870  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,988 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94870  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,988 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d370)   										 - 2026-12-10 16:32:02,989 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d370)   										 - 2026-12-10 16:32:02,989 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94870  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,989 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94870  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,989 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94870  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,989 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3d9d0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:02,992 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 36, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bf6d9f0  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,992 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 36, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bf6d9f0  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,993 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 36, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf6d9f0  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,993 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 36, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf6d9f0  session: 0x10bf3d9d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:02,993 - logic_logger - INFO
....Order[36] {Update - Adjusting order: item_count, amount_total} id: 36, notes: test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf95230  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,993 - logic_logger - INFO
......Customer[34] {Update - Adjusting customer: balance} id: 34, name: Test 1796949122984315000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bd3cc50  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,994 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d9d0)   										 - 2026-12-10 16:32:02,994 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d9d0)   										 - 2026-12-10 16:32:02,995 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf95230  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,995 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf95230  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,995 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: test, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf95230  session: 0x10bf3d9d0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:02,995 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order notes change while Started ✅ (0.01 s)
&emsp;  Scenario: Order notes change while Started  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    When the order notes are changed  
&emsp;&emsp;    Then the request succeeds  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order notes change while Started
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
```
**Logic Log** in Scenario: Order notes change while Started (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3d370) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,006 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bf94870  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,006 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94870  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,006 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94870  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,006 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3d370)   										 - 2026-12-10 16:32:03,007 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3d370)   										 - 2026-12-10 16:32:03,007 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94870  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,007 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94870  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,007 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf94870  session: 0x10bf3d370  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,007 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd067a0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,011 - logic_logger - INFO
..Order[37] {Update - client} id: 37, notes:  [test-->] changed 1796949123009678000, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf95090  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,011 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd067a0)   										 - 2026-12-10 16:32:03,012 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd067a0)   										 - 2026-12-10 16:32:03,012 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes:  [test-->] changed 1796949123009678000, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf95090  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,012 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes:  [test-->] changed 1796949123009678000, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf95090  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,012 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes:  [test-->] changed 1796949123009678000, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf95090  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,012 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submitted order cannot be changed ✅ (0.03 s)
&emsp;  Scenario: Submitted order cannot be changed  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    And sam performs submit on the order  
&emsp;&emsp;    When the order notes are changed  
&emsp;&emsp;    Then the request is rejected with "can be changed only by its actions"  
&emsp;&emsp;    And the Gadget quantity is changed to 2  
&emsp;&emsp;    And the request is rejected with "can be changed only by its actions"  
&emsp;&emsp;    And the order has 1 Widget  
&emsp;&emsp;    And the request is rejected with "can be changed only by its actions"  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submitted order cannot be changed
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. RowEvent Order._record_submit() name: record_submit  
    9. Constraint Order.order_locked  
  Item  
    10. Derive Item.discount_percent as Formula (1): <function>  
    11. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    12. Derive Item.unit_price as Copy(product.unit_price)  
    13. Derive Item.is_green as Copy(product.is_green)  
    14. Constraint Item.item_locked  
```
**Logic Log** in Scenario: Submitted order cannot be changed (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3cf30) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,020 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bf953d0  session: 0x10bf3cf30  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,020 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf953d0  session: 0x10bf3cf30  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,020 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf953d0  session: 0x10bf3cf30  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,020 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3cf30)   										 - 2026-12-10 16:32:03,021 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3cf30)   										 - 2026-12-10 16:32:03,021 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf953d0  session: 0x10bf3cf30  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,021 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf953d0  session: 0x10bf3cf30  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,021 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf953d0  session: 0x10bf3cf30  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,021 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c050) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,024 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 38, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bf6e990  session: 0x10bf3c050  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,024 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 38, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bf6e990  session: 0x10bf3c050  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,024 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 38, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf6e990  session: 0x10bf3c050  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,025 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 38, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf6e990  session: 0x10bf3c050  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,025 - logic_logger - INFO
....Order[38] {Update - Adjusting order: item_count, amount_total} id: 38, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf95570  session: 0x10bf3c050  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,025 - logic_logger - INFO
......Customer[36] {Update - Adjusting customer: balance} id: 36, name: Test 1796949123015921000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf28350  session: 0x10bf3c050  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,025 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c050)   										 - 2026-12-10 16:32:03,026 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c050)   										 - 2026-12-10 16:32:03,026 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf95570  session: 0x10bf3c050  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,026 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf95570  session: 0x10bf3c050  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,026 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf95570  session: 0x10bf3c050  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,026 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd067a0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,030 - logic_logger - INFO
..Order[38] {Update - client} id: 38, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf95160  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,030 - logic_logger - INFO
..Order[38] {State fulfillment_status: Started --submit--> Submitted} id: 38, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf95160  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,031 - logic_logger - INFO
....Item[38] {Update - Cascading order.fulfillment_status (,...)} id: 38, order_id: 38, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bdca350  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,031 - logic_logger - INFO
....Item[38] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 38, order_id: 38, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bdca350  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,031 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd067a0)   										 - 2026-12-10 16:32:03,031 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd067a0)   										 - 2026-12-10 16:32:03,031 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:03.031130, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf95160  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,031 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:03.031130, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf95160  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,032 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:03.031130, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf95160  session: 0x10bd067a0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,032 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07130) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,034 - logic_logger - INFO
..Order[38] {Update - client} id: 38, notes:  [test-->] changed 1796949123033013000, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:03.031130, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf946d0  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,034 - logic_logger - INFO
..Order[38] {Constraint Failure (Order.order_locked): Order 38 is Submitted: it can be changed only by its actions} id: 38, notes:  [test-->] changed 1796949123033013000, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:03.031130, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf946d0  session: 0x10bd07130  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,035 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Order Payment  

&nbsp;
&nbsp;

#### Scenario: Invoice before submit is rejected ✅ (0.02 s)
&emsp;  Scenario: Invoice before submit is rejected  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    When sam performs invoice on the order  
&emsp;&emsp;    Then the request is rejected with "must be Submitted before it is Invoiced"  
&emsp;&emsp;    And the order payment_status is "Unpaid"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Invoice before submit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. Constraint Order.invoice_needs_submitted  
  Item  
    9. Derive Item.discount_percent as Formula (1): <function>  
    10. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Invoice before submit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3c8d0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,050 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bf965b0  session: 0x10bf3c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,050 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf965b0  session: 0x10bf3c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,050 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf965b0  session: 0x10bf3c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,050 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c8d0)   										 - 2026-12-10 16:32:03,052 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c8d0)   										 - 2026-12-10 16:32:03,052 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf965b0  session: 0x10bf3c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,052 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf965b0  session: 0x10bf3c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,052 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf965b0  session: 0x10bf3c8d0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,052 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07570) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,055 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 39, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bef4c30  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,055 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 39, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bef4c30  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,055 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 39, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef4c30  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,056 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 39, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bef4c30  session: 0x10bd07570  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,056 - logic_logger - INFO
....Order[39] {Update - Adjusting order: item_count, amount_total} id: 39, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,056 - logic_logger - INFO
......Customer[37] {Update - Adjusting customer: balance} id: 37, name: Test 1796949123046618000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bef8e50  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,056 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07570)   										 - 2026-12-10 16:32:03,057 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07570)   										 - 2026-12-10 16:32:03,057 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,057 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,057 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bdae750  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,057 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07680) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,061 - logic_logger - INFO
..Order[39] {Update - client} id: 39, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bd07680  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,061 - logic_logger - INFO
..Order[39] {State payment_status: Unpaid --invoice--> Invoiced} id: 39, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status:  [Unpaid-->] Invoiced, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bd07680  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,061 - logic_logger - INFO
..Order[39] {Constraint Failure (Order.invoice_needs_submitted): Order 39 must be Submitted before it is Invoiced (it is Started)} id: 39, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status:  [Unpaid-->] Invoiced, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdae0d0  session: 0x10bd07680  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,061 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Pay before invoice is rejected ✅ (0.05 s)
&emsp;  Scenario: Pay before invoice is rejected  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    And sam performs submit on the order  
&emsp;&emsp;    When sam performs pay on the order  
&emsp;&emsp;    Then the request is rejected with "not allowed in payment_status Unpaid"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Pay before invoice is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. RowEvent Order._record_submit() name: record_submit  
  Item  
    9. Derive Item.discount_percent as Formula (1): <function>  
    10. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Pay before invoice is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bf3df20) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,070 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bf96340  session: 0x10bf3df20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,070 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf96340  session: 0x10bf3df20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,071 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf96340  session: 0x10bf3df20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,071 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3df20)   										 - 2026-12-10 16:32:03,071 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3df20)   										 - 2026-12-10 16:32:03,072 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf96340  session: 0x10bf3df20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,072 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf96340  session: 0x10bf3df20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,072 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bf96340  session: 0x10bf3df20  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,072 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3e140) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,075 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 40, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bf3aad0  session: 0x10bf3e140  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,075 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 40, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bf3aad0  session: 0x10bf3e140  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,075 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 40, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf3aad0  session: 0x10bf3e140  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,075 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 40, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bf3aad0  session: 0x10bf3e140  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,075 - logic_logger - INFO
....Order[40] {Update - Adjusting order: item_count, amount_total} id: 40, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf95cc0  session: 0x10bf3e140  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,075 - logic_logger - INFO
......Customer[38] {Update - Adjusting customer: balance} id: 38, name: Test 1796949123066570000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bf294d0  session: 0x10bf3e140  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,076 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3e140)   										 - 2026-12-10 16:32:03,076 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3e140)   										 - 2026-12-10 16:32:03,077 - logic_logger - INFO
....Order[40] {AfterFlush Event} id: 40, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf95cc0  session: 0x10bf3e140  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,077 - logic_logger - INFO
....Order[40] {AfterFlush Event} id: 40, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf95cc0  session: 0x10bf3e140  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,077 - logic_logger - INFO
....Order[40] {AfterFlush Event} id: 40, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf95cc0  session: 0x10bf3e140  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,077 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3c9e0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,080 - logic_logger - INFO
..Order[40] {Update - client} id: 40, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94940  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,081 - logic_logger - INFO
..Order[40] {State fulfillment_status: Started --submit--> Submitted} id: 40, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94940  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,104 - logic_logger - INFO
....Item[40] {Update - Cascading order.fulfillment_status (,...)} id: 40, order_id: 40, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf3b7f0  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,105 - logic_logger - INFO
....Item[40] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 40, order_id: 40, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bf3b7f0  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,105 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3c9e0)   										 - 2026-12-10 16:32:03,105 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3c9e0)   										 - 2026-12-10 16:32:03,106 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:03.104892, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94940  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,106 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:03.104892, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94940  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,106 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:03.104892, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf94940  session: 0x10bf3c9e0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,106 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submitted order is invoiced and paid ✅ (0.03 s)
&emsp;  Scenario: Submitted order is invoiced and paid  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    And sam performs submit on the order  
&emsp;&emsp;    When sam performs invoice on the order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the order payment_status is "Invoiced"  
&emsp;&emsp;    And sam performs pay on the order  
&emsp;&emsp;    And the order payment_status is "Paid"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submitted order is invoiced and paid
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. RowEvent Order._clear_action() name: payment_status_action_clear  
    3. RowEvent Order._clear_action() name: fulfillment_status_action_clear  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.item_count as Count(Item Where  - None)  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    7. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True))  
    8. RowEvent Order._record_submit() name: record_submit  
  Item  
    9. Derive Item.discount_percent as Formula (1): <function>  
    10. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    11. Derive Item.unit_price as Copy(product.unit_price)  
    12. Derive Item.is_green as Copy(product.is_green)  
```
**Logic Log** in Scenario: Submitted order is invoiced and paid (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10bd07130) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,117 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: None, green_quantity: None  row: 0x10bdaf930  session: 0x10bd07130  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,117 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status item_count green_quantity } id: None, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf930  session: 0x10bd07130  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,117 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: None, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf930  session: 0x10bd07130  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,118 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07130)   										 - 2026-12-10 16:32:03,118 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07130)   										 - 2026-12-10 16:32:03,119 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf930  session: 0x10bd07130  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,119 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf930  session: 0x10bd07130  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,119 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 0, green_quantity: 0  row: 0x10bdaf930  session: 0x10bd07130  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,119 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd079b0) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,122 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 41, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: None  row: 0x10bdc9630  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,122 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 41, product_id: 1, quantity: 1, amount: None, unit_price: None, is_green: None, discount_percent: 0  row: 0x10bdc9630  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,122 - logic_logger - INFO
..Item[None] {copy_rules for role: product - is_green, unit_price} id: None, order_id: 41, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bdc9630  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,123 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 41, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0  row: 0x10bdc9630  session: 0x10bd079b0  ins_upd_dlt: ins, initial: ins - 2026-12-10 16:32:03,123 - logic_logger - INFO
....Order[41] {Update - Adjusting order: item_count, amount_total} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf96680  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,123 - logic_logger - INFO
......Customer[39] {Update - Adjusting customer: balance} id: 39, name: Test 1796949123113210000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10bef87d0  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,123 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd079b0)   										 - 2026-12-10 16:32:03,124 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd079b0)   										 - 2026-12-10 16:32:03,124 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf96680  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,124 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf96680  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,124 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count:  [0-->] 1, green_quantity: 0  row: 0x10bf96680  session: 0x10bd079b0  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,124 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3e360) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,128 - logic_logger - INFO
..Order[41] {Update - client} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf95b20  session: 0x10bf3e360  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,128 - logic_logger - INFO
..Order[41] {State fulfillment_status: Started --submit--> Submitted} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on: None, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf95b20  session: 0x10bf3e360  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,129 - logic_logger - INFO
....Item[41] {Update - Cascading order.fulfillment_status (,...)} id: 41, order_id: 41, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bc56530  session: 0x10bf3e360  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,129 - logic_logger - INFO
....Item[41] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 41, order_id: 41, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, is_green: False, discount_percent: 0.0000  row: 0x10bc56530  session: 0x10bf3e360  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,129 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3e360)   										 - 2026-12-10 16:32:03,129 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3e360)   										 - 2026-12-10 16:32:03,129 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:03.129036, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf95b20  session: 0x10bf3e360  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,129 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:03.129036, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf95b20  session: 0x10bf3e360  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,129 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, submitted_on:  [None-->] 2026-12-10 16:32:03.129036, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf95b20  session: 0x10bf3e360  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,129 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bf3df20) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,132 - logic_logger - INFO
..Order[41] {Update - client} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, submitted_on: 2026-12-10 16:32:03.129036, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf96750  session: 0x10bf3df20  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,132 - logic_logger - INFO
..Order[41] {State payment_status: Unpaid --invoice--> Invoiced} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:03.129036, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf96750  session: 0x10bf3df20  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,133 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bf3df20)   										 - 2026-12-10 16:32:03,133 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bf3df20)   										 - 2026-12-10 16:32:03,133 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:03.129036, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf96750  session: 0x10bf3df20  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,133 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:03.129036, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf96750  session: 0x10bf3df20  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,133 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, submitted_on: 2026-12-10 16:32:03.129036, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bf96750  session: 0x10bf3df20  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,133 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10bd07570) (sqlalchemy before_flush)			 - 2026-12-10 16:32:03,138 - logic_logger - INFO
..Order[41] {Update - client} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, submitted_on: 2026-12-10 16:32:03.129036, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,138 - logic_logger - INFO
..Order[41] {State payment_status: Invoiced --pay--> Paid} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:03.129036, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,139 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10bd07570)   										 - 2026-12-10 16:32:03,139 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10bd07570)   										 - 2026-12-10 16:32:03,139 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:03.129036, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,139 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:03.129036, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,139 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, submitted_on: 2026-12-10 16:32:03.129036, discount_approved: False, approved_by: None, approved_on: None, item_count: 1, green_quantity: 0  row: 0x10bdad090  session: 0x10bd07570  ins_upd_dlt: upd, initial: upd - 2026-12-10 16:32:03,139 - logic_logger - INFO

```
</details>

&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/basic_demo_states/test/api_logic_server_behave/behave_run.py completed at December 10, 2026 16:32:03  
Behave run time: 1.178 s  


&nbsp;
&nbsp;

## Provenance

| | |
|---|---|
| Generated | December 10, 2026 16:32 |
| Generator | `requirements_traceability_report.py` 2.25 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 a19673a13fa0) |
| Tests last ran | December 10, 2026 16:32 |
| Project | basic_demo_states |
| Project created | December 10, 2026 11:39:55 |
| Requirement files read | `docs/requirements/app_integration/requirements.md` (sha256 85993239)<br>`docs/requirements/check_credit/requirements.md` (sha256 c9af087e)<br>`docs/requirements/order_fulfillment/requirements.md` (sha256 3cc6d23f)<br>`docs/requirements/order_payment/requirements.md` (sha256 c49487f3) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

