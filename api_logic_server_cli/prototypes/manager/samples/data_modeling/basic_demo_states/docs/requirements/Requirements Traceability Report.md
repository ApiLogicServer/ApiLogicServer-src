# Requirements Traceability Report

This report shows requirements, the rules created from them, and the tests created from those rules.

This project began as natural-language requirements, fleshed out by AI into a running system of business rules that are *executable documentation*. This report is how you govern the result.

A governable system is one you can **read**, **trust**, and **maintain**: each requirement is listed beside the rules that implement it (*read*); the tests and logic logs show those rules running (*trust*); re-run it after any change and it flags the gaps — an untested requirement, an untraced rule, a channel no test checks (*maintain*).

It is generated from the project's own files, nothing written by hand, so it is as current as the last run and covers the whole project, not a sample. Open **Background** (below the summary) for what the terms mean, how to read the report, and what it can and can't tell you.


**Project:** basic_demo_states &nbsp;|&nbsp; **Generated:** December 10, 2026 10:41 &nbsp;|&nbsp; **Rules:** 22 &nbsp;|&nbsp; **Test scenarios:** none defined &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.25


&nbsp;
&nbsp;

## At a Glance

**⚠ 5 requirement(s), all implemented; 0 tested (gap: Check Credit, App Integration (Placing Orders), App Integration, order_fulfillment, order_payment); no test run found.**

| | |
|---|---|
| Requirements | 5 (5 implemented) |
| Tested | 0 of 5 - gap: Check Credit, App Integration (Placing Orders), App Integration, order_fulfillment, order_payment |
| Last test run | none found |
| Rules | 22 (17 declarative, 0 Python functions, 5 Python events) |
| Security | enabled (Keycloak provider); 10 role(s), 0 row-level grant(s) |
| Messages and APIs | 0 Kafka topic(s) in, 1 out; 0 HTTP endpoint(s) |
| Kafka | simulated, no broker: messages are tested through /consume_debug; live delivery not verified |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._

**About this project** _(from [readme_standard.md](../../readme_standard.md))_

This is the basic_demo order system with an Order that moves through two sets of states: fulfillment (Started, Discount Review, Submitted, Shipped, Cancelled) and payment (Unpaid, Invoiced, Paid). A button sets `Order.action` (Submit, Approve Discount, Reject Discount, Ship, Cancel, Invoice, Pay); the rules move the state, record when it was submitted and who approved it, and check each move: an Order needs an Item to be submitted, more than 10 green units send it to Discount Review, only a manager may approve or reject the discount, it must be Paid to ship, and once submitted it cannot be edited. The Check Credit rules keep the Customer's balance (unshipped, not cancelled Orders) within the credit limit, with approved green Items at 10% off; shipping publishes the Order to Kafka.

See [project_creation_report.md](../../docs/requirements/project_creation_report.md) and [project_creation_prompt.md](../../docs/requirements/project_creation_prompt.md) for how this was built.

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
| Requirements | 5 |
| Implemented (at least one file) | 5 of 5 |
| Tested (at least one scenario) | 0 of 5 - gap: Check Credit, App Integration (Placing Orders), App Integration, order_fulfillment, order_payment |
| Processes | 1: Order To Cash |
| Use cases | 2: Place Order, Order To Cash |
| Implementation not traced to a requirement | `security/declare_security.py` |
| Tests not traced to a requirement | none |
| Test results | no test run found |
| Rules seen in a scenario's log | no test run found |

_Test results are as current as the last run (see the header). A gap is any requirement with no implementation or no test._

<details markdown>
<summary>How to read this table</summary>

Test results are read from `logs/behave.log`, so they are only as current as that run. Not recorded here: which version of a requirement the code was built against, and which clause of a requirement a given rule serves.

</details>



&nbsp;

### Traceability matrix

| Process | Use case | Requirement | Implemented by | Rules | Tests |
|---|---|---|---|---|---|
| Order To Cash | Place Order | Check Credit | [logic/logic_discovery/order_to_cash/place_order/check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) | 5 | ⚠ none defined |
| - | Order To Cash | App Integration (Placing Orders) | [logic/logic_discovery/order_to_cash/app_integration.py](../../logic/logic_discovery/order_to_cash/app_integration.py) | 1 | ⚠ none defined |
| - | Order To Cash | App Integration | [logic/logic_discovery/order_to_cash/app_integration.py](../../logic/logic_discovery/order_to_cash/app_integration.py) | 1 | ⚠ none defined |
| - | Order To Cash | order_fulfillment | [logic/logic_discovery/order_to_cash/order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) | 13 | ⚠ none defined |
| - | Order To Cash | order_payment | [logic/logic_discovery/order_to_cash/order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py) | 2 | ⚠ none defined |


&nbsp;

### Rule coverage by tests

No test run found, so rule coverage cannot be shown. Run the tests (see Tests and Results) and regenerate this report.


&nbsp;

### Requirements in detail

**22 rules** in 5 files: 17 declarative (sum, count, copy, formula and constraint expressions), 0 backed by a Python function, 5 events (Python).

_Declarative rules are read straight from their declarations. Functions and events are Python code, so for those the report shows the docstring — it does not analyze the code._

Each requirement is followed by the rules and handlers in the files that implement it. Logic diagrams are shown (click to expand) where they exist.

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

Tests: none defined

```
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the unshipped Order amount_total, excluding Cancelled Orders
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price, less the Item's discount percent
    5. The Item unit_price is copied from the Product unit_price

Order Fulfillment: an Order moves through fulfillment states, by actions (buttons on the Order form)
    1. A new Order is Started.
    2. Submit: a Started Order goes to Discount Review if it has more than 10 units of green Products, otherwise to Submitted.
       The Order must have at least one Item. Record when it was submitted.
    3. Approve Discount: a Discount Review Order goes to Submitted, and its green Items get a discount percent of 10.
       Only a manager may approve. Record who approved it (the user name) and when.
    4. Reject Discount: a Discount Review Order goes to Submitted, at full price. Only a manager may reject.
    5. Ship: a Submitted Order goes to Shipped, and sets date_shipped. It must be Paid first.
    6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.
    7. Once Submitted, the Order and its Items cannot be changed, except by these actions.

Order Payment: an Order moves through payment states, by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced. It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Customer: balance <= credit_limit` | constraint | declarative | Error: Customer balance ({row.balance}) exceeds credit limit ({row.credit_limit}) | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None and fulfillment_status != 'Cancelled'` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Order.amount_total = sum(Item.amount)` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
| `Item.amount = round2(D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100)` | formula | declarative |  | [check_credit.py](../../logic/logic_discovery/order_to_cash/place_order/check_credit.py) |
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
2. `amount = round2(D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100)`<br>
3. `amount_total = sum(amount)`<br>
4. `balance = sum(amount_total where date_shipped, fulfillment_status)`<br>
5. constraint: `Customer`<br>
1. The Customer's balance is less than the credit limit<br>
2. The Customer's balance is the sum of the unshipped Order amount_total, excluding Cancelled Orders<br>
3. The Order's amount_total is the sum of the Item amount<br>
4. The Item amount is the quantity * unit_price, less the Item's discount percent<br>
5. The Item unit_price is copied from the Product unit_price

</td>
</tr></table>

</details>

#### App Integration (Placing Orders)

Use case: Order To Cash

Tests: none defined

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

#### App Integration

Use case: Order To Cash

Tests: none defined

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

Tests: none defined

```
Process: Order to Cash

Order Fulfillment: an Order moves through fulfillment states, by actions (buttons on the Order form)
    1. A new Order is Started.
    2. Submit: a Started Order goes to Discount Review if it has more than 10 units of green Products, otherwise to Submitted.
       The Order must have at least one Item. Record when it was submitted.
    3. Approve Discount: a Discount Review Order goes to Submitted, and its green Items get a discount percent of 10.
       Only a manager may approve. Record who approved it (the user name) and when.
    4. Reject Discount: a Discount Review Order goes to Submitted, at full price. Only a manager may reject.
    5. Ship: a Submitted Order goes to Shipped, and sets date_shipped. It must be Paid first.
    6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.
    7. Once Submitted, the Order and its Items cannot be changed, except by these actions.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Rule.state(column=Order.fulfillment_status, action="fulfillment_action", transitions=FulfillmentTransition, conditions={"green": lambda row,` | state | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item.green = copy of Product.green` | copy | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.green_quantity = sum(Item.quantity) where green == 'yes'` | sum | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.item_count = count(Item)` | count | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: item_count > 0` | constraint | declarative | Error: An Order must have at least one Item to be submitted | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.early_row_event → _record_submitted()` | early_row_event | event (Python) | Order event: records when the Order was submitted (it entered Discount Review or Submitted). | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: _current_user_is_manager()` | constraint | declarative | Error: Only a manager may approve or reject a discount | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.early_row_event → _approve_discount()` | early_row_event | event (Python) | Order event: Approve Discount records the approver and when, and sets the green discount percent (from SysConfig). | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item.discount_percent = order.green_discount_percent if green == 'yes' else 0` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: payment_status == 'Paid'` | constraint | declarative | Error: An Order must be Paid before it is Shipped (payment is {row.payment_status}) | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.early_row_event → _set_date_shipped()` | early_row_event | event (Python) | Order event: Ship sets date_shipped (which takes the Order out of the Customer's balance). | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: logic_row.is_inserted() or logic_row.old_row.fulfillment_status == 'Started' or not logic_row.are_attributes_changed([Order.notes, Order.customer_id, Order.item_count])` | constraint | declarative | Error: Order {row.id} is {row.fulfillment_status}: it can be changed only by its actions | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item: order is None or order.fulfillment_status == 'Started' or (not logic_row.is_inserted() and not logic_row.are_attributes_changed([Item.quantity, Item.product_id, Item.order_id]))` | constraint | declarative | Error: Items cannot be added or changed once the Order is submitted | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |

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

<details markdown>
<summary>Logic diagram: order_fulfillment</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: order_fulfillment](order_fulfillment/logic_diagrams/logic_diagram_order_fulfillment.svg)

</td>
<td width="35%">

**Rules**

1. `green = copy(green)`<br>
2. `discount_percent = order.green_discount_percent if green == 'yes' else 0`<br>
3. `green_quantity = sum(quantity where green)`<br>
4. `item_count = count(Item)`<br>
5. constraint: `Order`<br>
6. constraint: `Item`<br>
7. `Order` → `_record_submitted` (early) — Order event: records when the Order was submitted (it entered Discount Review or Submitted).<br>
8. `Order` → `_approve_discount` (early) — Order event: Approve Discount records the approver and when, and sets the green discount percent (from SysConfig).<br>
9. `Order` → `_set_date_shipped` (early) — Order event: Ship sets date_shipped (which takes the Order out of the Customer's balance).<br>
1. A new Order is Started.<br>
2. Submit: a Started Order goes to Discount Review if it has more than 10 units of green Products, otherwise to Submitted.<br>
3. Approve Discount: a Discount Review Order goes to Submitted, and its green Items get a discount percent of 10.<br>
4. Reject Discount: a Discount Review Order goes to Submitted, at full price. Only a manager may reject.<br>
5. Ship: a Submitted Order goes to Shipped, and sets date_shipped. It must be Paid first.<br>
6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.<br>
7. Once Submitted, the Order and its Items cannot be changed, except by these actions.

</td>
</tr></table>

</details>

#### order_payment

Use case: Order To Cash

Tests: none defined

```
Process: Order to Cash

Order Payment: an Order moves through payment states, by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced. It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Rule.state(column=Order.payment_status, action="payment_action", transitions=PaymentTransition)` | state | declarative |  | [order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py) |
| `Order: fulfillment_status == 'Submitted'` | constraint | declarative | Error: An Order must be Submitted before it is Invoiced (fulfillment is {row.fulfillment_status}) | [order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py) |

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

1. constraint: `Order`<br>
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
| Item | green | copy | `Item.green = copy of Product.green` |
| Order | green_quantity | sum | `Order.green_quantity = sum(Item.quantity) where green == 'yes'` |
| Order | item_count | count | `Order.item_count = count(Item)` |
| Item | discount_percent | formula | `Item.discount_percent = order.green_discount_percent if green == 'yes' else 0` |
| Customer | balance | sum | `Customer.balance = sum(Order.amount_total) where date_shipped is None and fulfillment_status != 'Cancelled'` |
| Order | amount_total | sum | `Order.amount_total = sum(Item.amount)` |
| Item | amount | formula | `Item.amount = round2(D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100)` |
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
| ⬅ out | Kafka | `order_shipping` | ⚠ no test mentions it | Order.after_flush_row_event → kafka_producer.send_row_to_kafka() - (no docstring) |  |  | App Integration (Placing Orders); App Integration |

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

**No tests defined yet.** Everything above is generated from the project's rules, data model, security declarations and integration files, so it is complete without a test run. Add tests, then regenerate this report to see each scenario with the rules it exercised.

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
<summary>How to create tests, and run them</summary>

**1. Have AI create them.** This project's context tells your AI assistant how (`.github/copilot-instructions.md`, `docs/training/testing.md`). Just say:

```

create tests from rules

```

The assistant reads `database/models.py`, the logic files and the custom APIs, then writes `.feature` files and step implementations under `test/api_logic_server_behave/features/`. Then say `run the tests` and `run the requirements traceability report` and the assistant does both.

Or, to have each requirement's tests linked in the Tests column above (it matches on `Feature:` name), say which names to use:

```

create tests from rules, one Feature per requirement, named exactly:
- Check Credit
- App Integration (Placing Orders)
- App Integration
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

## Provenance

| | |
|---|---|
| Generated | December 10, 2026 10:41 |
| Generator | `requirements_traceability_report.py` 2.25 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 a19673a13fa0) |
| Tests last ran | no test run found |
| Project | basic_demo_states |
| Project created | December 09, 2026 11:39:29 |
| Requirement files read | `docs/requirements/app_integration/requirements.md` (sha256 753c0cfb)<br>`docs/requirements/basic_demo_states/requirements.md` (sha256 4a5bd739)<br>`docs/requirements/check_credit/requirements.md` (sha256 70c15edf)<br>`docs/requirements/order_fulfillment/requirements.md` (sha256 67bc14ef)<br>`docs/requirements/order_payment/requirements.md` (sha256 5f5ecec8) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

