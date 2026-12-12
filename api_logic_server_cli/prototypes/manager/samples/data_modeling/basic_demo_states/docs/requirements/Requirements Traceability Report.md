# Requirements Traceability Report

This report shows requirements, the rules created from them, and the tests created from those rules.

This project began as natural-language requirements, fleshed out by AI into a running system of business rules that are *executable documentation*. This report is how you govern the result.

A governable system is one you can **read**, **trust**, and **maintain**: each requirement is listed beside the rules that implement it (*read*); the tests and logic logs show those rules running (*trust*); re-run it after any change and it flags the gaps — an untested requirement, an untraced rule, a channel no test checks (*maintain*).

It is generated from the project's own files, nothing written by hand, so it is as current as the last run and covers the whole project, not a sample. Open **Background** (below the summary) for what the terms mean, how to read the report, and what it can and can't tell you.


**Project:** basic_demo_states &nbsp;|&nbsp; **Generated:** December 11, 2026 18:20 &nbsp;|&nbsp; **Rules:** 27 &nbsp;|&nbsp; **Test scenarios:** 37 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.27

**Last test run:** December 11, 2026 18:20, took 1.3 s (0m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance

**✅ 4 requirement(s), all implemented; 4 tested; 37 of 37 scenarios passed; last run 0m ago.**

| | |
|---|---|
| Requirements | 4 (4 implemented) |
| Tested | 4 of 4 |
| Last test run | ✅ 37 passed, 0 failed (December 11, 2026 18:20, 0m ago); took 1.3 s |
| Rules | 27 (25 declarative, 0 Python functions, 2 Python events) |
| Rules shown running in a test log | 26 of 27 |
| Security | enabled (Keycloak provider); 10 role(s), 0 row-level grant(s) |
| Messages and APIs | 0 Kafka topic(s) in, 1 out; 0 HTTP endpoint(s) |
| Kafka | simulated, no broker: messages are tested through /consume_debug; live delivery not verified |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._

**About this project** _(from [readme.md](../../readme.md))_

Many documents are edited for a while, then something makes them count: submit, approve, ship. This sample shows that
pattern with an Order, in two independent states:

- **Fulfillment:** Started → (Discount Review) → Submitted → Shipped, or Cancelled.
- **Payment:** Unpaid → Invoiced → Paid.

Every change of state is **validated**: the rules compare the proposed new state with the old one, and with any
conditions, and reject a change that is not allowed. There are two ways to propose one:

- **Set the state** (the basic form): a change from Started to Submitted is accepted only if there is such a transition.
- **Press an action** (this sample's main form): the user names what they want to do (Submit), and the rules compute the
  next state, which can depend on the data.

Either way, the same transitions govern it.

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
| Test results (last run) | ✅ 37 passed, 0 failed; took 1.3 s |
| Scenarios with a logic log | 34 of 37 |
| Rules seen in at least one scenario's log | 26 of 27 (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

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
| - | Order To Cash | order_fulfillment | [logic/logic_discovery/order_to_cash/order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) | 18 | ✅ 23 scenario(s): 23 passed |
| - | Order To Cash | order_payment | [logic/logic_discovery/order_to_cash/order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py) | 2 | ✅ 3 scenario(s): 3 passed |


&nbsp;

### Rule coverage by tests

| Rule | Requirement | Seen in |
|---|---|---|
| `Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when fulfillment_status == 'Shipped']` | App Integration | 34: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +31 more |
| `Rule.state(column=Order.fulfillment_status, action="fulfillment_action", transitions=SysFulfillmentTransition, conditions={"green": lambda r` | order_fulfillment | 16: Shipped order is published to Kafka; Shipping an order removes it from the balance; Submit needs at least one item; +13 more |
| `Item.green = copy of Product.green` | order_fulfillment | 31: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +28 more |
| `Order.green_quantity = sum(Item.quantity) where green == True` | order_fulfillment | 31: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +28 more |
| `Order.item_count = count(Item)` | order_fulfillment | 31: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +28 more |
| `Order: item_count > 0` | order_fulfillment | 7: Submit needs at least one item; Only a manager may approve the discount; Shipping before payment is rejected; +4 more |
| `Order.date_submitted = datetime.now() set on fulfillment_action == 'submit'` | order_fulfillment | 34: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +31 more |
| `Order: Security.current_user_has_role('manager')` | order_fulfillment | 7: Submit needs at least one item; Only a manager may approve the discount; Shipping before payment is rejected; +4 more |
| `Order.approved_by = Security.current_user_name() set on fulfillment_action == 'approve_discount'` | order_fulfillment | 34: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +31 more |
| `Order.date_approved = datetime.now() set on fulfillment_action == 'approve_discount'` | order_fulfillment | 34: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +31 more |
| `Order.discount_percent = SysConfig.current().green_discount_percent set on fulfillment_action == 'approve_discount'` | order_fulfillment | 34: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +31 more |
| `Order: fulfillment_action == 'approve_discount' or (not discount_percent if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.discount_percent]))` | order_fulfillment | 7: Submit needs at least one item; Only a manager may approve the discount; Shipping before payment is rejected; +4 more |
| `Item.discount_percent = order.discount_percent if green == True else Decimal(0)` | order_fulfillment | 31: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +28 more |
| `Item: discount_percent == (order.discount_percent if green == True else 0)` | order_fulfillment | 1: Submitted order cannot be changed |
| `Order: payment_status == 'Paid'` | order_fulfillment | 7: Submit needs at least one item; Only a manager may approve the discount; Shipping before payment is rejected; +4 more |
| `Order.date_shipped = date.today() set on fulfillment_status == 'Shipped'` | order_fulfillment | 34: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +31 more |
| `Order: fulfillment_action == 'ship' or (not date_shipped if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.date_shipped]))` | order_fulfillment | 7: Submit needs at least one item; Only a manager may approve the discount; Shipping before payment is rejected; +4 more |
| `Order: logic_row.is_inserted() or logic_row.old_row.fulfillment_status == 'Started' or not logic_row.are_attributes_changed([Order.notes, Order.customer_id, Order.CreatedOn, Order.item_count])` | order_fulfillment | 7: Submit needs at least one item; Only a manager may approve the discount; Shipping before payment is rejected; +4 more |
| `Item: order.fulfillment_status == 'Started' or (not logic_row.is_inserted() and not logic_row.are_attributes_changed([Item.quantity, Item.product_id, Item.order_id]))` | order_fulfillment | 1: Submitted order cannot be changed |
| `Rule.state(column=Order.payment_status, action="payment_action", transitions=SysPaymentTransition)` | order_payment | 6: Shipped order is published to Kafka; Shipping an order removes it from the balance; Paid order ships; +3 more |
| `Order: fulfillment_status == 'Submitted'` | order_payment | 7: Submit needs at least one item; Only a manager may approve the discount; Shipping before payment is rejected; +4 more |
| `Customer: balance <= credit_limit` | Check Credit | 1: Order over credit is rejected |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None and fulfillment_status != 'Cancelled'` | Check Credit | 34: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +31 more |
| `Order.amount_total = sum(Item.amount)` | Check Credit | 31: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +28 more |
| `Item.amount = round2(D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100)` | Check Credit | 31: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +28 more |
| `Item.unit_price = copy of Product.unit_price` | Check Credit | 31: Shipped order is published to Kafka; Unshipped order change is not published; Order within credit is accepted; +28 more |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |

_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**27 rules** in 5 files: 25 declarative (sum, count, copy, formula and constraint expressions), 0 backed by a Python function, 2 events (Python).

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
| `Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when fulfillment_status == 'Shipped']` | after_flush_row_event | event (Python) | (no docstring) | [app_integration.py](../../logic/logic_discovery/order_to_cash/app_integration.py) |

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

Tests: ✅ 23 scenario(s): 23 passed

```
Process: Order to Cash

Order Fulfillment: an Order transitions through fulfillment states, by actions (buttons on the Order form)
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
| `Rule.state(column=Order.fulfillment_status, action="fulfillment_action", transitions=SysFulfillmentTransition, conditions={"green": lambda r` | state | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item.green = copy of Product.green` | copy | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.green_quantity = sum(Item.quantity) where green == True` | sum | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.item_count = count(Item)` | count | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: item_count > 0` | constraint | declarative | Error: Order {row.id} must have at least one Item to be submitted | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.date_submitted = datetime.now() set on fulfillment_action == 'submit'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: Security.current_user_has_role('manager')` | constraint | declarative | Error: Only a manager may approve or reject a discount | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.approved_by = Security.current_user_name() set on fulfillment_action == 'approve_discount'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.date_approved = datetime.now() set on fulfillment_action == 'approve_discount'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.discount_percent = SysConfig.current().green_discount_percent set on fulfillment_action == 'approve_discount'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: fulfillment_action == 'approve_discount' or (not discount_percent if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.discount_percent]))` | constraint | declarative | Error: Order {row.id}: the discount is set only by Approve Discount | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item.discount_percent = order.discount_percent if green == True else Decimal(0)` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item: discount_percent == (order.discount_percent if green == True else 0)` | constraint | declarative | Error: Item {row.id}: the discount follows its Order (set only by Approve Discount) | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: payment_status == 'Paid'` | constraint | declarative | Error: Order {row.id} must be Paid before it is Shipped (it is {row.payment_status}) | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order.date_shipped = date.today() set on fulfillment_status == 'Shipped'` | formula | declarative |  | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: fulfillment_action == 'ship' or (not date_shipped if logic_row.is_inserted() else not logic_row.are_attributes_changed([Order.date_shipped]))` | constraint | declarative | Error: Order {row.id}: date_shipped is set only by Ship | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Order: logic_row.is_inserted() or logic_row.old_row.fulfillment_status == 'Started' or not logic_row.are_attributes_changed([Order.notes, Order.customer_id, Order.CreatedOn, Order.item_count])` | constraint | declarative | Error: Order {row.id} is {row.fulfillment_status}: it can be changed only by its actions | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |
| `Item: order.fulfillment_status == 'Started' or (not logic_row.is_inserted() and not logic_row.are_attributes_changed([Item.quantity, Item.product_id, Item.order_id]))` | constraint | declarative | Error: Item {row.id}: its Order is {row.order.fulfillment_status}, so its Items can be changed only by its actions | [order_fulfillment.py](../../logic/logic_discovery/order_to_cash/order_fulfillment.py) |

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
2. `date_submitted = datetime.now() set on fulfillment_action == 'submit'`<br>
3. `approved_by = Security.current_user_name() set on fulfillment_action == 'approve_discount'`<br>
4. `date_approved = datetime.now() set on fulfillment_action == 'approve_discount'`<br>
5. `discount_percent = models.SysConfig.current().green_discount_percent set on fulfillment_action == 'approve_discount'`<br>
6. `discount_percent = order.discount_percent if green == True else Decimal(0)`<br>
7. `date_shipped = date.today() set on fulfillment_status == 'Shipped'`<br>
8. `fulfillment_status = state(fulfillment_action, SysFulfillmentTransition) [green]`<br>
9. `green_quantity = sum(quantity where green)`<br>
10. `item_count = count(Item)`<br>
11. constraint: `Order`<br>
12. constraint: `Item`<br>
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
Process: Order to Cash

Order Payment: an Order transitions through payment states, by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced. It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Rule.state(column=Order.payment_status, action="payment_action", transitions=SysPaymentTransition)` | state | declarative |  | [order_payment.py](../../logic/logic_discovery/order_to_cash/order_payment.py) |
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

1. `payment_status = state(payment_action, SysPaymentTransition)`<br>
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
| Item | green | copy | `Item.green = copy of Product.green` |
| Order | green_quantity | sum | `Order.green_quantity = sum(Item.quantity) where green == True` |
| Order | item_count | count | `Order.item_count = count(Item)` |
| Order | date_submitted | formula | `Order.date_submitted = datetime.now() set on fulfillment_action == 'submit'` |
| Order | approved_by | formula | `Order.approved_by = Security.current_user_name() set on fulfillment_action == 'approve_discount'` |
| Order | date_approved | formula | `Order.date_approved = datetime.now() set on fulfillment_action == 'approve_discount'` |
| Order | discount_percent | formula | `Order.discount_percent = SysConfig.current().green_discount_percent set on fulfillment_action == 'approve_discount'` |
| Item | discount_percent | formula | `Item.discount_percent = order.discount_percent if green == True else Decimal(0)` |
| Order | date_shipped | formula | `Order.date_shipped = date.today() set on fulfillment_status == 'Shipped'` |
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
| ⬅ out | Kafka | `order_shipping` | ⚠ message checked in the log, not on the topic | Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when fulfillment_status == 'Shipped'] - (no docstring) |  |  | App Integration |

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

**✅ 37 scenario(s): 37 passed, 0 failed; took 1.3 s** (from the last run, `logs/behave.log`).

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

#### Scenario: Shipped order is published to Kafka ✅ (0.08 s)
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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Shipped order is published to Kafka (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ddfe5d0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,719 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10dcef110  session: 0x10ddfe5d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,719 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10dcef110  session: 0x10ddfe5d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,719 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10dcef110  session: 0x10ddfe5d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,719 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ddfe5d0)   										 - 2026-12-11 18:19:59,721 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ddfe5d0)   										 - 2026-12-11 18:19:59,722 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10dcef110  session: 0x10ddfe5d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,722 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10dcef110  session: 0x10ddfe5d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,722 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10dcef110  session: 0x10ddfe5d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,722 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10de0fe10) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,731 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 7, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e0ce210  session: 0x10de0fe10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,731 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 7, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e0ce210  session: 0x10de0fe10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,731 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 7, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e0ce210  session: 0x10de0fe10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,732 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 7, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e0ce210  session: 0x10de0fe10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,732 - logic_logger - INFO
....Order[7] {Update - Adjusting order: item_count, amount_total} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0e9bf0  session: 0x10de0fe10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,732 - logic_logger - INFO
......Customer[6] {Update - Adjusting customer: balance} id: 6, name: Test 1797041999680015000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e150150  session: 0x10de0fe10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,733 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10de0fe10)   										 - 2026-12-11 18:19:59,734 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10de0fe10)   										 - 2026-12-11 18:19:59,735 - logic_logger - INFO
....Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0e9bf0  session: 0x10de0fe10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,735 - logic_logger - INFO
....Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0e9bf0  session: 0x10de0fe10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,735 - logic_logger - INFO
....Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0e9bf0  session: 0x10de0fe10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,735 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10de04cb0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,739 - logic_logger - INFO
..Order[7] {Update - client} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea270  session: 0x10de04cb0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,739 - logic_logger - INFO
..Order[7] {State fulfillment_status: Started --submit--> Submitted} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea270  session: 0x10de04cb0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,740 - logic_logger - INFO
..Order[7] {Formula date_submitted} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea270  session: 0x10de04cb0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,740 - logic_logger - INFO
....Item[10] {Update - Cascading order.fulfillment_status (,...)} id: 10, order_id: 7, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e178af0  session: 0x10de04cb0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,741 - logic_logger - INFO
....Item[10] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 10, order_id: 7, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e178af0  session: 0x10de04cb0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,741 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10de04cb0)   										 - 2026-12-11 18:19:59,741 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10de04cb0)   										 - 2026-12-11 18:19:59,741 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea270  session: 0x10de04cb0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,741 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea270  session: 0x10de04cb0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,741 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea270  session: 0x10de04cb0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,741 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0729c0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,744 - logic_logger - INFO
..Order[7] {Update - client} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,744 - logic_logger - INFO
..Order[7] {State payment_status: Unpaid --invoice--> Invoiced} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,745 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0729c0)   										 - 2026-12-11 18:19:59,745 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0729c0)   										 - 2026-12-11 18:19:59,745 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,745 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,745 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,745 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e073680) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,748 - logic_logger - INFO
..Order[7] {Update - client} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eaea0  session: 0x10e073680  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,748 - logic_logger - INFO
..Order[7] {State payment_status: Invoiced --pay--> Paid} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eaea0  session: 0x10e073680  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,748 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073680)   										 - 2026-12-11 18:19:59,749 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073680)   										 - 2026-12-11 18:19:59,749 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eaea0  session: 0x10e073680  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,749 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eaea0  session: 0x10e073680  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,749 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eaea0  session: 0x10e073680  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,749 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154160) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,751 - logic_logger - INFO
..Order[7] {Update - client} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Paid, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eadd0  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,751 - logic_logger - INFO
..Order[7] {State fulfillment_status: Submitted --ship--> Shipped} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eadd0  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,752 - logic_logger - INFO
..Order[7] {Formula date_shipped} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eadd0  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,752 - logic_logger - INFO
....Customer[6] {Update - Adjusting customer: balance} id: 6, name: Test 1797041999680015000, balance:  [150.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e187350  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,752 - logic_logger - INFO
....Item[10] {Update - Cascading order.fulfillment_status (,...)} id: 10, order_id: 7, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e1798b0  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,753 - logic_logger - INFO
....Item[10] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 10, order_id: 7, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e1798b0  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,753 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154160)   										 - 2026-12-11 18:19:59,753 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154160)   										 - 2026-12-11 18:19:59,754 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eadd0  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,754 - logic_logger - INFO
..Order[7] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eadd0  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,754 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eadd0  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,754 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: test, customer_id: 6, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:19:59.740547, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eadd0  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,754 - logic_logger - INFO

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Unshipped order change is not published (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e073680) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,761 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb1e0  session: 0x10e073680  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,761 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e073680  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,761 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e073680  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,762 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073680)   										 - 2026-12-11 18:19:59,762 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073680)   										 - 2026-12-11 18:19:59,763 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e073680  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,763 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e073680  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,763 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e073680  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,763 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,766 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 8, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e13b930  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,766 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 8, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e13b930  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,766 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 8, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e13b930  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,767 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 8, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e13b930  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,767 - logic_logger - INFO
....Order[8] {Update - Adjusting order: item_count, amount_total} id: 8, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,767 - logic_logger - INFO
......Customer[7] {Update - Adjusting customer: balance} id: 7, name: Test 1797041999757205000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e108ed0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,767 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:19:59,768 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:19:59,768 - logic_logger - INFO
....Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,768 - logic_logger - INFO
....Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,769 - logic_logger - INFO
....Order[8] {AfterFlush Event} id: 8, notes: test, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,769 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0739b0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,772 - logic_logger - INFO
..Order[8] {Update - client} id: 8, notes:  [test-->] changed 1797041999771251000, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea750  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,773 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0739b0)   										 - 2026-12-11 18:19:59,773 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0739b0)   										 - 2026-12-11 18:19:59,773 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes:  [test-->] changed 1797041999771251000, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea750  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,774 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes:  [test-->] changed 1797041999771251000, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea750  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,774 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes:  [test-->] changed 1797041999771251000, customer_id: 7, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea750  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,774 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Check Credit  

&nbsp;
&nbsp;

#### Scenario: Order within credit is accepted ✅ (0.03 s)
&emsp;  Scenario: Order within credit is accepted  
&emsp;&emsp;    Given a new customer with credit limit 1000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    When the order has 2 Gadget  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the Gadget item unit_price is 150  
&emsp;&emsp;    And the Gadget item amount is 300  
&emsp;&emsp;    And the order amount_total is 300  
&emsp;&emsp;    And the customer balance is 300  
&emsp;&emsp;    And the logic log contains "Adjusting customer: balance"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order within credit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order within credit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e1546b0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,782 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eac30  session: 0x10e1546b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,782 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eac30  session: 0x10e1546b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,782 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eac30  session: 0x10e1546b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,782 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1546b0)   										 - 2026-12-11 18:19:59,783 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1546b0)   										 - 2026-12-11 18:19:59,784 - logic_logger - INFO
..Order[9] {AfterFlush Event} id: 9, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eac30  session: 0x10e1546b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,784 - logic_logger - INFO
..Order[9] {AfterFlush Event} id: 9, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eac30  session: 0x10e1546b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,784 - logic_logger - INFO
..Order[9] {AfterFlush Event} id: 9, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eac30  session: 0x10e1546b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,784 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154490) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,787 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 9, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e17b9d0  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,787 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 9, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e17b9d0  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,787 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 9, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e17b9d0  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,788 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 9, product_id: 1, quantity: 2, amount: 300.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e17b9d0  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,788 - logic_logger - INFO
....Order[9] {Update - Adjusting order: item_count, amount_total} id: 9, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eadd0  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,788 - logic_logger - INFO
......Customer[8] {Update - Adjusting customer: balance} id: 8, name: Test 1797041999778260000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e1a25d0  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,788 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154490)   										 - 2026-12-11 18:19:59,789 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154490)   										 - 2026-12-11 18:19:59,789 - logic_logger - INFO
....Order[9] {AfterFlush Event} id: 9, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eadd0  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,789 - logic_logger - INFO
....Order[9] {AfterFlush Event} id: 9, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eadd0  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,789 - logic_logger - INFO
....Order[9] {AfterFlush Event} id: 9, notes: test, customer_id: 8, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eadd0  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,789 - logic_logger - INFO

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Balance exactly at the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e0729c0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,806 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0ea4e0  session: 0x10e0729c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,807 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e0729c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,807 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e0729c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,807 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0729c0)   										 - 2026-12-11 18:19:59,808 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0729c0)   										 - 2026-12-11 18:19:59,808 - logic_logger - INFO
..Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e0729c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,808 - logic_logger - INFO
..Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e0729c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,808 - logic_logger - INFO
..Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e0729c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,808 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e073460) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,811 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 10, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e17a210  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,811 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 10, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e17a210  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,811 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 10, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e17a210  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,812 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 10, product_id: 1, quantity: 2, amount: 300.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e17a210  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,812 - logic_logger - INFO
....Order[10] {Update - Adjusting order: item_count, amount_total} id: 10, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ea270  session: 0x10e073460  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,812 - logic_logger - INFO
......Customer[9] {Update - Adjusting customer: balance} id: 9, name: Test 1797041999802842000, balance:  [0E-10-->] 300.0000000000, credit_limit: 300.0000000000, email: None, email_opt_out: None  row: 0x10e153d50  session: 0x10e073460  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,812 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073460)   										 - 2026-12-11 18:19:59,813 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073460)   										 - 2026-12-11 18:19:59,813 - logic_logger - INFO
....Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ea270  session: 0x10e073460  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,813 - logic_logger - INFO
....Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ea270  session: 0x10e073460  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,813 - logic_logger - INFO
....Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 9, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ea270  session: 0x10e073460  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,814 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order over credit is rejected ✅ (0.03 s)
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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
    2. Constraint Customer.credit_limit_check  
  Order  
    3. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    4. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    9. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    10. Derive Order.item_count as Count(Item Where  - None)  
    11. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order over credit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e073020) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,823 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0ead00  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,823 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ead00  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,823 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ead00  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,823 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073020)   										 - 2026-12-11 18:19:59,824 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073020)   										 - 2026-12-11 18:19:59,824 - logic_logger - INFO
..Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ead00  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,824 - logic_logger - INFO
..Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ead00  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,824 - logic_logger - INFO
..Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ead00  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,824 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154af0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,828 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 11, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e1013b0  session: 0x10e154af0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,828 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 11, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e1013b0  session: 0x10e154af0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,828 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 11, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1013b0  session: 0x10e154af0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,828 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 11, product_id: 1, quantity: 2, amount: 300.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1013b0  session: 0x10e154af0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,828 - logic_logger - INFO
....Order[11] {Update - Adjusting order: item_count, amount_total} id: 11, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e154af0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,828 - logic_logger - INFO
......Customer[10] {Update - Adjusting customer: balance} id: 10, name: Test 1797041999819346000, balance:  [0E-10-->] 300.0000000000, credit_limit: 300.0000000000, email: None, email_opt_out: None  row: 0x10e1a0650  session: 0x10e154af0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,829 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154af0)   										 - 2026-12-11 18:19:59,829 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154af0)   										 - 2026-12-11 18:19:59,830 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e154af0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,830 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e154af0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,830 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e154af0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,830 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e073020) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,833 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 11, product_id: 2, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e0cf070  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,833 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 11, product_id: 2, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e0cf070  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,834 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 11, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000, green: False, discount_percent: 0  row: 0x10e0cf070  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,834 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 11, product_id: 2, quantity: 1, amount: 90.00, unit_price: 90.0000000000, green: False, discount_percent: 0  row: 0x10e0cf070  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,834 - logic_logger - INFO
....Order[11] {Update - Adjusting order: item_count, amount_total} id: 11, notes: test, customer_id: 10, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 0  row: 0x10e0ead00  session: 0x10e073020  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,834 - logic_logger - INFO
......Customer[10] {Update - Adjusting customer: balance} id: 10, name: Test 1797041999819346000, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 300.0000000000, email: None, email_opt_out: None  row: 0x10e153bd0  session: 0x10e073020  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,835 - logic_logger - INFO
......Customer[10] {Constraint Failure (Customer.credit_limit_check): Customer balance (390.0000000000) exceeds credit limit (300.0000000000)} id: 10, name: Test 1797041999819346000, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 300.0000000000, email: None, email_opt_out: None  row: 0x10e153bd0  session: 0x10e073020  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,835 - logic_logger - INFO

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Item quantity change adjusts amounts and balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e0738a0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,848 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb450  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,848 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb450  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,848 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb450  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,848 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0738a0)   										 - 2026-12-11 18:19:59,849 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0738a0)   										 - 2026-12-11 18:19:59,850 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb450  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,850 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb450  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,850 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb450  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,850 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1547c0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,853 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 12, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e1b3610  session: 0x10e1547c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,853 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 12, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e1b3610  session: 0x10e1547c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,853 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 12, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3610  session: 0x10e1547c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,854 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 12, product_id: 1, quantity: 2, amount: 300.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3610  session: 0x10e1547c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,854 - logic_logger - INFO
....Order[12] {Update - Adjusting order: item_count, amount_total} id: 12, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb520  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,854 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Test 1797041999844640000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e297550  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,854 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1547c0)   										 - 2026-12-11 18:19:59,855 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1547c0)   										 - 2026-12-11 18:19:59,855 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb520  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,855 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb520  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,855 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb520  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,855 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154160) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,859 - logic_logger - INFO
..Item[15] {Update - client} id: 15, order_id: 12, product_id: 1, quantity:  [2-->] 3, amount: 300.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a1090  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,859 - logic_logger - INFO
..Item[15] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 15, order_id: 12, product_id: 1, quantity:  [2-->] 3, amount: 300.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a1090  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,859 - logic_logger - INFO
..Item[15] {Formula amount} id: 15, order_id: 12, product_id: 1, quantity:  [2-->] 3, amount:  [300.0000000000-->] 450.00, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a1090  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,859 - logic_logger - INFO
....Order[12] {Update - Adjusting order: amount_total} id: 12, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 450.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebe10  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,860 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Test 1797041999844640000, balance:  [300.0000000000-->] 450.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e2b60d0  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,860 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154160)   										 - 2026-12-11 18:19:59,861 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154160)   										 - 2026-12-11 18:19:59,861 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 450.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebe10  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,861 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 450.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebe10  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,861 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 11, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 450.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebe10  session: 0x10e154160  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,861 - logic_logger - INFO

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Deleting an item adjusts amounts and balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,875 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb790  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,875 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,876 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,876 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:19:59,877 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:19:59,877 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,877 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,877 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,877 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e073ce0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,880 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 13, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e1b3cf0  session: 0x10e073ce0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,880 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 13, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e1b3cf0  session: 0x10e073ce0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,880 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 13, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3cf0  session: 0x10e073ce0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,881 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 13, product_id: 1, quantity: 2, amount: 300.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3cf0  session: 0x10e073ce0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,881 - logic_logger - INFO
....Order[13] {Update - Adjusting order: item_count, amount_total} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebe10  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,881 - logic_logger - INFO
......Customer[12] {Update - Adjusting customer: balance} id: 12, name: Test 1797041999871731000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e2953d0  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,881 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073ce0)   										 - 2026-12-11 18:19:59,882 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073ce0)   										 - 2026-12-11 18:19:59,882 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebe10  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,882 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebe10  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,882 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebe10  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,882 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e073460) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,886 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 13, product_id: 2, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10de33070  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,886 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 13, product_id: 2, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10de33070  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,886 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 13, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000, green: False, discount_percent: 0  row: 0x10de33070  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,886 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 13, product_id: 2, quantity: 1, amount: 90.00, unit_price: 90.0000000000, green: False, discount_percent: 0  row: 0x10de33070  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,886 - logic_logger - INFO
....Order[13] {Update - Adjusting order: item_count, amount_total} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 0  row: 0x10e0eb5f0  session: 0x10e073460  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,886 - logic_logger - INFO
......Customer[12] {Update - Adjusting customer: balance} id: 12, name: Test 1797041999871731000, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e28bcd0  session: 0x10e073460  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,887 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073460)   										 - 2026-12-11 18:19:59,888 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073460)   										 - 2026-12-11 18:19:59,888 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 0  row: 0x10e0eb5f0  session: 0x10e073460  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,888 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 0  row: 0x10e0eb5f0  session: 0x10e073460  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,888 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 0  row: 0x10e0eb5f0  session: 0x10e073460  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,888 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154c00) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,918 - logic_logger - INFO
..Item[17] {Delete - client} id: 17, order_id: 13, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a0b90  session: 0x10e154c00  ins_upd_dlt: dlt, initial: dlt - 2026-12-11 18:19:59,918 - logic_logger - INFO
....Order[13] {Update - Adjusting order: item_count, amount_total} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [2-->] 1, green_quantity: 0  row: 0x10e0eab60  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,918 - logic_logger - INFO
......Customer[12] {Update - Adjusting customer: balance} id: 12, name: Test 1797041999871731000, balance:  [390.0000000000-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e1503d0  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,919 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154c00)   										 - 2026-12-11 18:19:59,919 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154c00)   										 - 2026-12-11 18:19:59,920 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [2-->] 1, green_quantity: 0  row: 0x10e0eab60  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,920 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [2-->] 1, green_quantity: 0  row: 0x10e0eab60  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,920 - logic_logger - INFO
....Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 12, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [2-->] 1, green_quantity: 0  row: 0x10e0eab60  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,920 - logic_logger - INFO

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

#### Scenario: Moving an item to another order adjusts both orders ✅ (0.04 s)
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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an item to another order adjusts both orders (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e073790) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,963 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb860  session: 0x10e073790  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,963 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e073790  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,963 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e073790  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,963 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073790)   										 - 2026-12-11 18:19:59,964 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073790)   										 - 2026-12-11 18:19:59,964 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e073790  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,964 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e073790  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,964 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e073790  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,964 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,967 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 15, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e1b3610  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,967 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 15, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e1b3610  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,967 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 15, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3610  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,968 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 15, product_id: 1, quantity: 2, amount: 300.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3610  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,968 - logic_logger - INFO
....Order[15] {Update - Adjusting order: item_count, amount_total} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb110  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,968 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1797041999958655000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e2b71d0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,969 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:19:59,969 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:19:59,970 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb110  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,970 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb110  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,970 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb110  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,970 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0738a0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,973 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 15, product_id: 2, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e1b37f0  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,973 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 15, product_id: 2, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e1b37f0  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,973 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 15, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000, green: False, discount_percent: 0  row: 0x10e1b37f0  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,974 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 15, product_id: 2, quantity: 1, amount: 90.00, unit_price: 90.0000000000, green: False, discount_percent: 0  row: 0x10e1b37f0  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,974 - logic_logger - INFO
....Order[15] {Update - Adjusting order: item_count, amount_total} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,974 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1797041999958655000, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e297e50  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,974 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0738a0)   										 - 2026-12-11 18:19:59,975 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0738a0)   										 - 2026-12-11 18:19:59,975 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,975 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,975 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,975 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154c00) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,978 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0ea270  session: 0x10e154c00  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,979 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea270  session: 0x10e154c00  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,979 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea270  session: 0x10e154c00  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,979 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154c00)   										 - 2026-12-11 18:19:59,980 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154c00)   										 - 2026-12-11 18:19:59,980 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea270  session: 0x10e154c00  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,980 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea270  session: 0x10e154c00  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,980 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea270  session: 0x10e154c00  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:19:59,980 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1547c0) (sqlalchemy before_flush)			 - 2026-12-11 18:19:59,984 - logic_logger - INFO
..Item[20] {Update - client} id: 20, order_id:  [15-->] 16, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a3570  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,984 - logic_logger - INFO
..Item[20] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 20, order_id:  [15-->] 16, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a3570  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,984 - logic_logger - INFO
....Order[16] {Update - Adjusting order: item_count, item_count, amount_total, amount_total} id: 16, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebd40  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,985 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1797041999958655000, balance:  [390.0000000000-->] 480.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e0bf0d0  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,985 - logic_logger - INFO
....Order[15] {Update - Adjusting Old order} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [2-->] 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,986 - logic_logger - INFO
......Customer[14] {Update - Adjusting customer: balance} id: 14, name: Test 1797041999958655000, balance:  [480.0000000000-->] 390.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e0bf0d0  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,986 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1547c0)   										 - 2026-12-11 18:19:59,986 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1547c0)   										 - 2026-12-11 18:19:59,987 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebd40  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,987 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebd40  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,987 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test 2, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebd40  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,987 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [2-->] 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,987 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [2-->] 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,987 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 14, CreatedOn: None, date_shipped: None, amount_total:  [390.0000000000-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [2-->] 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:19:59,987 - logic_logger - INFO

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an order to another customer adjusts both balances (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e073130) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,008 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0e9570  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,008 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0e9570  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,008 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0e9570  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,008 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073130)   										 - 2026-12-11 18:20:00,009 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073130)   										 - 2026-12-11 18:20:00,009 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0e9570  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,009 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0e9570  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,009 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0e9570  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,009 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154d10) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,012 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 17, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e1b3f70  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,012 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 17, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e1b3f70  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,013 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 17, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3f70  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,013 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 17, product_id: 1, quantity: 2, amount: 300.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3f70  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,013 - logic_logger - INFO
....Order[17] {Update - Adjusting order: item_count, amount_total} id: 17, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,013 - logic_logger - INFO
......Customer[15] {Update - Adjusting customer: balance} id: 15, name: Test 1797042000001389000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e2b7750  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,014 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154d10)   										 - 2026-12-11 18:20:00,014 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154d10)   										 - 2026-12-11 18:20:00,015 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,015 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,015 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: test, customer_id: 15, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,015 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1547c0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,018 - logic_logger - INFO
..Order[17] {Update - client} id: 17, notes: test, customer_id:  [15-->] 16, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,019 - logic_logger - INFO
....Customer[16] {Update - Adjusting customer: balance, balance} id: 16, name: Test2 1797042000004436000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e2cdf50  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,019 - logic_logger - INFO
....Customer[15] {Update - Adjusting Old customer} id: 15, name: Test 1797042000001389000, balance:  [300.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e2cd350  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,020 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1547c0)   										 - 2026-12-11 18:20:00,020 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1547c0)   										 - 2026-12-11 18:20:00,020 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: test, customer_id:  [15-->] 16, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,021 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: test, customer_id:  [15-->] 16, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,021 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: test, customer_id:  [15-->] 16, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,021 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Shipping an order removes it from the balance ✅ (0.03 s)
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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Shipping an order removes it from the balance (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,032 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb110  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,032 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb110  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,032 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb110  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,032 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,033 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,033 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb110  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,034 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb110  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,034 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb110  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,034 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0738a0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,037 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 18, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e1b3a70  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,037 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 18, product_id: 1, quantity: 2, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e1b3a70  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,037 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 18, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3a70  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,037 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 18, product_id: 1, quantity: 2, amount: 300.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3a70  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,037 - logic_logger - INFO
....Order[18] {Update - Adjusting order: item_count, amount_total} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ead00  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,037 - logic_logger - INFO
......Customer[17] {Update - Adjusting customer: balance} id: 17, name: Test 1797042000028479000, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e2b5f50  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,038 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,039 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,039 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ead00  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,039 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ead00  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,039 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ead00  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,039 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154c00) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,043 - logic_logger - INFO
..Order[18] {Update - client} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,043 - logic_logger - INFO
..Order[18] {State fulfillment_status: Started --submit--> Submitted} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,043 - logic_logger - INFO
..Order[18] {Formula date_submitted} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,043 - logic_logger - INFO
....Item[22] {Update - Cascading order.fulfillment_status (,...)} id: 22, order_id: 18, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a14f0  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,044 - logic_logger - INFO
....Item[22] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 22, order_id: 18, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a14f0  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,044 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154c00)   										 - 2026-12-11 18:20:00,044 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154c00)   										 - 2026-12-11 18:20:00,044 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,044 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,044 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,044 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154490) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,047 - logic_logger - INFO
..Order[18] {Update - client} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb930  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,047 - logic_logger - INFO
..Order[18] {State payment_status: Unpaid --invoice--> Invoiced} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb930  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,047 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154490)   										 - 2026-12-11 18:20:00,048 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154490)   										 - 2026-12-11 18:20:00,048 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb930  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,048 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb930  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,048 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb930  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,048 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154e20) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,050 - logic_logger - INFO
..Order[18] {Update - client} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,051 - logic_logger - INFO
..Order[18] {State payment_status: Invoiced --pay--> Paid} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,051 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154e20)   										 - 2026-12-11 18:20:00,051 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154e20)   										 - 2026-12-11 18:20:00,051 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,051 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,051 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,051 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e155040) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,054 - logic_logger - INFO
..Order[18] {Update - client} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status: Submitted, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,054 - logic_logger - INFO
..Order[18] {State fulfillment_status: Submitted --ship--> Shipped} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,054 - logic_logger - INFO
..Order[18] {Formula date_shipped} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 300.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,054 - logic_logger - INFO
....Customer[17] {Update - Adjusting customer: balance} id: 17, name: Test 1797042000028479000, balance:  [300.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10e2965d0  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,054 - logic_logger - INFO
....Item[22] {Update - Cascading order.fulfillment_status (,...)} id: 22, order_id: 18, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a2f30  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,055 - logic_logger - INFO
....Item[22] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 22, order_id: 18, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a2f30  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,055 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e155040)   										 - 2026-12-11 18:20:00,055 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e155040)   										 - 2026-12-11 18:20:00,056 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 300.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,056 - logic_logger - INFO
..Order[18] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 300.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,056 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 300.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,056 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 17, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 300.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.043787, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,056 - logic_logger - INFO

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
```
**Logic Log** in Scenario: New order starts Started and Unpaid (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,064 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb5f0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,065 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb5f0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,065 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb5f0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,065 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,066 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,066 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb5f0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,066 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb5f0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,066 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb5f0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,066 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submit needs at least one item ✅ (0.01 s)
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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Constraint Order.submit_needs_items  
    9. State Rule Order.fulfillment_status (action: fulfillment_action)  
```
**Logic Log** in Scenario: Submit needs at least one item (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e073460) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,078 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb450  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,078 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb450  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,078 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb450  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,078 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073460)   										 - 2026-12-11 18:20:00,079 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073460)   										 - 2026-12-11 18:20:00,079 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb450  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,079 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb450  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,079 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb450  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,079 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154e20) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,083 - logic_logger - INFO
..Order[20] {Update - client} id: 20, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,083 - logic_logger - INFO
..Order[20] {State fulfillment_status: Started --submit--> Submitted} id: 20, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,084 - logic_logger - INFO
..Order[20] {Formula date_submitted} id: 20, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.084102, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,084 - logic_logger - INFO
..Order[20] {Constraint Failure (Order.submit_needs_items): Order 20 must have at least one Item to be submitted} id: 20, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.084102, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,084 - logic_logger - INFO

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
&emsp;&emsp;    And the order date_submitted is set  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submitting with 10 green units goes to Submitted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Submitting with 10 green units goes to Submitted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e073460) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,093 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0ea270  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,093 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea270  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,094 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea270  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,094 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073460)   										 - 2026-12-11 18:20:00,095 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073460)   										 - 2026-12-11 18:20:00,095 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea270  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,095 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea270  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,095 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea270  session: 0x10e073460  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,095 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,098 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 21, product_id: 5, quantity: 10, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e1b3750  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,098 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 21, product_id: 5, quantity: 10, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e1b3750  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,098 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 21, product_id: 5, quantity: 10, amount: None, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e1b3750  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,099 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 21, product_id: 5, quantity: 10, amount: 1090.00, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e1b3750  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,099 - logic_logger - INFO
....Order[21] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 21, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1090.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 10  row: 0x10e0ebd40  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,099 - logic_logger - INFO
......Customer[20] {Update - Adjusting customer: balance} id: 20, name: Test 1797042000089419000, balance:  [0E-10-->] 1090.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2cea50  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,099 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,100 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,101 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1090.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 10  row: 0x10e0ebd40  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,101 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1090.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 10  row: 0x10e0ebd40  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,101 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1090.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 10  row: 0x10e0ebd40  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,101 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0738a0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,105 - logic_logger - INFO
..Order[21] {Update - client} id: 21, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1090.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 10  row: 0x10e0ebad0  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,105 - logic_logger - INFO
..Order[21] {State fulfillment_status: Started --submit--> Submitted} id: 21, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1090.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 10  row: 0x10e0ebad0  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,105 - logic_logger - INFO
..Order[21] {Formula date_submitted} id: 21, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1090.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.105605, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 10  row: 0x10e0ebad0  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,105 - logic_logger - INFO
....Item[23] {Update - Cascading order.fulfillment_status (,...)} id: 23, order_id: 21, product_id: 5, quantity: 10, amount: 1090.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2a3c50  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,106 - logic_logger - INFO
....Item[23] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 23, order_id: 21, product_id: 5, quantity: 10, amount: 1090.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2a3c50  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,106 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,106 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,106 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1090.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.105605, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 10  row: 0x10e0ebad0  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,106 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1090.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.105605, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 10  row: 0x10e0ebad0  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,106 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 1090.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.105605, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 10  row: 0x10e0ebad0  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,106 - logic_logger - INFO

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
&emsp;&emsp;    And the Green item green is true  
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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Submitting with more than 10 green units goes to Discount Review (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e155480) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,119 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb110  session: 0x10e155480  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,119 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb110  session: 0x10e155480  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,119 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb110  session: 0x10e155480  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,119 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e155480)   										 - 2026-12-11 18:20:00,120 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e155480)   										 - 2026-12-11 18:20:00,120 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb110  session: 0x10e155480  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,121 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb110  session: 0x10e155480  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,121 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb110  session: 0x10e155480  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,121 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1547c0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,124 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 22, product_id: 5, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e2a3bb0  session: 0x10e1547c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,124 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 22, product_id: 5, quantity: 11, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e2a3bb0  session: 0x10e1547c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,124 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 22, product_id: 5, quantity: 11, amount: None, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e2a3bb0  session: 0x10e1547c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,124 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 22, product_id: 5, quantity: 11, amount: 1199.00, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e2a3bb0  session: 0x10e1547c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,124 - logic_logger - INFO
....Order[22] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 22, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1199.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 11  row: 0x10e0eb930  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,125 - logic_logger - INFO
......Customer[21] {Update - Adjusting customer: balance} id: 21, name: Test 1797042000115174000, balance:  [0E-10-->] 1199.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2b7e50  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,125 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1547c0)   										 - 2026-12-11 18:20:00,126 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1547c0)   										 - 2026-12-11 18:20:00,126 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1199.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 11  row: 0x10e0eb930  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,126 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1199.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 11  row: 0x10e0eb930  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,126 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1199.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 11  row: 0x10e0eb930  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,126 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,130 - logic_logger - INFO
..Order[22] {Update - client} id: 22, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1199.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 11  row: 0x10e0eaf70  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,130 - logic_logger - INFO
..Order[22] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 22, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1199.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 11  row: 0x10e0eaf70  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,131 - logic_logger - INFO
..Order[22] {Formula date_submitted} id: 22, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1199.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.131364, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 11  row: 0x10e0eaf70  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,131 - logic_logger - INFO
....Item[24] {Update - Cascading order.fulfillment_status (,...)} id: 24, order_id: 22, product_id: 5, quantity: 11, amount: 1199.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2a14f0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,131 - logic_logger - INFO
....Item[24] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 24, order_id: 22, product_id: 5, quantity: 11, amount: 1199.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2a14f0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,132 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,132 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,132 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1199.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.131364, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 11  row: 0x10e0eaf70  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,132 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1199.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.131364, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 11  row: 0x10e0eaf70  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,132 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 1199.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.131364, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 11  row: 0x10e0eaf70  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,132 - logic_logger - INFO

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Green quantity follows quantity changes and deletes (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e155480) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,145 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0ea750  session: 0x10e155480  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,145 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e155480  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,145 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e155480  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,145 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e155480)   										 - 2026-12-11 18:20:00,146 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e155480)   										 - 2026-12-11 18:20:00,146 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e155480  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,146 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e155480  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,146 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e155480  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,146 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e155040) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,150 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 23, product_id: 5, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e13b890  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,150 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 23, product_id: 5, quantity: 5, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e13b890  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,150 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 23, product_id: 5, quantity: 5, amount: None, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e13b890  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,150 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 23, product_id: 5, quantity: 5, amount: 545.00, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e13b890  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,150 - logic_logger - INFO
....Order[23] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 545.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 5  row: 0x10e0eb860  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,150 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test 1797042000141311000, balance:  [0E-10-->] 545.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2950d0  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,151 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e155040)   										 - 2026-12-11 18:20:00,151 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e155040)   										 - 2026-12-11 18:20:00,152 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 545.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 5  row: 0x10e0eb860  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,152 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 545.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 5  row: 0x10e0eb860  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,152 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 545.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 5  row: 0x10e0eb860  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,152 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154490) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,155 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 23, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e0ce3f0  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,155 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 23, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e0ce3f0  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,155 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 23, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e0ce3f0  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,156 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 23, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e0ce3f0  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,156 - logic_logger - INFO
....Order[23] {Update - Adjusting order: item_count, amount_total} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [545.0000000000-->] 695.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 5  row: 0x10e0ebd40  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,156 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test 1797042000141311000, balance:  [545.0000000000-->] 695.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e28b550  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,156 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154490)   										 - 2026-12-11 18:20:00,157 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154490)   										 - 2026-12-11 18:20:00,158 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [545.0000000000-->] 695.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 5  row: 0x10e0ebd40  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,158 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [545.0000000000-->] 695.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 5  row: 0x10e0ebd40  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,158 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [545.0000000000-->] 695.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 5  row: 0x10e0ebd40  session: 0x10e154490  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,158 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1557b0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,162 - logic_logger - INFO
..Item[25] {Update - client} id: 25, order_id: 23, product_id: 5, quantity:  [5-->] 8, amount: 545.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2e0d70  session: 0x10e1557b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,162 - logic_logger - INFO
..Item[25] {Prune Formula: discount_percent [['order.discount_percent', 'green']]} id: 25, order_id: 23, product_id: 5, quantity:  [5-->] 8, amount: 545.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2e0d70  session: 0x10e1557b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,162 - logic_logger - INFO
..Item[25] {Formula amount} id: 25, order_id: 23, product_id: 5, quantity:  [5-->] 8, amount:  [545.0000000000-->] 872.00, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2e0d70  session: 0x10e1557b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,162 - logic_logger - INFO
....Order[23] {Update - Adjusting order: green_quantity, amount_total} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [695.0000000000-->] 1022.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 2, green_quantity:  [5-->] 8  row: 0x10e0ead00  session: 0x10e1557b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,162 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test 1797042000141311000, balance:  [695.0000000000-->] 1022.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e28b4d0  session: 0x10e1557b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,163 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1557b0)   										 - 2026-12-11 18:20:00,163 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1557b0)   										 - 2026-12-11 18:20:00,164 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [695.0000000000-->] 1022.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 2, green_quantity:  [5-->] 8  row: 0x10e0ead00  session: 0x10e1557b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,164 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [695.0000000000-->] 1022.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 2, green_quantity:  [5-->] 8  row: 0x10e0ead00  session: 0x10e1557b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,164 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [695.0000000000-->] 1022.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 2, green_quantity:  [5-->] 8  row: 0x10e0ead00  session: 0x10e1557b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,164 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0738a0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,170 - logic_logger - INFO
..Item[25] {Delete - client} id: 25, order_id: 23, product_id: 5, quantity: 8, amount: 872.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e13b250  session: 0x10e0738a0  ins_upd_dlt: dlt, initial: dlt - 2026-12-11 18:20:00,170 - logic_logger - INFO
....Order[23] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [1022.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [2-->] 1, green_quantity:  [8-->] 0  row: 0x10e0e9570  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,170 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test 1797042000141311000, balance:  [1022.0000000000-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e294050  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,171 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,171 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,172 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [1022.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [2-->] 1, green_quantity:  [8-->] 0  row: 0x10e0e9570  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,172 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [1022.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [2-->] 1, green_quantity:  [8-->] 0  row: 0x10e0e9570  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,172 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [1022.0000000000-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [2-->] 1, green_quantity:  [8-->] 0  row: 0x10e0e9570  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,172 - logic_logger - INFO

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
&emsp;&emsp;    And the Widget item green is true  
&emsp;&emsp;    And the order green_quantity is 4  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing an item to a green product counts its green units
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Changing an item to a green product counts its green units (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e155590) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,181 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb860  session: 0x10e155590  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,181 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e155590  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,181 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e155590  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,181 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e155590)   										 - 2026-12-11 18:20:00,182 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e155590)   										 - 2026-12-11 18:20:00,182 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e155590  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,182 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e155590  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,182 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb860  session: 0x10e155590  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,182 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154f30) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,186 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 24, product_id: 2, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e0cef30  session: 0x10e154f30  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,186 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 24, product_id: 2, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e0cef30  session: 0x10e154f30  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,186 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 24, product_id: 2, quantity: 4, amount: None, unit_price: 90.0000000000, green: False, discount_percent: 0  row: 0x10e0cef30  session: 0x10e154f30  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,186 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 24, product_id: 2, quantity: 4, amount: 360.00, unit_price: 90.0000000000, green: False, discount_percent: 0  row: 0x10e0cef30  session: 0x10e154f30  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,186 - logic_logger - INFO
....Order[24] {Update - Adjusting order: item_count, amount_total} id: 24, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eab60  session: 0x10e154f30  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,186 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Test 1797042000176720000, balance:  [0E-10-->] 360.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2b4250  session: 0x10e154f30  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,187 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154f30)   										 - 2026-12-11 18:20:00,188 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154f30)   										 - 2026-12-11 18:20:00,188 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eab60  session: 0x10e154f30  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,188 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eab60  session: 0x10e154f30  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,188 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eab60  session: 0x10e154f30  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,188 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0739b0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,192 - logic_logger - INFO
..Item[27] {Update - client} id: 27, order_id: 24, product_id:  [2-->] 5, quantity: 4, amount: 360.0000000000, unit_price: 90.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2e1090  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,192 - logic_logger - INFO
..Item[27] {copy_rules for role: product - green, unit_price} id: 27, order_id: 24, product_id:  [2-->] 5, quantity: 4, amount: 360.0000000000, unit_price:  [90.0000000000-->] 109.0000000000, green:  [False-->] True, discount_percent: 0.0000  row: 0x10e2e1090  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,192 - logic_logger - INFO
..Item[27] {Formula amount} id: 27, order_id: 24, product_id:  [2-->] 5, quantity: 4, amount:  [360.0000000000-->] 436.00, unit_price:  [90.0000000000-->] 109.0000000000, green:  [False-->] True, discount_percent: 0.0000  row: 0x10e2e1090  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,192 - logic_logger - INFO
....Order[24] {Update - Adjusting order: green_quantity, amount_total} id: 24, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity:  [0-->] 4  row: 0x10e0ea4e0  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,192 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Test 1797042000176720000, balance:  [360.0000000000-->] 436.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e05da50  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,193 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0739b0)   										 - 2026-12-11 18:20:00,194 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0739b0)   										 - 2026-12-11 18:20:00,194 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity:  [0-->] 4  row: 0x10e0ea4e0  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,194 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity:  [0-->] 4  row: 0x10e0ea4e0  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,194 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [360.0000000000-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity:  [0-->] 4  row: 0x10e0ea4e0  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,194 - logic_logger - INFO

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
&emsp;&emsp;    And the Green item green is false  
&emsp;&emsp;    And the order green_quantity is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing a green item to a non-green product
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Changing a green item to a non-green product (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,207 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,207 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,207 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,207 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,208 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,208 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,209 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,209 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,209 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1559d0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,212 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 25, product_id: 5, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e2a0730  session: 0x10e1559d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,212 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 25, product_id: 5, quantity: 4, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e2a0730  session: 0x10e1559d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,212 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 25, product_id: 5, quantity: 4, amount: None, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e2a0730  session: 0x10e1559d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,212 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 25, product_id: 5, quantity: 4, amount: 436.00, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e2a0730  session: 0x10e1559d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,212 - logic_logger - INFO
....Order[25] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 25, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 4  row: 0x10e0eb5f0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,213 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: Test 1797042000203178000, balance:  [0E-10-->] 436.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2b56d0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,213 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1559d0)   										 - 2026-12-11 18:20:00,214 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1559d0)   										 - 2026-12-11 18:20:00,214 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 4  row: 0x10e0eb5f0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,214 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 4  row: 0x10e0eb5f0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,214 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 436.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 4  row: 0x10e0eb5f0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,214 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0729c0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,218 - logic_logger - INFO
..Item[28] {Update - client} id: 28, order_id: 25, product_id:  [5-->] 2, quantity: 4, amount: 436.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e1b39d0  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,218 - logic_logger - INFO
..Item[28] {copy_rules for role: product - green, unit_price} id: 28, order_id: 25, product_id:  [5-->] 2, quantity: 4, amount: 436.0000000000, unit_price:  [109.0000000000-->] 90.0000000000, green:  [True-->] False, discount_percent: 0.0000  row: 0x10e1b39d0  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,218 - logic_logger - INFO
..Item[28] {Formula amount} id: 28, order_id: 25, product_id:  [5-->] 2, quantity: 4, amount:  [436.0000000000-->] 360.00, unit_price:  [109.0000000000-->] 90.0000000000, green:  [True-->] False, discount_percent: 0.0000  row: 0x10e1b39d0  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,218 - logic_logger - INFO
....Order[25] {Update - Adjusting order: green_quantity, amount_total} id: 25, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [436.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity:  [4-->] 0  row: 0x10e0eaf70  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,219 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: Test 1797042000203178000, balance:  [436.0000000000-->] 360.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2cfd50  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,219 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0729c0)   										 - 2026-12-11 18:20:00,220 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0729c0)   										 - 2026-12-11 18:20:00,220 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [436.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity:  [4-->] 0  row: 0x10e0eaf70  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,220 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [436.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity:  [4-->] 0  row: 0x10e0eaf70  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,220 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [436.0000000000-->] 360.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity:  [4-->] 0  row: 0x10e0eaf70  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,220 - logic_logger - INFO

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
&emsp;&emsp;    And the order approved_by is not set  
&emsp;&emsp;    And the order discount_percent is 0  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Only a manager may approve the discount
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.discount_decision_by_manager  
  Item  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Only a manager may approve the discount (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e154490) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,232 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0ea750  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,232 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,232 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,232 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154490)   										 - 2026-12-11 18:20:00,233 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154490)   										 - 2026-12-11 18:20:00,234 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,234 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,234 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e154490  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,234 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,237 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 26, product_id: 5, quantity: 12, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e0cee90  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,237 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 26, product_id: 5, quantity: 12, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e0cee90  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,237 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 26, product_id: 5, quantity: 12, amount: None, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e0cee90  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,238 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 26, product_id: 5, quantity: 12, amount: 1308.00, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e0cee90  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,238 - logic_logger - INFO
....Order[26] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eab60  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,238 - logic_logger - INFO
......Customer[25] {Update - Adjusting customer: balance} id: 25, name: Test 1797042000228358000, balance:  [0E-10-->] 1308.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e297750  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,238 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,239 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,240 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eab60  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,240 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eab60  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,240 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eab60  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,240 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0739b0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,244 - logic_logger - INFO
..Order[26] {Update - client} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eaf70  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,244 - logic_logger - INFO
..Order[26] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eaf70  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,244 - logic_logger - INFO
..Order[26] {Formula date_submitted} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.244706, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eaf70  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,244 - logic_logger - INFO
....Item[29] {Update - Cascading order.fulfillment_status (,...)} id: 29, order_id: 26, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2a31b0  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,245 - logic_logger - INFO
....Item[29] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 29, order_id: 26, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2a31b0  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,245 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0739b0)   										 - 2026-12-11 18:20:00,245 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0739b0)   										 - 2026-12-11 18:20:00,245 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.244706, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eaf70  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,245 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.244706, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eaf70  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,245 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.244706, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eaf70  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,245 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0738a0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,271 - logic_logger - INFO
..Order[26] {Update - client} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.244706, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb860  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,271 - logic_logger - INFO
..Order[26] {State fulfillment_status: Discount Review --approve_discount--> Submitted} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.244706, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb860  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,272 - logic_logger - INFO
..Order[26] {Formula approved_by} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.244706, approved_by:  [None-->] s1, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb860  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,272 - logic_logger - INFO
..Order[26] {Formula date_approved} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.244706, approved_by:  [None-->] s1, date_approved:  [None-->] 2026-12-11 18:20:00.272412, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb860  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,272 - logic_logger - INFO
..Order[26] {Formula discount_percent} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.244706, approved_by:  [None-->] s1, date_approved:  [None-->] 2026-12-11 18:20:00.272412, discount_percent:  [0.0000-->] 10.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb860  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,272 - logic_logger - INFO
..Order[26] {Constraint Failure (Order.discount_decision_by_manager): Only a manager may approve or reject a discount} id: 26, notes: test, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.244706, approved_by:  [None-->] s1, date_approved:  [None-->] 2026-12-11 18:20:00.272412, discount_percent:  [0.0000-->] 10.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb860  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,272 - logic_logger - INFO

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
&emsp;&emsp;    And the order date_approved is set  
&emsp;&emsp;    And the order discount_percent is 10  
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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Approving the discount reduces green items by 10% (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e1557b0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,287 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb930  session: 0x10e1557b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,287 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb930  session: 0x10e1557b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,287 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb930  session: 0x10e1557b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,287 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1557b0)   										 - 2026-12-11 18:20:00,288 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1557b0)   										 - 2026-12-11 18:20:00,289 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb930  session: 0x10e1557b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,289 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb930  session: 0x10e1557b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,289 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb930  session: 0x10e1557b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,289 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0739b0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,292 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 27, product_id: 5, quantity: 12, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e17b4d0  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,292 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 27, product_id: 5, quantity: 12, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e17b4d0  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,292 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 27, product_id: 5, quantity: 12, amount: None, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e17b4d0  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,293 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 27, product_id: 5, quantity: 12, amount: 1308.00, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e17b4d0  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,293 - logic_logger - INFO
....Order[27] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eb1e0  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,293 - logic_logger - INFO
......Customer[26] {Update - Adjusting customer: balance} id: 26, name: Test 1797042000282989000, balance:  [0E-10-->] 1308.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2961d0  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,294 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0739b0)   										 - 2026-12-11 18:20:00,294 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0739b0)   										 - 2026-12-11 18:20:00,295 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eb1e0  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,295 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eb1e0  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,295 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eb1e0  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,295 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e073130) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,298 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 27, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e1b3570  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,298 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 27, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e1b3570  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,298 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 27, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3570  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,299 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 27, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3570  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,299 - logic_logger - INFO
....Order[27] {Update - Adjusting order: item_count, amount_total} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1458.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 12  row: 0x10e0ea4e0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,299 - logic_logger - INFO
......Customer[26] {Update - Adjusting customer: balance} id: 26, name: Test 1797042000282989000, balance:  [1308.0000000000-->] 1458.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e28bad0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,299 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073130)   										 - 2026-12-11 18:20:00,300 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073130)   										 - 2026-12-11 18:20:00,300 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1458.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 12  row: 0x10e0ea4e0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,300 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1458.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 12  row: 0x10e0ea4e0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,300 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1458.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [1-->] 2, green_quantity: 12  row: 0x10e0ea4e0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,300 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1545a0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,304 - logic_logger - INFO
..Order[27] {Update - client} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 2, green_quantity: 12  row: 0x10e0ead00  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,304 - logic_logger - INFO
..Order[27] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 2, green_quantity: 12  row: 0x10e0ead00  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,305 - logic_logger - INFO
..Order[27] {Formula date_submitted} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.305157, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 2, green_quantity: 12  row: 0x10e0ead00  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,305 - logic_logger - INFO
....Item[30] {Update - Cascading order.fulfillment_status (,...)} id: 30, order_id: 27, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2a1450  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,305 - logic_logger - INFO
....Item[30] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 30, order_id: 27, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2a1450  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,305 - logic_logger - INFO
....Item[31] {Update - Cascading order.fulfillment_status (,...)} id: 31, order_id: 27, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a2670  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,305 - logic_logger - INFO
....Item[31] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 31, order_id: 27, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a2670  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,305 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1545a0)   										 - 2026-12-11 18:20:00,306 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1545a0)   										 - 2026-12-11 18:20:00,306 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.305157, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 2, green_quantity: 12  row: 0x10e0ead00  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,306 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.305157, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 2, green_quantity: 12  row: 0x10e0ead00  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,306 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.305157, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 2, green_quantity: 12  row: 0x10e0ead00  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,306 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,309 - logic_logger - INFO
..Order[27] {Update - client} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.305157, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 2, green_quantity: 12  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,309 - logic_logger - INFO
..Order[27] {State fulfillment_status: Discount Review --approve_discount--> Submitted} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.305157, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 2, green_quantity: 12  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,310 - logic_logger - INFO
..Order[27] {Formula approved_by} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.305157, approved_by:  [None-->] sam, date_approved: None, discount_percent: 0.0000, item_count: 2, green_quantity: 12  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,310 - logic_logger - INFO
..Order[27] {Formula date_approved} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.305157, approved_by:  [None-->] sam, date_approved:  [None-->] 2026-12-11 18:20:00.310341, discount_percent: 0.0000, item_count: 2, green_quantity: 12  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,310 - logic_logger - INFO
..Order[27] {Formula discount_percent} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 1458.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.305157, approved_by:  [None-->] sam, date_approved:  [None-->] 2026-12-11 18:20:00.310341, discount_percent:  [0.0000-->] 10.0000, item_count: 2, green_quantity: 12  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,310 - logic_logger - INFO
....Item[30] {Update - Cascading order.discount_percent (,...)} id: 30, order_id: 27, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2a04b0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,310 - logic_logger - INFO
....Item[30] {Formula discount_percent} id: 30, order_id: 27, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent:  [0.0000-->] 10.0000  row: 0x10e2a04b0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,311 - logic_logger - INFO
....Item[30] {Formula amount} id: 30, order_id: 27, product_id: 5, quantity: 12, amount:  [1308.0000000000-->] 1177.20, unit_price: 109.0000000000, green: True, discount_percent:  [0.0000-->] 10.0000  row: 0x10e2a04b0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,311 - logic_logger - INFO
......Order[27] {Update - Adjusting order: amount_total} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1458.0000000000-->] 1327.2000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.305157, approved_by: sam, date_approved: 2026-12-11 18:20:00.310341, discount_percent: 10.0000, item_count: 2, green_quantity: 12  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,311 - logic_logger - INFO
......Order[27] {Event nesting suppressed: State} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1458.0000000000-->] 1327.2000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.305157, approved_by: sam, date_approved: 2026-12-11 18:20:00.310341, discount_percent: 10.0000, item_count: 2, green_quantity: 12  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,311 - logic_logger - INFO
......Order[27] {Formula date_approved} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1458.0000000000-->] 1327.2000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.305157, approved_by: sam, date_approved:  [2026-12-11 18:20:00.310341-->] 2026-12-11 18:20:00.311495, discount_percent: 10.0000, item_count: 2, green_quantity: 12  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,311 - logic_logger - INFO
........Customer[26] {Update - Adjusting customer: balance} id: 26, name: Test 1797042000282989000, balance:  [1458.0000000000-->] 1327.2000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2cf8d0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,311 - logic_logger - INFO
....Item[31] {Update - Cascading order.discount_percent (,...)} id: 31, order_id: 27, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e138910  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,312 - logic_logger - INFO
....Item[31] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 31, order_id: 27, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e138910  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,312 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,312 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,313 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1458.0000000000-->] 1327.2000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.305157, approved_by:  [None-->] sam, date_approved:  [None-->] 2026-12-11 18:20:00.311495, discount_percent:  [0.0000-->] 10.0000, item_count: 2, green_quantity: 12  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,313 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1458.0000000000-->] 1327.2000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.305157, approved_by:  [None-->] sam, date_approved:  [None-->] 2026-12-11 18:20:00.311495, discount_percent:  [0.0000-->] 10.0000, item_count: 2, green_quantity: 12  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,313 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [1458.0000000000-->] 1327.2000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.305157, approved_by:  [None-->] sam, date_approved:  [None-->] 2026-12-11 18:20:00.311495, discount_percent:  [0.0000-->] 10.0000, item_count: 2, green_quantity: 12  row: 0x10e0ebad0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,313 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Approving keeps the submit time ✅ (0.03 s)
&emsp;  Scenario: Approving keeps the submit time  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 12 Green  
&emsp;&emsp;    And sam performs submit on the order  
&emsp;&emsp;    And the order date_submitted is remembered  
&emsp;&emsp;    When sam performs approve_discount on the order  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the order date_submitted is unchanged  
&emsp;&emsp;    And the order date_approved is set  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Approving keeps the submit time
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Approving keeps the submit time (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e0739b0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,338 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb790  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,338 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,338 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,338 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0739b0)   										 - 2026-12-11 18:20:00,339 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0739b0)   										 - 2026-12-11 18:20:00,340 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,340 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,340 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,340 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0738a0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,343 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 28, product_id: 5, quantity: 12, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e2a1630  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,343 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 28, product_id: 5, quantity: 12, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e2a1630  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,343 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 28, product_id: 5, quantity: 12, amount: None, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e2a1630  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,344 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 28, product_id: 5, quantity: 12, amount: 1308.00, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e2a1630  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,344 - logic_logger - INFO
....Order[28] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eaea0  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,344 - logic_logger - INFO
......Customer[27] {Update - Adjusting customer: balance} id: 27, name: Test 1797042000334461000, balance:  [0E-10-->] 1308.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e1508d0  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,344 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,345 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,346 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eaea0  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,346 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eaea0  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,346 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eaea0  session: 0x10e0738a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,346 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1545a0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,349 - logic_logger - INFO
..Order[28] {Update - client} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb450  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,350 - logic_logger - INFO
..Order[28] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb450  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,350 - logic_logger - INFO
..Order[28] {Formula date_submitted} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.350580, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb450  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,350 - logic_logger - INFO
....Item[32] {Update - Cascading order.fulfillment_status (,...)} id: 32, order_id: 28, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2e1db0  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,351 - logic_logger - INFO
....Item[32] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 32, order_id: 28, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2e1db0  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,351 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1545a0)   										 - 2026-12-11 18:20:00,351 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1545a0)   										 - 2026-12-11 18:20:00,351 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.350580, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb450  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,351 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.350580, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb450  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,351 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.350580, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb450  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,351 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1547c0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,356 - logic_logger - INFO
..Order[28] {Update - client} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.350580, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eba00  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,356 - logic_logger - INFO
..Order[28] {State fulfillment_status: Discount Review --approve_discount--> Submitted} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.350580, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eba00  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,356 - logic_logger - INFO
..Order[28] {Formula approved_by} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.350580, approved_by:  [None-->] sam, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eba00  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,356 - logic_logger - INFO
..Order[28] {Formula date_approved} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.350580, approved_by:  [None-->] sam, date_approved:  [None-->] 2026-12-11 18:20:00.356861, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eba00  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,356 - logic_logger - INFO
..Order[28] {Formula discount_percent} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.350580, approved_by:  [None-->] sam, date_approved:  [None-->] 2026-12-11 18:20:00.356861, discount_percent:  [0.0000-->] 10.0000, item_count: 1, green_quantity: 12  row: 0x10e0eba00  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,357 - logic_logger - INFO
....Item[32] {Update - Cascading order.discount_percent (,...)} id: 32, order_id: 28, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e1b3750  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,357 - logic_logger - INFO
....Item[32] {Formula discount_percent} id: 32, order_id: 28, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent:  [0.0000-->] 10.0000  row: 0x10e1b3750  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,357 - logic_logger - INFO
....Item[32] {Formula amount} id: 32, order_id: 28, product_id: 5, quantity: 12, amount:  [1308.0000000000-->] 1177.20, unit_price: 109.0000000000, green: True, discount_percent:  [0.0000-->] 10.0000  row: 0x10e1b3750  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,357 - logic_logger - INFO
......Order[28] {Update - Adjusting order: amount_total} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1177.2000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.350580, approved_by: sam, date_approved: 2026-12-11 18:20:00.356861, discount_percent: 10.0000, item_count: 1, green_quantity: 12  row: 0x10e0eba00  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,357 - logic_logger - INFO
......Order[28] {Event nesting suppressed: State} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1177.2000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.350580, approved_by: sam, date_approved: 2026-12-11 18:20:00.356861, discount_percent: 10.0000, item_count: 1, green_quantity: 12  row: 0x10e0eba00  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,357 - logic_logger - INFO
......Order[28] {Formula date_approved} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1177.2000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.350580, approved_by: sam, date_approved:  [2026-12-11 18:20:00.356861-->] 2026-12-11 18:20:00.358036, discount_percent: 10.0000, item_count: 1, green_quantity: 12  row: 0x10e0eba00  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,358 - logic_logger - INFO
........Customer[27] {Update - Adjusting customer: balance} id: 27, name: Test 1797042000334461000, balance:  [1308.0000000000-->] 1177.2000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e297950  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,358 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1547c0)   										 - 2026-12-11 18:20:00,359 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1547c0)   										 - 2026-12-11 18:20:00,359 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1177.2000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.350580, approved_by:  [None-->] sam, date_approved:  [None-->] 2026-12-11 18:20:00.358036, discount_percent:  [0.0000-->] 10.0000, item_count: 1, green_quantity: 12  row: 0x10e0eba00  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,359 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1177.2000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.350580, approved_by:  [None-->] sam, date_approved:  [None-->] 2026-12-11 18:20:00.358036, discount_percent:  [0.0000-->] 10.0000, item_count: 1, green_quantity: 12  row: 0x10e0eba00  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,359 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [1308.0000000000-->] 1177.2000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.350580, approved_by:  [None-->] sam, date_approved:  [None-->] 2026-12-11 18:20:00.358036, discount_percent:  [0.0000-->] 10.0000, item_count: 1, green_quantity: 12  row: 0x10e0eba00  session: 0x10e1547c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,359 - logic_logger - INFO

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
&emsp;&emsp;    And the order approved_by is not set  
&emsp;&emsp;    And the order discount_percent is 0  
&emsp;&emsp;    And the Green item discount_percent is 0  
&emsp;&emsp;    And the order amount_total is 1308  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Rejecting the discount keeps full price
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Rejecting the discount keeps full price (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,370 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eaea0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,370 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eaea0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,370 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eaea0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,370 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,371 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,372 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eaea0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,372 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eaea0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,372 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eaea0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,372 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e073130) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,375 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 29, product_id: 5, quantity: 12, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e2a3cf0  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,375 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 29, product_id: 5, quantity: 12, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e2a3cf0  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,375 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 29, product_id: 5, quantity: 12, amount: None, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e2a3cf0  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,376 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 29, product_id: 5, quantity: 12, amount: 1308.00, unit_price: 109.0000000000, green: True, discount_percent: 0  row: 0x10e2a3cf0  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,376 - logic_logger - INFO
....Order[29] {Update - Adjusting order: green_quantity, item_count, amount_total} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eb6c0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,376 - logic_logger - INFO
......Customer[28] {Update - Adjusting customer: balance} id: 28, name: Test 1797042000366461000, balance:  [0E-10-->] 1308.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2ce4d0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,376 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073130)   										 - 2026-12-11 18:20:00,377 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073130)   										 - 2026-12-11 18:20:00,377 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eb6c0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,377 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eb6c0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,377 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity:  [0-->] 12  row: 0x10e0eb6c0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,377 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154e20) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,381 - logic_logger - INFO
..Order[29] {Update - client} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb790  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,381 - logic_logger - INFO
..Order[29] {State fulfillment_status: Started --submit [green]--> Discount Review} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb790  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,382 - logic_logger - INFO
..Order[29] {Formula date_submitted} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.382368, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb790  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,382 - logic_logger - INFO
....Item[33] {Update - Cascading order.fulfillment_status (,...)} id: 33, order_id: 29, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2e0910  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,382 - logic_logger - INFO
....Item[33] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 33, order_id: 29, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2e0910  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,382 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154e20)   										 - 2026-12-11 18:20:00,383 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154e20)   										 - 2026-12-11 18:20:00,383 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.382368, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb790  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,383 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.382368, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb790  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,383 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Started-->] Discount Review, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.382368, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0eb790  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,383 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e155040) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,386 - logic_logger - INFO
..Order[29] {Update - client} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status: Discount Review, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.382368, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0ebee0  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,386 - logic_logger - INFO
..Order[29] {State fulfillment_status: Discount Review --reject_discount--> Submitted} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.382368, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0ebee0  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,386 - logic_logger - INFO
....Item[33] {Update - Cascading order.fulfillment_status (,...)} id: 33, order_id: 29, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2e0e10  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,387 - logic_logger - INFO
....Item[33] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 33, order_id: 29, product_id: 5, quantity: 12, amount: 1308.0000000000, unit_price: 109.0000000000, green: True, discount_percent: 0.0000  row: 0x10e2e0e10  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,387 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e155040)   										 - 2026-12-11 18:20:00,387 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e155040)   										 - 2026-12-11 18:20:00,387 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.382368, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0ebee0  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,387 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.382368, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0ebee0  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,387 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 1308.0000000000, fulfillment_status:  [Discount Review-->] Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.382368, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 12  row: 0x10e0ebee0  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,387 - logic_logger - INFO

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.ship_needs_paid  
  Item  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Shipping before payment is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e0738a0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,404 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0ead00  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,404 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ead00  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,405 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ead00  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,405 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,405 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,406 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ead00  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,406 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ead00  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,406 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ead00  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,406 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0729c0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,409 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 30, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e2a31b0  session: 0x10e0729c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,409 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 30, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e2a31b0  session: 0x10e0729c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,409 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 30, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a31b0  session: 0x10e0729c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,410 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 30, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a31b0  session: 0x10e0729c0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,410 - logic_logger - INFO
....Order[30] {Update - Adjusting order: item_count, amount_total} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,410 - logic_logger - INFO
......Customer[29] {Update - Adjusting customer: balance} id: 29, name: Test 1797042000400841000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e296950  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,410 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0729c0)   										 - 2026-12-11 18:20:00,411 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0729c0)   										 - 2026-12-11 18:20:00,412 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,412 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,412 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,412 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e155150) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,415 - logic_logger - INFO
..Order[30] {Update - client} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eaf70  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,415 - logic_logger - INFO
..Order[30] {State fulfillment_status: Started --submit--> Submitted} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eaf70  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,416 - logic_logger - INFO
..Order[30] {Formula date_submitted} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.416493, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eaf70  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,416 - logic_logger - INFO
....Item[34] {Update - Cascading order.fulfillment_status (,...)} id: 34, order_id: 30, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2e0230  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,416 - logic_logger - INFO
....Item[34] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 34, order_id: 30, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2e0230  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,417 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e155150)   										 - 2026-12-11 18:20:00,417 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e155150)   										 - 2026-12-11 18:20:00,417 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.416493, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eaf70  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,417 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.416493, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eaf70  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,417 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.416493, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eaf70  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,417 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154c00) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,420 - logic_logger - INFO
..Order[30] {Update - client} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.416493, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb6c0  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,420 - logic_logger - INFO
..Order[30] {State fulfillment_status: Submitted --ship--> Shipped} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.416493, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb6c0  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,420 - logic_logger - INFO
..Order[30] {Formula date_shipped} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.416493, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb6c0  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,420 - logic_logger - INFO
....Customer[29] {Update - Adjusting customer: balance} id: 29, name: Test 1797042000400841000, balance:  [150.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2b4ad0  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,420 - logic_logger - INFO
..Order[30] {Constraint Failure (Order.ship_needs_paid): Order 30 must be Paid before it is Shipped (it is Unpaid)} id: 30, notes: test, customer_id: 29, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.416493, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb6c0  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,421 - logic_logger - INFO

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Paid order ships (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,430 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb1e0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,430 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,430 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,431 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,431 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,432 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,432 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,432 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,432 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e073130) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,436 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 31, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e2a2670  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,436 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 31, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e2a2670  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,436 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 31, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a2670  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,436 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 31, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a2670  session: 0x10e073130  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,436 - logic_logger - INFO
....Order[31] {Update - Adjusting order: item_count, amount_total} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,436 - logic_logger - INFO
......Customer[30] {Update - Adjusting customer: balance} id: 30, name: Test 1797042000426717000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e1508d0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,437 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073130)   										 - 2026-12-11 18:20:00,438 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073130)   										 - 2026-12-11 18:20:00,438 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,438 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,438 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,438 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1545a0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,442 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,442 - logic_logger - INFO
..Order[31] {State fulfillment_status: Started --submit--> Submitted} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,443 - logic_logger - INFO
..Order[31] {Formula date_submitted} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,443 - logic_logger - INFO
....Item[35] {Update - Cascading order.fulfillment_status (,...)} id: 35, order_id: 31, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e0ce2b0  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,443 - logic_logger - INFO
....Item[35] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 35, order_id: 31, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e0ce2b0  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,443 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1545a0)   										 - 2026-12-11 18:20:00,443 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1545a0)   										 - 2026-12-11 18:20:00,443 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,444 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,444 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e1545a0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,444 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154c00) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,446 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,446 - logic_logger - INFO
..Order[31] {State payment_status: Unpaid --invoice--> Invoiced} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,447 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154c00)   										 - 2026-12-11 18:20:00,447 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154c00)   										 - 2026-12-11 18:20:00,447 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,447 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,447 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb860  session: 0x10e154c00  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,447 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e155150) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,450 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebba0  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,450 - logic_logger - INFO
..Order[31] {State payment_status: Invoiced --pay--> Paid} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebba0  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,450 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e155150)   										 - 2026-12-11 18:20:00,451 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e155150)   										 - 2026-12-11 18:20:00,451 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebba0  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,451 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebba0  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,451 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebba0  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,451 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1559d0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,454 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,454 - logic_logger - INFO
..Order[31] {State fulfillment_status: Submitted --ship--> Shipped} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,454 - logic_logger - INFO
..Order[31] {Formula date_shipped} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,454 - logic_logger - INFO
....Customer[30] {Update - Adjusting customer: balance} id: 30, name: Test 1797042000426717000, balance:  [150.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e300150  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,454 - logic_logger - INFO
....Item[35] {Update - Cascading order.fulfillment_status (,...)} id: 35, order_id: 31, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2e14f0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,455 - logic_logger - INFO
....Item[35] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 35, order_id: 31, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2e14f0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,455 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1559d0)   										 - 2026-12-11 18:20:00,455 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1559d0)   										 - 2026-12-11 18:20:00,456 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,456 - logic_logger - INFO
..Order[31] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,456 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,456 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 30, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.443079, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,456 - logic_logger - INFO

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Cancelling a Started order (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e0738a0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,467 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb790  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,467 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,467 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,468 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,468 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,469 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,469 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,469 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,469 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0739b0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,472 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 32, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e2a1a90  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,472 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 32, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e2a1a90  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,472 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 32, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a1a90  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,473 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 32, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a1a90  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,473 - logic_logger - INFO
....Order[32] {Update - Adjusting order: item_count, amount_total} id: 32, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebd40  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,473 - logic_logger - INFO
......Customer[31] {Update - Adjusting customer: balance} id: 31, name: Test 1797042000463543000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2cded0  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,473 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0739b0)   										 - 2026-12-11 18:20:00,474 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0739b0)   										 - 2026-12-11 18:20:00,474 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebd40  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,474 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebd40  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,474 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebd40  session: 0x10e0739b0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,474 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154050) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,478 - logic_logger - INFO
..Order[32] {Update - client} id: 32, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e154050  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,478 - logic_logger - INFO
..Order[32] {State fulfillment_status: Started --cancel--> Cancelled} id: 32, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e154050  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,479 - logic_logger - INFO
....Customer[31] {Update - Adjusting customer: balance} id: 31, name: Test 1797042000463543000, balance:  [150.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2943d0  session: 0x10e154050  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,479 - logic_logger - INFO
....Item[36] {Update - Cascading order.fulfillment_status (,...)} id: 36, order_id: 32, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e1b32f0  session: 0x10e154050  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,479 - logic_logger - INFO
....Item[36] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 36, order_id: 32, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e1b32f0  session: 0x10e154050  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,480 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154050)   										 - 2026-12-11 18:20:00,480 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154050)   										 - 2026-12-11 18:20:00,480 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e154050  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,480 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e154050  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,480 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Cancelled, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e154050  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,480 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: The ship date is set only by Ship ✅ (0.02 s)
&emsp;  Scenario: The ship date is set only by Ship  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    When sam sets the order date_shipped to 2026-01-01  
&emsp;&emsp;    Then the request is rejected with "date_shipped is set only by Ship"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: The ship date is set only by Ship
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. Constraint Order.date_shipped_by_ship  
  Item  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: The ship date is set only by Ship (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e155040) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,491 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0ebee0  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,491 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,491 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,491 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e155040)   										 - 2026-12-11 18:20:00,492 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e155040)   										 - 2026-12-11 18:20:00,493 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,493 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,493 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,493 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1548d0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,496 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 33, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e1b3d90  session: 0x10e1548d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,496 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 33, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e1b3d90  session: 0x10e1548d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,496 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 33, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3d90  session: 0x10e1548d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,497 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 33, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e1b3d90  session: 0x10e1548d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,497 - logic_logger - INFO
....Order[33] {Update - Adjusting order: item_count, amount_total} id: 33, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb6c0  session: 0x10e1548d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,497 - logic_logger - INFO
......Customer[32] {Update - Adjusting customer: balance} id: 32, name: Test 1797042000487345000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e301750  session: 0x10e1548d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,497 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1548d0)   										 - 2026-12-11 18:20:00,498 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1548d0)   										 - 2026-12-11 18:20:00,498 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb6c0  session: 0x10e1548d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,499 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb6c0  session: 0x10e1548d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,499 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb6c0  session: 0x10e1548d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,499 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154e20) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,503 - logic_logger - INFO
..Order[33] {Update - client} id: 33, notes: test, customer_id: 32, CreatedOn: None, date_shipped:  [None-->] 2026-01-01 00:00:00, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,504 - logic_logger - INFO
....Customer[32] {Update - Adjusting customer: balance} id: 32, name: Test 1797042000487345000, balance:  [150.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2b7250  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,504 - logic_logger - INFO
..Order[33] {Constraint Failure (Order.date_shipped_by_ship): Order 33: date_shipped is set only by Ship} id: 33, notes: test, customer_id: 32, CreatedOn: None, date_shipped:  [None-->] 2026-01-01 00:00:00, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e154e20  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,505 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancel is not allowed once Shipped ✅ (0.04 s)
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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Cancel is not allowed once Shipped (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,512 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0ebee0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,512 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,512 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,512 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,513 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,513 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,513 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,513 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebee0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,513 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e073020) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,516 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 34, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e2a2c10  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,517 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 34, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e2a2c10  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,517 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 34, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a2c10  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,517 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 34, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a2c10  session: 0x10e073020  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,517 - logic_logger - INFO
....Order[34] {Update - Adjusting order: item_count, amount_total} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e318120  session: 0x10e073020  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,517 - logic_logger - INFO
......Customer[33] {Update - Adjusting customer: balance} id: 33, name: Test 1797042000508119000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2cecd0  session: 0x10e073020  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,518 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073020)   										 - 2026-12-11 18:20:00,518 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073020)   										 - 2026-12-11 18:20:00,519 - logic_logger - INFO
....Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e318120  session: 0x10e073020  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,519 - logic_logger - INFO
....Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e318120  session: 0x10e073020  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,519 - logic_logger - INFO
....Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e318120  session: 0x10e073020  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,519 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e155150) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,523 - logic_logger - INFO
..Order[34] {Update - client} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318050  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,523 - logic_logger - INFO
..Order[34] {State fulfillment_status: Started --submit--> Submitted} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318050  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,523 - logic_logger - INFO
..Order[34] {Formula date_submitted} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318050  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,523 - logic_logger - INFO
....Item[38] {Update - Cascading order.fulfillment_status (,...)} id: 38, order_id: 34, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2e0d70  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,524 - logic_logger - INFO
....Item[38] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 38, order_id: 34, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2e0d70  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,524 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e155150)   										 - 2026-12-11 18:20:00,524 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e155150)   										 - 2026-12-11 18:20:00,524 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318050  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,524 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318050  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,524 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318050  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,524 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154d10) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,527 - logic_logger - INFO
..Order[34] {Update - client} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318460  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,527 - logic_logger - INFO
..Order[34] {State payment_status: Unpaid --invoice--> Invoiced} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318460  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,527 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154d10)   										 - 2026-12-11 18:20:00,528 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154d10)   										 - 2026-12-11 18:20:00,528 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318460  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,528 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318460  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,528 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318460  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,528 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1559d0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,531 - logic_logger - INFO
..Order[34] {Update - client} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318390  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,531 - logic_logger - INFO
..Order[34] {State payment_status: Invoiced --pay--> Paid} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318390  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,531 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1559d0)   										 - 2026-12-11 18:20:00,531 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1559d0)   										 - 2026-12-11 18:20:00,532 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318390  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,532 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318390  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,532 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318390  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,532 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154380) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,534 - logic_logger - INFO
..Order[34] {Update - client} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318600  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,534 - logic_logger - INFO
..Order[34] {State fulfillment_status: Submitted --ship--> Shipped} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318600  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,535 - logic_logger - INFO
..Order[34] {Formula date_shipped} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318600  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,535 - logic_logger - INFO
....Customer[33] {Update - Adjusting customer: balance} id: 33, name: Test 1797042000508119000, balance:  [150.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e300250  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,535 - logic_logger - INFO
....Item[38] {Update - Cascading order.fulfillment_status (,...)} id: 38, order_id: 34, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2e2670  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,536 - logic_logger - INFO
....Item[38] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 38, order_id: 34, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2e2670  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,536 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154380)   										 - 2026-12-11 18:20:00,536 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154380)   										 - 2026-12-11 18:20:00,536 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318600  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,537 - logic_logger - INFO
..Order[34] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318600  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,537 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318600  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,537 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test, customer_id: 33, CreatedOn: None, date_shipped:  [None-->] 2026-12-11, amount_total: 150.0000000000, fulfillment_status:  [Submitted-->] Shipped, payment_status: Paid, date_submitted: 2026-12-11 18:20:00.523864, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318600  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,537 - logic_logger - INFO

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: A rejected action sent by PATCH is a 400 with the reason (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e155370) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,571 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb6c0  session: 0x10e155370  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,571 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb6c0  session: 0x10e155370  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,571 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb6c0  session: 0x10e155370  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,571 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e155370)   										 - 2026-12-11 18:20:00,572 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e155370)   										 - 2026-12-11 18:20:00,572 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb6c0  session: 0x10e155370  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,572 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb6c0  session: 0x10e155370  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,572 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb6c0  session: 0x10e155370  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,572 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e072be0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,576 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 36, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e0cedf0  session: 0x10e072be0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,576 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 36, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e0cedf0  session: 0x10e072be0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,576 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 36, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e0cedf0  session: 0x10e072be0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,577 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 36, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e0cedf0  session: 0x10e072be0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,577 - logic_logger - INFO
....Order[36] {Update - Adjusting order: item_count, amount_total} id: 36, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e072be0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,577 - logic_logger - INFO
......Customer[35] {Update - Adjusting customer: balance} id: 35, name: Test 1797042000566949000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2ce450  session: 0x10e072be0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,577 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072be0)   										 - 2026-12-11 18:20:00,578 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072be0)   										 - 2026-12-11 18:20:00,578 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e072be0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,578 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e072be0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,578 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: test, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e072be0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,578 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: The discount is set only by Approve Discount ✅ (0.02 s)
&emsp;  Scenario: The discount is set only by Approve Discount  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 1 Gadget  
&emsp;&emsp;    When sam sets the order discount_percent to 10  
&emsp;&emsp;    Then the request is rejected with "the discount is set only by Approve Discount"  
&emsp;&emsp;    And the order discount_percent is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: The discount is set only by Approve Discount
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. Constraint Order.discount_by_approval  
  Item  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: The discount is set only by Approve Discount (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e154050) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,592 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb790  session: 0x10e154050  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,592 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e154050  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,592 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e154050  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,592 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154050)   										 - 2026-12-11 18:20:00,593 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154050)   										 - 2026-12-11 18:20:00,593 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e154050  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,593 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e154050  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,593 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb790  session: 0x10e154050  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,593 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1559d0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,596 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 37, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e2a3750  session: 0x10e1559d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,597 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 37, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e2a3750  session: 0x10e1559d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,597 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 37, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a3750  session: 0x10e1559d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,597 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 37, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a3750  session: 0x10e1559d0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,597 - logic_logger - INFO
....Order[37] {Update - Adjusting order: item_count, amount_total} id: 37, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e318050  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,597 - logic_logger - INFO
......Customer[36] {Update - Adjusting customer: balance} id: 36, name: Test 1797042000588086000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2b77d0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,598 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1559d0)   										 - 2026-12-11 18:20:00,598 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1559d0)   										 - 2026-12-11 18:20:00,599 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e318050  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,599 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e318050  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,599 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e318050  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,599 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e155150) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,603 - logic_logger - INFO
..Order[37] {Update - client} id: 37, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent:  [0.0000-->] 10, item_count: 1, green_quantity: 0  row: 0x10e3181f0  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,603 - logic_logger - INFO
..Order[37] {Constraint Failure (Order.discount_by_approval): Order 37: the discount is set only by Approve Discount} id: 37, notes: test, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent:  [0.0000-->] 10, item_count: 1, green_quantity: 0  row: 0x10e3181f0  session: 0x10e155150  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,604 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: An Item's discount follows its Order ✅ (0.02 s)
&emsp;  Scenario: An Item's discount follows its Order  
&emsp;&emsp;    Given a new customer with credit limit 5000  
&emsp;&emsp;    And a new order for the customer  
&emsp;&emsp;    And the order has 11 Green  
&emsp;&emsp;    When sam changes the Green item discount_percent to 50  
&emsp;&emsp;    Then the request is rejected with "the discount follows its Order"  
&emsp;&emsp;    And the Green item discount_percent is 0  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    11. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    12. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    13. Derive Item.green as Copy(product.green)  
    14. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: State cannot be set directly (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e1545a0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,635 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e3182c0  session: 0x10e1545a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,635 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e3182c0  session: 0x10e1545a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,635 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e3182c0  session: 0x10e1545a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,635 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1545a0)   										 - 2026-12-11 18:20:00,636 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1545a0)   										 - 2026-12-11 18:20:00,636 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e3182c0  session: 0x10e1545a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,636 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e3182c0  session: 0x10e1545a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,636 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e3182c0  session: 0x10e1545a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,636 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e073ce0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,640 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 39, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e0cf110  session: 0x10e073ce0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,640 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 39, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e0cf110  session: 0x10e073ce0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,640 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 39, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e0cf110  session: 0x10e073ce0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,640 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 39, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e0cf110  session: 0x10e073ce0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,640 - logic_logger - INFO
....Order[39] {Update - Adjusting order: item_count, amount_total} id: 39, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,640 - logic_logger - INFO
......Customer[38] {Update - Adjusting customer: balance} id: 38, name: Test 1797042000630997000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2ce3d0  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,641 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073ce0)   										 - 2026-12-11 18:20:00,642 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073ce0)   										 - 2026-12-11 18:20:00,642 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,642 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,642 - logic_logger - INFO
....Order[39] {AfterFlush Event} id: 39, notes: test, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eb1e0  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,642 - logic_logger - INFO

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
```
**Logic Log** in Scenario: Order notes change while Started (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e154d10) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,653 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0ebad0  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,653 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,653 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,653 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154d10)   										 - 2026-12-11 18:20:00,654 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154d10)   										 - 2026-12-11 18:20:00,655 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,655 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,655 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,655 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154af0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,659 - logic_logger - INFO
..Order[40] {Update - client} id: 40, notes:  [test-->] changed 1797042000657446000, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 0, green_quantity: 0  row: 0x10e3187a0  session: 0x10e154af0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,659 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154af0)   										 - 2026-12-11 18:20:00,660 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154af0)   										 - 2026-12-11 18:20:00,660 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes:  [test-->] changed 1797042000657446000, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 0, green_quantity: 0  row: 0x10e3187a0  session: 0x10e154af0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,660 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes:  [test-->] changed 1797042000657446000, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 0, green_quantity: 0  row: 0x10e3187a0  session: 0x10e154af0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,660 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes:  [test-->] changed 1797042000657446000, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0E-10, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 0, green_quantity: 0  row: 0x10e3187a0  session: 0x10e154af0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,660 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Submitted order cannot be changed ✅ (0.04 s)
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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. Constraint Order.order_locked  
  Item  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.unit_price as Copy(product.unit_price)  
    17. Constraint Item.item_locked  
```
**Logic Log** in Scenario: Submitted order cannot be changed (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e155040) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,668 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e3186d0  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,668 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e3186d0  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,668 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e3186d0  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,668 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e155040)   										 - 2026-12-11 18:20:00,669 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e155040)   										 - 2026-12-11 18:20:00,670 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e3186d0  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,670 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e3186d0  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,670 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e3186d0  session: 0x10e155040  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,670 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e072cf0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,673 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 41, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e2a27b0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,673 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 41, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e2a27b0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,673 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 41, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a27b0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,674 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 41, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a27b0  session: 0x10e072cf0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,674 - logic_logger - INFO
....Order[41] {Update - Adjusting order: item_count, amount_total} id: 41, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,674 - logic_logger - INFO
......Customer[40] {Update - Adjusting customer: balance} id: 40, name: Test 1797042000664114000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e297cd0  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,674 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,675 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072cf0)   										 - 2026-12-11 18:20:00,675 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,675 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,675 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eaa90  session: 0x10e072cf0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,675 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e072be0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,679 - logic_logger - INFO
..Order[41] {Update - client} id: 41, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e072be0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,679 - logic_logger - INFO
..Order[41] {State fulfillment_status: Started --submit--> Submitted} id: 41, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e072be0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,680 - logic_logger - INFO
..Order[41] {Formula date_submitted} id: 41, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.680201, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e072be0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,680 - logic_logger - INFO
....Item[44] {Update - Cascading order.fulfillment_status (,...)} id: 44, order_id: 41, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a28f0  session: 0x10e072be0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,680 - logic_logger - INFO
....Item[44] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 44, order_id: 41, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2a28f0  session: 0x10e072be0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,680 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e072be0)   										 - 2026-12-11 18:20:00,680 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e072be0)   										 - 2026-12-11 18:20:00,681 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.680201, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e072be0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,681 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.680201, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e072be0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,681 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.680201, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb450  session: 0x10e072be0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,681 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0729c0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,684 - logic_logger - INFO
..Order[41] {Update - client} id: 41, notes:  [test-->] changed 1797042000682394000, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.680201, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb860  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,684 - logic_logger - INFO
..Order[41] {Constraint Failure (Order.order_locked): Order 41 is Submitted: it can be changed only by its actions} id: 41, notes:  [test-->] changed 1797042000682394000, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.680201, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb860  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,684 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Order Payment  

&nbsp;
&nbsp;

#### Scenario: Invoice before submit is rejected ✅ (0.04 s)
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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. Constraint Order.invoice_needs_submitted  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Invoice before submit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e0738a0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,720 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10dcef110  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,720 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10dcef110  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,720 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10dcef110  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,720 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,721 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0738a0)   										 - 2026-12-11 18:20:00,722 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10dcef110  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,722 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10dcef110  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,722 - logic_logger - INFO
..Order[42] {AfterFlush Event} id: 42, notes: test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10dcef110  session: 0x10e0738a0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,722 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e073ce0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,726 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 42, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e2a14f0  session: 0x10e073ce0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,726 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 42, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e2a14f0  session: 0x10e073ce0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,726 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 42, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a14f0  session: 0x10e073ce0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,726 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 42, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a14f0  session: 0x10e073ce0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,726 - logic_logger - INFO
....Order[42] {Update - Adjusting order: item_count, amount_total} id: 42, notes: test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eba00  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,726 - logic_logger - INFO
......Customer[41] {Update - Adjusting customer: balance} id: 41, name: Test 1797042000700333000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e2cead0  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,727 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073ce0)   										 - 2026-12-11 18:20:00,727 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073ce0)   										 - 2026-12-11 18:20:00,728 - logic_logger - INFO
....Order[42] {AfterFlush Event} id: 42, notes: test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eba00  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,728 - logic_logger - INFO
....Order[42] {AfterFlush Event} id: 42, notes: test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eba00  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,728 - logic_logger - INFO
....Order[42] {AfterFlush Event} id: 42, notes: test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0eba00  session: 0x10e073ce0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,728 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e073790) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,732 - logic_logger - INFO
..Order[42] {Update - client} id: 42, notes: test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb5f0  session: 0x10e073790  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,732 - logic_logger - INFO
..Order[42] {State payment_status: Unpaid --invoice--> Invoiced} id: 42, notes: test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status:  [Unpaid-->] Invoiced, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb5f0  session: 0x10e073790  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,732 - logic_logger - INFO
..Order[42] {Constraint Failure (Order.invoice_needs_submitted): Order 42 must be Submitted before it is Invoiced (it is Started)} id: 42, notes: test, customer_id: 41, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status:  [Unpaid-->] Invoiced, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0eb5f0  session: 0x10e073790  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,733 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Pay before invoice is rejected ✅ (0.02 s)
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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
  Item  
    12. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    13. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    14. Derive Item.green as Copy(product.green)  
    15. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Pay before invoice is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e154e20) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,742 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0eb930  session: 0x10e154e20  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,743 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb930  session: 0x10e154e20  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,743 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb930  session: 0x10e154e20  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,743 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154e20)   										 - 2026-12-11 18:20:00,744 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154e20)   										 - 2026-12-11 18:20:00,744 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb930  session: 0x10e154e20  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,744 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb930  session: 0x10e154e20  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,744 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0eb930  session: 0x10e154e20  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,744 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154d10) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,747 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 43, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e0ce2b0  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,747 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 43, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e0ce2b0  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,747 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 43, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e0ce2b0  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,748 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 43, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e0ce2b0  session: 0x10e154d10  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,748 - logic_logger - INFO
....Order[43] {Update - Adjusting order: item_count, amount_total} id: 43, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,748 - logic_logger - INFO
......Customer[42] {Update - Adjusting customer: balance} id: 42, name: Test 1797042000738451000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e1844d0  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,749 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154d10)   										 - 2026-12-11 18:20:00,749 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154d10)   										 - 2026-12-11 18:20:00,750 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,750 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,750 - logic_logger - INFO
....Order[43] {AfterFlush Event} id: 43, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0ea4e0  session: 0x10e154d10  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,750 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e073130) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,754 - logic_logger - INFO
..Order[43] {Update - client} id: 43, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,754 - logic_logger - INFO
..Order[43] {State fulfillment_status: Started --submit--> Submitted} id: 43, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,754 - logic_logger - INFO
..Order[43] {Formula date_submitted} id: 43, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.754695, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,754 - logic_logger - INFO
....Item[46] {Update - Cascading order.fulfillment_status (,...)} id: 46, order_id: 43, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e0ab1b0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,755 - logic_logger - INFO
....Item[46] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 46, order_id: 43, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e0ab1b0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,755 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e073130)   										 - 2026-12-11 18:20:00,755 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e073130)   										 - 2026-12-11 18:20:00,755 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.754695, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,755 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.754695, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,755 - logic_logger - INFO
..Order[43] {AfterFlush Event} id: 43, notes: test, customer_id: 42, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.754695, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0ebad0  session: 0x10e073130  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,755 - logic_logger - INFO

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
    1. Derive Customer.balance as Sum(Order.amount_total Where lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2)  
  Order  
    2. Derive Order.date_submitted as Formula (set on when_condition) (1): Rule.formula(derive=models.Order.date_submitted,  [...]  
    3. Derive Order.date_shipped as Formula (set on when_condition) (5): Rule.formula(derive=models.Order.date_shipped, as [...]  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.approved_by as Formula (set on when_condition) (2): approving = lambda row: row.fulfillment_action == [...]  
    6. Derive Order.date_approved as Formula (set on when_condition) (3): approving = lambda row: row.fulfillment_action == [...]  
    7. Derive Order.discount_percent as Formula (set on when_condition) (4): approving = lambda row: row.fulfillment_action == [...]  
    8. Derive Order.green_quantity as Sum(Item.quantity Where Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True))  
    9. Derive Order.item_count as Count(Item Where  - None)  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. State Rule Order.fulfillment_status (action: fulfillment_action)  
    12. State Rule Order.payment_status (action: payment_action)  
  Item  
    13. Derive Item.discount_percent as Formula (1): Rule.formula(derive=models.Item.discount_percent, [...]  
    14. Derive Item.amount as Formula (2): Rule.formula(derive=models.Item.amount, as_expres [...]  
    15. Derive Item.green as Copy(product.green)  
    16. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Submitted order is invoiced and paid (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e0739b0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,765 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: None, payment_status: None, date_submitted: None, approved_by: None, date_approved: None, discount_percent: None, item_count: None, green_quantity: None  row: 0x10e0ea750  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,766 - logic_logger - INFO
..Order[None] {server_defaults: fulfillment_status payment_status discount_percent item_count green_quantity } id: None, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: None, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,766 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total item_count green_quantity } id: None, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,766 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0739b0)   										 - 2026-12-11 18:20:00,767 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0739b0)   										 - 2026-12-11 18:20:00,767 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,767 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,767 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 0, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0, item_count: 0, green_quantity: 0  row: 0x10e0ea750  session: 0x10e0739b0  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,767 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e154380) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,770 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 44, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: None  row: 0x10e2a27b0  session: 0x10e154380  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,770 - logic_logger - INFO
..Item[None] {server_defaults: discount_percent } id: None, order_id: 44, product_id: 1, quantity: 1, amount: None, unit_price: None, green: None, discount_percent: 0  row: 0x10e2a27b0  session: 0x10e154380  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,770 - logic_logger - INFO
..Item[None] {copy_rules for role: product - green, unit_price} id: None, order_id: 44, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a27b0  session: 0x10e154380  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,771 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 44, product_id: 1, quantity: 1, amount: 150.00, unit_price: 150.0000000000, green: False, discount_percent: 0  row: 0x10e2a27b0  session: 0x10e154380  ins_upd_dlt: ins, initial: ins - 2026-12-11 18:20:00,771 - logic_logger - INFO
....Order[44] {Update - Adjusting order: item_count, amount_total} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,771 - logic_logger - INFO
......Customer[43] {Update - Adjusting customer: balance} id: 43, name: Test 1797042000761722000, balance:  [0E-10-->] 150.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10e296450  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,771 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e154380)   										 - 2026-12-11 18:20:00,772 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e154380)   										 - 2026-12-11 18:20:00,772 - logic_logger - INFO
....Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,772 - logic_logger - INFO
....Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,772 - logic_logger - INFO
....Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count:  [0-->] 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e154380  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,772 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e1559d0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,776 - logic_logger - INFO
..Order[44] {Update - client} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Started, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318460  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,776 - logic_logger - INFO
..Order[44] {State fulfillment_status: Started --submit--> Submitted} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted: None, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318460  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,777 - logic_logger - INFO
..Order[44] {Formula date_submitted} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318460  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,777 - logic_logger - INFO
....Item[47] {Update - Cascading order.fulfillment_status (,...)} id: 47, order_id: 44, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2e09b0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,777 - logic_logger - INFO
....Item[47] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]} id: 47, order_id: 44, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000, green: False, discount_percent: 0.0000  row: 0x10e2e09b0  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,777 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e1559d0)   										 - 2026-12-11 18:20:00,777 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e1559d0)   										 - 2026-12-11 18:20:00,778 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318460  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,778 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318460  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,778 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status:  [Started-->] Submitted, payment_status: Unpaid, date_submitted:  [None-->] 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e318460  session: 0x10e1559d0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,778 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e155040) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,780 - logic_logger - INFO
..Order[44] {Update - client} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Unpaid, date_submitted: 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e3181f0  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,780 - logic_logger - INFO
..Order[44] {State payment_status: Unpaid --invoice--> Invoiced} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e3181f0  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,781 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e155040)   										 - 2026-12-11 18:20:00,781 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e155040)   										 - 2026-12-11 18:20:00,782 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e3181f0  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,782 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e3181f0  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,782 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Unpaid-->] Invoiced, date_submitted: 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e3181f0  session: 0x10e155040  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,782 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e0729c0) (sqlalchemy before_flush)			 - 2026-12-11 18:20:00,786 - logic_logger - INFO
..Order[44] {Update - client} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status: Invoiced, date_submitted: 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,786 - logic_logger - INFO
..Order[44] {State payment_status: Invoiced --pay--> Paid} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,787 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e0729c0)   										 - 2026-12-11 18:20:00,787 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e0729c0)   										 - 2026-12-11 18:20:00,787 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,787 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,787 - logic_logger - INFO
..Order[44] {AfterFlush Event} id: 44, notes: test, customer_id: 43, CreatedOn: None, date_shipped: None, amount_total: 150.0000000000, fulfillment_status: Submitted, payment_status:  [Invoiced-->] Paid, date_submitted: 2026-12-11 18:20:00.777258, approved_by: None, date_approved: None, discount_percent: 0.0000, item_count: 1, green_quantity: 0  row: 0x10e0e9570  session: 0x10e0729c0  ins_upd_dlt: upd, initial: upd - 2026-12-11 18:20:00,787 - logic_logger - INFO

```
</details>

&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/basic_demo_states/test/api_logic_server_behave/behave_run.py completed at December 11, 2026 18:20:00  
Behave run time: 1.295 s  


&nbsp;
&nbsp;

## Provenance

| | |
|---|---|
| Generated | December 11, 2026 18:20 |
| Generator | `requirements_traceability_report.py` 2.27 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 a19673a13fa0) |
| Tests last ran | December 11, 2026 18:20 |
| Project | basic_demo_states |
| Project created | December 11, 2026 14:57:21 |
| Requirement files read | `docs/requirements/app_integration/requirements.md` (sha256 753c0cfb)<br>`docs/requirements/check_credit/requirements.md` (sha256 26fca282)<br>`docs/requirements/order_fulfillment/requirements.md` (sha256 58c0de66)<br>`docs/requirements/order_payment/requirements.md` (sha256 d638becd) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

