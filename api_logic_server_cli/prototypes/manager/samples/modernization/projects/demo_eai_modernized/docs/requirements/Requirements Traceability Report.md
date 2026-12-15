# Requirements Traceability Report (RTR)

*Unlike most requirements documents, this one is derived from the running system, so it cannot drift from what the system does. That is possible because the logic is rules, not code: declarations you can read, enforced on every update. Each requirement is shown with the rules that implement it and the tests that prove it.*


**Project:** demo_eai_modernized &nbsp;|&nbsp; **Generated:** December 15, 2026 09:44 &nbsp;|&nbsp; **Rules:** 11 &nbsp;|&nbsp; **Test scenarios:** 36 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.41

**Last test run:** December 01, 2026 17:50, took 2.1 s (327h 54m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 6 requirements implemented; all tested; all 36 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 36 passed, 0 failed (December 01, 2026 17:50, 327h 54m ago); took 2.1 s |
| Rules | 11 (7 declarative, 4 Python events) |
| Modernization | built from legacy code: see [Modernization Report.md](Modernization%20Report.md) for what was read, what was built, and the declarative share |
| Rule coverage | 10 of 11 rules ran in tests; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **4 to review** 🔴, 9 FYI 🟡: the assumptions the AI made beyond the requirements ([order_entry/ad-libs.md](order_entry/ad-libs.md)) |
| Security | enabled (Keycloak provider); 1 role, 2 row-level grants |
| Messages and APIs | 2 Kafka topics in, 1 out; 5 HTTP endpoints |
| Kafka | live (localhost:9092): subscribe tested through the broker; outbound messages checked in the log |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._



&nbsp;

### What flows in and out

```mermaid
flowchart LR
    sys[["demo_eai_modernized<br/>11 rules, enforced at every commit"]]
    app("Admin App, JSON:API, agents") --> sys
    kin0[/"Kafka: order_b2b"/] --> sys
    hin0("POST /OrderB2B") --> sys
    sys -.-> hget0("Order b2b: /health, /kafka_log")
```

_Not drawn: `order_b2b_processed`, which the system both publishes and consumes (an internal step; see the table)._

_Each arrow is a row of [Messages and APIs](#messages-and-apis) (dotted: data read on request). Every path in goes through the same rules._

**About this project** _(from [readme_standard.md](../../readme_standard.md))_

This is the modernized demo_eai order-entry system, rebuilt from the legacy Flask application's own database: customers,
products, suppliers, orders and items. Eleven declarative rules replace the legacy session listeners: item prices are
copied from products, item amounts and order totals are derived, a customer's balance is the sum of unshipped orders and
may not exceed the credit limit, and product supplier counts are maintained. Partner orders arrive by Kafka (topic
`order_b2b`) or `POST /OrderB2B` and pass through the same rules; shipped orders are published to Kafka topic
`order_shipping`. Keycloak secures the API, and sales users see only qualifying customers.

See [project_creation_report.md](../../docs/requirements/project_creation_report.md) for how this was built.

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
| Requirements | 6 |
| Implemented (at least one file) | 6 of 6 |
| Tested (at least one scenario) | 6 of 6 |
| Processes | 1: Order Entry |
| Use cases | 2: Place Order, Ship Order |
| Implementation not traced to a requirement | none |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 36 passed, 0 failed; took 2.1 s |
| Scenarios with a logic log | 32 of 36 |
| Rules seen in at least one scenario's log | 10 of 11 (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

_Test results are as current as the last run (see the header). A gap is any requirement with no implementation or no test._

<details markdown>
<summary>How to read this table</summary>

Test results are read from `logs/behave.log`, so they are only as current as that run. Not recorded here: which version of a requirement the code was built against, and which clause of a requirement a given rule serves.

</details>



&nbsp;

### Traceability matrix

This is the requirements traceability matrix (RTM) that auditors expect: each requirement, what implements it, and the tests that cover it. The sections that follow go further, with the logs that show the rules ran.


<details markdown>
<summary>Show the matrix: 6 requirements, the files that implement them, and their tests</summary>

| Process | Use case | Requirement | Implemented by | Rules | Tests |
|---|---|---|---|---|---|
| Order Entry | Place Order | §2 Place Order: Item Pricing | [logic/logic_discovery/order_entry/place_order/item_pricing.py](../../logic/logic_discovery/order_entry/place_order/item_pricing.py) | 2 | ✅ 4 scenarios: 4 passed |
| Order Entry | Place Order | §3 Place Order: Order Total | [logic/logic_discovery/order_entry/place_order/order_total.py](../../logic/logic_discovery/order_entry/place_order/order_total.py) | 2 | ✅ 6 scenarios: 6 passed |
| Order Entry | Ship Order | §5 Ship Order: Shipping Message | [logic/logic_discovery/order_entry/ship_order/shipping_message.py](../../logic/logic_discovery/order_entry/ship_order/shipping_message.py)<br>[integration/kafka/kafka_publish_discovery/order_shipping.py](../../integration/kafka/kafka_publish_discovery/order_shipping.py)<br>[api/api_discovery/order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) | 1 | ✅ 4 scenarios: 4 passed |
| Order Entry | - | §4 Check Credit | [logic/logic_discovery/order_entry/check_credit.py](../../logic/logic_discovery/order_entry/check_credit.py) | 2 | ✅ 8 scenarios: 8 passed |
| Order Entry | - | §6 B2B Order Intake | [logic/logic_discovery/order_entry/b2b_order_intake.py](../../logic/logic_discovery/order_entry/b2b_order_intake.py)<br>[integration/kafka/kafka_subscribe_discovery/order_b2b.py](../../integration/kafka/kafka_subscribe_discovery/order_b2b.py)<br>[integration/OrderB2BMapper.py](../../integration/OrderB2BMapper.py)<br>[api/api_discovery/order_b2b_kafka_consume_debug.py](../../api/api_discovery/order_b2b_kafka_consume_debug.py)<br>[api/api_discovery/order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) | 3 | ✅ 11 scenarios: 11 passed |
| - | - | §7 System: Security | [api/api_discovery/order_b2b_service.py](../../api/api_discovery/order_b2b_service.py)<br>[security/declare_security.py](../../security/declare_security.py) | 0 | ✅ 3 scenarios: 3 passed |

</details>



&nbsp;

### Rule coverage by tests

**10 of 11 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `Order.early_row_event → _created_on_default()` | §6 B2B Order Intake | 23: A partner order posted to /OrderB2B is created and priced; A partner order over the credit limit is rejected; An inbound order message delivered to topic order_b2b creates the order; +20 more |
| `Item: quantity is not None and quantity > 0` | §6 B2B Order Intake | 1: A REST item with zero quantity is rejected |
| `OrderB2bMessage.after_flush_row_event → _publish_order_b2b_blob()` | §6 B2B Order Intake | 2: An inbound order message delivered to topic order_b2b creates the order; A rejected inbound message is recorded on its blob (live Kafka only) |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None` | §4 Check Credit | 23: A partner order posted to /OrderB2B is created and priced; A partner order over the credit limit is rejected; An inbound order message delivered to topic order_b2b creates the order; +20 more |
| `Customer: credit_limit is None or balance <= credit_limit` | §4 Check Credit | 3: A partner order over the credit limit is rejected; An order over the credit limit is rejected; Lowering the credit limit below the balance is rejected |
| `Item.unit_price = copy of Product.unit_price` | §2 Place Order: Item Pricing | 22: A partner order posted to /OrderB2B is created and priced; A partner order over the credit limit is rejected; An inbound order message delivered to topic order_b2b creates the order; +19 more |
| `Item.amount = D(quantity) * D(unit_price)` | §2 Place Order: Item Pricing | 22: A partner order posted to /OrderB2B is created and priced; A partner order over the credit limit is rejected; An inbound order message delivered to topic order_b2b creates the order; +19 more |
| `Order.amount_total = sum(Item.amount)` | §3 Place Order: Order Total | 22: A partner order posted to /OrderB2B is created and priced; A partner order over the credit limit is rejected; An inbound order message delivered to topic order_b2b creates the order; +19 more |
| `Product.count_suppliers = count(ProductSupplier)` | §3 Place Order: Order Total | 1: Product supplier count follows its supplier links |
| `Order.after_flush_row_event → _publish_order_shipping() [when date_shipped is not None]` | §5 Ship Order: Shipping Message | 22: A partner order posted to /OrderB2B is created and priced; An inbound order message delivered to topic order_b2b creates the order; A REST item with zero quantity is rejected; +19 more |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |

</details>


_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**11 rules implement these requirements** (7 declarative, 4 Python events).

Each requirement below is shown with the rules that implement it. **The rules are what runs:** the engine enforces them on every change to the data, from every source (Admin App, API, messages), so they cannot be skipped. Read a requirement beside its rules, and you have traced it from business policy to the running system.

_Declarative rules are shown exactly as declared. Events are Python code: the report shows what each one says it does (its docstring), not an analysis of the code. Where a logic diagram is shown, click it to see how the rules connect._

<details markdown>
<summary>How to create or refresh the logic diagrams</summary>

Needs Graphviz (`brew install graphviz`). Tell your AI assistant:

```
create logic diagram for each requirement
```

or run this from the Manager root (`manager`):

```
python system/ApiLogicServer-Internal-Dev/logic_diagram_gv.py samples/modernization/projects/demo_eai_modernized --each
```

Each diagram is saved under `docs/requirements/<name>/logic_diagrams/`. Then regenerate this report (`python requirements_traceability_report.py run`, from `test/api_logic_server_behave`).

</details>

&nbsp;


#### §2 Place Order: Item Pricing

Process: Order Entry

Use case: Place Order

Tests: ✅ 4 scenarios: 4 passed

```
Feature: Item Pricing

**R1. Item unit price is copied from the product.** When an item is created, or its product is changed, its `unit_price` is set to the product's `unit_price`. A later change to the product's price does not change existing items.
**Pattern:** copy (snapshot).
*Source:* `app/logic.py` lines 34–35. The legacy data confirms the snapshot: item 4 has `unit_price` 75 while its product (3, Thingamajig) is now 5075.

**R2. Item amount.** An item's `amount` = `quantity` × `unit_price`, recomputed whenever the item is saved. No rounding.
**Pattern:** formula.
*Source:* `app/logic.py` line 36.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Item.unit_price = copy of Product.unit_price` | copy | declarative |  | [item_pricing.py](../../logic/logic_discovery/order_entry/place_order/item_pricing.py) |
| `Item.amount = D(quantity) * D(unit_price)` | formula | declarative |  | [item_pricing.py](../../logic/logic_discovery/order_entry/place_order/item_pricing.py) |

<details markdown>
<summary>Logic diagram: item_pricing</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: item_pricing](item_pricing/logic_diagrams/logic_diagram_item_pricing.svg)

</td>
<td width="35%">

**Rules**

1. `unit_price = copy(unit_price)`<br>
2. `amount = D(quantity) * D(unit_price)`

</td>
</tr></table>

</details>

#### §3 Place Order: Order Total

Process: Order Entry

Use case: Place Order

Tests: ✅ 6 scenarios: 6 passed

```
Feature: Order Total

**R3. Order amount total.** An order's `amount_total` = the sum of its items' `amount` (0 when it has none). It is adjusted when an item is added, changed, deleted, or moved to another order (both orders adjust).
**Pattern:** sum.
*Source:* `app/logic.py` lines 37–39, 52–54, 70–75.

**Finding:** **recomputed from scratch.** The legacy re-sums every touched order with `SELECT COALESCE(SUM(amount), 0)` (line 74–75), and then has to expire the ORM's cached values because the raw UPDATE bypassed it (lines 86–90). A sum rule adjusts by the changed item's delta instead.

**R4. Deleting an order deletes its items.**
**Pattern:** cascade delete [inferred: not in the pattern table; a relationship cascade in the model, not a rule].
*Source:* `app/logic.py` lines 55–58.

**R5. An order needs an existing customer, an item an existing product.** Saving an order whose customer does not exist fails with `customer <id> not found`; saving an item whose product does not exist fails with `product <id> not found` (HTTP 400).
**Pattern:** constraint (parent must exist).
*Source:* `app/logic.py` lines 31–33, 41–42; `app/api.py` lines 61–64.

**Finding:** an item's `order_id` is nullable (`app/models.py` line 38, DDL). An item with no order is accepted and simply belongs to no total (`app/logic.py` line 72 discards the `None`).
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Order.amount_total = sum(Item.amount)` | sum | declarative |  | [order_total.py](../../logic/logic_discovery/order_entry/place_order/order_total.py) |
| `Product.count_suppliers = count(ProductSupplier)` | count | declarative |  | [order_total.py](../../logic/logic_discovery/order_entry/place_order/order_total.py) |

<details markdown>
<summary>Logic diagram: order_total</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: order_total](order_total/logic_diagrams/logic_diagram_order_total.svg)

</td>
<td width="35%">

**Rules**

1. `amount_total = sum(amount)`<br>
2. `count_suppliers = count(ProductSupplier)`

</td>
</tr></table>

</details>

#### §5 Ship Order: Shipping Message

Process: Order Entry

Use case: Ship Order

Tests: ✅ 4 scenarios: 4 passed

```
Feature: Shipping Message

**R8. Publish shipped orders.** When an order's `date_shipped` is set (changed to a non-null value, or the order is inserted already shipped), the order is published to Kafka topic `order_shipping`, once the transaction commits (not if it rolls back). Message: `message_formats/order_shipping.json`: `order_id`, `order_date` (`CreatedOn`, as text), `customer_name`, `total` (`amount_total`), and `items` (each item's `quantity`, `product_name`, `unit_price`, in item id order).
**Pattern:** integration side effect.
*Source:* `app/logic.py` lines 48–49, 68–69, 91–103 (message), 106–115 (publish after commit, discard on rollback); `app/messaging.py` lines 24–29.

- With no broker configured (`KAFKA_SERVER` unset), the message is recorded but not sent ("simulated" mode), and `GET /kafka_log` lists what was published. *Source:* `app/messaging.py` lines 7, 11–21; `app/api.py` lines 86–92.
- A failed delivery is logged, not raised: the order stays shipped. *Source:* `app/messaging.py` lines 27–29.

**Finding:** changing `date_shipped` **from one date to another** publishes the order again (the test is "changed and not null", `app/logic.py` line 48). [inferred] probably unintended.

**Decision for the build (2026-12-01):** publish **only when `date_shipped` goes from null to a date** (or the order is inserted shipped); re-dating a shipped order does not publish again.

**Note for the build** [inferred]: the legacy publishes *after commit*. Publishing from an after-flush event is earlier (inside the transaction); keep the after-commit timing so a rejected transaction (eg R7) publishes nothing.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Order.after_flush_row_event → _publish_order_shipping() [when date_shipped is not None]` | after_flush_row_event | event (Python) | Order publish: sends the shipped Order to Kafka topic order_shipping, shaped as message_formats/order_shipping.json; with no broker it is recorded for GET /kafka_log (simulated). | [shipping_message.py](../../logic/logic_discovery/order_entry/ship_order/shipping_message.py) |
| `order_shipping.py` | module |  | Feature: Shipping Message | [order_shipping.py](../../integration/kafka/kafka_publish_discovery/order_shipping.py) |
| `HTTP in: POST /OrderB2B` | http | handler (Python) | API service OrderB2B: maps the partner order to an Order with Items and saves it; the rules price it and check credit. Answers 201 with the order id, 400/422 for a rejected message (nothing saved). | [order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) |
| `HTTP in: GET /health` | http | handler (Python) | API service health: open liveness check (R13). | [order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) |
| `HTTP in: GET /kafka_log` | http | handler (Python) | API service kafka_log: the order_shipping messages recorded since server start while no broker answered. | [order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) |

<details markdown>
<summary>Logic diagram: shipping_message</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: shipping_message](shipping_message/logic_diagrams/logic_diagram_shipping_message.svg)

</td>
<td width="35%">

**Rules**

1. `Order` → `_publish_order_shipping` (after_flush) — Order publish: sends the shipped Order to Kafka topic order_shipping, shaped as

</td>
</tr></table>

</details>

#### §4 Check Credit

Process: Order Entry

Tests: ✅ 8 scenarios: 8 passed

```
Feature: Check Credit

**R6. Customer balance.** A customer's `balance` = the sum of the `amount_total` of their orders that are not shipped (`date_shipped` is null). It adjusts when an order's total changes, when an order is shipped or unshipped, added, deleted, or moved to another customer (both customers adjust).
**Pattern:** sum (with a condition).
*Source:* `app/logic.py` lines 45–47, 55–56, 67, 76–81.

**R7. Balance may not exceed the credit limit.** After every change that affects it (an order or item change, or a change to the customer's `credit_limit`), a customer's `balance` must not exceed their `credit_limit`. The whole transaction is rejected with the message `<name>: balance <balance> exceeds credit limit <credit_limit>` (HTTP 400).
**Pattern:** constraint.
*Source:* `app/logic.py` lines 10–11, 50–51, 82–85; `app/api.py` lines 61–64.

**Finding:** a **new customer's balance is null**, not 0: balance is not writable through the API (`app/api.py` line 84) and a new customer is not recomputed until their first order (`app/logic.py` line 50, `obj not in session.new`).

**Finding:** a customer with a **null `credit_limit`** cannot take an order: `balance > None` raises a Python `TypeError` (`app/logic.py` line 84), an HTTP 500, not a credit message.

**Decision for the build (2026-12-01, asked at build time):** null `credit_limit` means **no limit**.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Customer.balance = sum(Order.amount_total) where date_shipped is None` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/order_entry/check_credit.py) |
| `Customer: credit_limit is None or balance <= credit_limit` | constraint | declarative | Error: {row.name}: balance {row.balance} exceeds credit limit {row.credit_limit} | [check_credit.py](../../logic/logic_discovery/order_entry/check_credit.py) |

<details markdown>
<summary>Logic diagram: check_credit</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: check_credit](check_credit/logic_diagrams/logic_diagram_check_credit.svg)

</td>
<td width="35%">

**Rules**

1. `balance = sum(amount_total where date_shipped)`<br>
2. constraint: `Customer`

</td>
</tr></table>

</details>

#### §6 B2B Order Intake

Process: Order Entry

Tests: ✅ 11 scenarios: 11 passed

```
Feature: B2B Order Intake

**R9. Orders arrive as partner messages.** A partner order (`message_formats/order_b2b.json`) arrives on Kafka topic `order_b2b`, or by `POST /OrderB2B` (JSON body), and becomes one order with its items:
- `Account` → the order's customer, found by `name`
- `Notes` → `notes`
- `CreatedOn` = today's date
- each entry of `Items`: `Name` → the item's product, found by `name`; `QuantityOrdered` → `quantity`

Prices, amounts, totals, balance and the credit check then follow from R1–R7: a B2B order that exceeds the customer's credit is rejected like any other.
**Pattern:** inbound messages.
*Source:* `app/integration.py` lines 12–31, 34–43; `app/api.py` lines 137–140.

**R10. B2B message validation.** The whole message is rejected (nothing saved) when:
- the customer is unknown: `unknown customer: '<Account>'` (HTTP 422)
- `Items` is missing or empty: `order has no Items` (HTTP 400)
- a product is unknown: `unknown product: '<Name>'` (HTTP 422)
- a `QuantityOrdered` is not a positive integer: `bad QuantityOrdered for '<Name>': <value>` (HTTP 400)

*Source:* `app/integration.py` lines 14–19, 24–29, 41–43; `app/api.py` lines 61–68.

**R11. The consumer survives bad messages.** A message the consumer cannot process is logged (`message on <topic> rejected: <error>`) and skipped; the consumer keeps running. Consumer group `demo_eai_native`, reading from the earliest offset, auto-commit.
*Source:* `app/integration.py` lines 46–63.

**R12. Test without a broker.** `GET /consume_debug/<topic>?file=<path>` runs the same parse-and-save on a message read from a file under the project directory, and returns the new order's id.
*Source:* `app/api.py` lines 142–150.

**Finding:** **validation on one path only.** The positive-quantity check (R10) and the `CreatedOn` default (R9) exist only in the B2B mapping. An order entered through REST gets no `CreatedOn`, and an item entered through REST may have a zero or negative quantity.

**Decision for the build (2026-12-01):** **both, on every path** (REST too): quantity must be positive, and `CreatedOn` defaults to today.

**Finding:** customers and products are matched by **name, first match**; names are not unique in the schema, so a duplicate name picks an arbitrary row (`app/integration.py` lines 14, 24).

---
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Order.early_row_event → _created_on_default()` | early_row_event | event (Python) | Order event: on insert, sets CreatedOn to today when the caller gave none (decision: every path, not only B2B). | [b2b_order_intake.py](../../logic/logic_discovery/order_entry/b2b_order_intake.py) |
| `Item: quantity is not None and quantity > 0` | constraint | declarative | Error: bad quantity: {row.quantity} (must be positive) | [b2b_order_intake.py](../../logic/logic_discovery/order_entry/b2b_order_intake.py) |
| `OrderB2bMessage.after_flush_row_event → _publish_order_b2b_blob()` | after_flush_row_event | event (Python) | OrderB2bMessage event: publishes the raw partner message to order_b2b_processed after Tx 1 is flushed, so Consumer 2 maps it in a clean Tx 2 (2-message pattern); skipped when the blob is already processed (debug, POST). | [b2b_order_intake.py](../../logic/logic_discovery/order_entry/b2b_order_intake.py) |
| `Kafka in: order_b2b` | kafka | handler (Python) | Kafka subscribe order_b2b: Consumer 1 saves the raw message (Tx 1); the bridge publishes it to order_b2b_processed. | [order_b2b.py](../../integration/kafka/kafka_subscribe_discovery/order_b2b.py) |
| `Kafka in: order_b2b_processed` | kafka | handler (Python) | Kafka subscribe order_b2b_processed: Consumer 2 maps and saves the order (Tx 2); a rejected message is logged, recorded on its blob (error_text) and skipped (R11). | [order_b2b.py](../../integration/kafka/kafka_subscribe_discovery/order_b2b.py) |
| `OrderB2BMapper.py` | module |  | Feature: B2B Order Intake | [OrderB2BMapper.py](../../integration/OrderB2BMapper.py) |
| `HTTP in: GET /consume_debug/order_b2b` | http | handler (Python) | EAI debug (development only, no authentication): sends the message in ?file= to the topic, live through Kafka or simulated | [order_b2b_kafka_consume_debug.py](../../api/api_discovery/order_b2b_kafka_consume_debug.py) |
| `HTTP in: POST /consume_debug/order_b2b/reset` | http | handler (Python) | EAI debug (development only, destructive): purges the messages in the pipeline's topics | [order_b2b_kafka_consume_debug.py](../../api/api_discovery/order_b2b_kafka_consume_debug.py) |
| `HTTP in: POST /OrderB2B` | http | handler (Python) | API service OrderB2B: maps the partner order to an Order with Items and saves it; the rules price it and check credit. Answers 201 with the order id, 400/422 for a rejected message (nothing saved). | [order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) |
| `HTTP in: GET /health` | http | handler (Python) | API service health: open liveness check (R13). | [order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) |
| `HTTP in: GET /kafka_log` | http | handler (Python) | API service kafka_log: the order_shipping messages recorded since server start while no broker answered. | [order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) |

<details markdown>
<summary>Logic diagram: b2b_order_intake</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: b2b_order_intake](b2b_order_intake/logic_diagrams/logic_diagram_b2b_order_intake.svg)

</td>
<td width="35%">

**Rules**

1. constraint: `Item`<br>
2. `Order` → `_created_on_default` (early) — Order event: on insert, sets CreatedOn to today when the caller gave none (decision: every path, not only B2B).<br>
3. `OrderB2bMessage` → `_publish_order_b2b_blob` (after_flush) — OrderB2bMessage event: publishes the raw partner message to order_b2b_processed after Tx 1 is flushed, so

</td>
</tr></table>

</details>

#### §7 System: Security

Tests: ✅ 3 scenarios: 3 passed

```
Feature: Security

**R13. Authentication.** Every request needs a Keycloak bearer token (realm `kcals`, RS256, signature, issuer and expiry verified; audience not checked), else HTTP 401 (`missing bearer token` / `invalid token: ...`). Open without a token: `/health`, `/kafka_log`, `/consume_debug/*`.
*Source:* `app/api.py` lines 17, 44–55; `app/security.py` lines 10–16, 29–37.

**R14. Sales users see only some customers.** A user with the `sales` role sees, updates and deletes only customers whose `credit_limit` ≥ 3000 or whose `balance` > 0. The role comes from the token's realm roles, or from the user name being in the `SALES_USERS` setting (default `u1`), because the realm has no user with that role. Other users see all rows.
**Pattern:** role-dependent row filter [inferred: not in the pattern table; a security grant in stage 2].
*Source:* `app/security.py` lines 13–14, 24–26, 34–44; `app/api.py` lines 73–76.

**Finding:** the filter covers the `customer` table only; a sales user still sees every order and item, including those of customers they cannot see.

**Finding:** `/consume_debug/*` is an **unauthenticated write path**: it creates orders with no token (`app/api.py` lines 47–48, 142–150).

**Decision for the build (2026-12-01):** **open in development, off in production** (`APILOGICPROJECT_CONSUME_DEBUG = false`).

---
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `HTTP in: POST /OrderB2B` | http | handler (Python) | API service OrderB2B: maps the partner order to an Order with Items and saves it; the rules price it and check credit. Answers 201 with the order id, 400/422 for a rejected message (nothing saved). | [order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) |
| `HTTP in: GET /health` | http | handler (Python) | API service health: open liveness check (R13). | [order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) |
| `HTTP in: GET /kafka_log` | http | handler (Python) | API service kafka_log: the order_shipping messages recorded since server start while no broker answered. | [order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) |
| `Grant on Customer to role sales: R14: credit_limit >= 3000` | grant | declarative |  | [declare_security.py](../../security/declare_security.py) |
| `Grant on Customer to role sales: R14: balance > 0` | grant | declarative |  | [declare_security.py](../../security/declare_security.py) |


&nbsp;
&nbsp;

## Data Model

The tables the rules run over. Derived columns (in italics) are computed by rules — no code writes them. Tinted groups are the subtypes.

![db diagram](db_diagram.generated.svg)

_Generated from `docs/db.dbml` (parents above children; shaded rows are derived by rules). To use your own layout, save it as `docs/db_diagram.png`._



&nbsp;

### Derived columns


<details markdown>
<summary>Show the 5 derived columns and their rules</summary>

| Table | Column | Rule | Definition |
|---|---|---|---|
| Customer | balance | sum | `Customer.balance = sum(Order.amount_total) where date_shipped is None` |
| Item | unit_price | copy | `Item.unit_price = copy of Product.unit_price` |
| Item | amount | formula | `Item.amount = D(quantity) * D(unit_price)` |
| Order | amount_total | sum | `Order.amount_total = sum(Item.amount)` |
| Product | count_suppliers | count | `Product.count_suppliers = count(ProductSupplier)` |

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
| _each_role | ✅ | ✅ | ✅ | ✅ |


&nbsp;

### Row-level grants (Grant)

| Table | Role | Filter | Requirement |
|---|---|---|---|
| Customer | sales | `R14: credit_limit >= 3000` |  |
| Customer | sales | `R14: balance > 0` |  |


&nbsp;
&nbsp;

## Messages and APIs

How data enters and leaves beyond the standard API: Kafka topics in and out, custom HTTP endpoints — and whether any test touches each one.

**Kafka mode: live (localhost:9092).** The tests sent inbound messages through a real broker: `/consume_debug` published them to topic `order_b2b`, the server's consumers processed them, and the tests then checked the results. Outbound `order_shipping` messages are checked in the server log, not read back from the topic.

| Direction | Channel | Name | Tests mention it | Handler | Tables created | Message shape | Requirement |
|---|---|---|---|---|---|---|---|
| ➡ in | Kafka | `order_b2b` | ✅ live | `order_b2b()` - Kafka subscribe order_b2b: Consumer 1 saves the raw message (Tx 1); the bridge publishes it to order_b2b_processed. | OrderB2bMessage | [order_b2b.json](../../integration/kafka/message_formats/order_b2b.json) | §6 B2B Order Intake |
| ➡ in | Kafka | `order_b2b_processed` | ✅ live | `order_b2b_processed()` - Kafka subscribe order_b2b_processed: Consumer 2 maps and saves the order (Tx 2); a rejected message is logged, recorded on its blob (error_text) and skipped (R11). | Item, Order, OrderB2bMessage |  | §6 B2B Order Intake |
| ⬅ out | Kafka | `order_b2b_processed` | ✅ live | OrderB2bMessage.after_flush_row_event → _publish_order_b2b_blob() - OrderB2bMessage event: publishes the raw partner message to order_b2b_processed after Tx 1 is flushed, so Consumer 2 maps it in a clean Tx 2 (2-message pattern); skipped when the blob is already processed (debug, POST). |  |  | §6 B2B Order Intake |
| ➡ in | HTTP | `GET /consume_debug/order_b2b` | ✅ | `register_consume_debug()` - EAI debug (development only, no authentication): sends the message in ?file= to the topic, live through Kafka or simulated |  |  | §6 B2B Order Intake |
| ➡ in | HTTP | `POST /consume_debug/order_b2b/reset` | ⚠ no test mentions it | `register_queue_reset()` - EAI debug (development only, destructive): purges the messages in the pipeline's topics |  |  | §6 B2B Order Intake |
| ➡ in | HTTP | `POST /OrderB2B` | ✅ | `order_b2b_post()` - API service OrderB2B: maps the partner order to an Order with Items and saves it; the rules price it and check credit. Answers 201 with the order id, 400/422 for a rejected message (nothing saved). |  |  | §5 Ship Order: Shipping Message; §6 B2B Order Intake; §7 System: Security |
| ➡ in | HTTP | `GET /health` | ✅ | `health()` - API service health: open liveness check (R13). |  |  | §5 Ship Order: Shipping Message; §6 B2B Order Intake; §7 System: Security |
| ➡ in | HTTP | `GET /kafka_log` | ✅ | `kafka_log()` - API service kafka_log: the order_shipping messages recorded since server start while no broker answered. |  |  | §5 Ship Order: Shipping Message; §6 B2B Order Intake; §7 System: Security |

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
<summary>Message shape: order_b2b</summary>

```json
{
  "Account": "Alice",
  "Notes": "Kafka order from sales",
  "Items": [
    { "Name": "Widget",  "QuantityOrdered": 1 },
    { "Name": "Gadget",  "QuantityOrdered": 2 }
  ]
}
```
</details>


&nbsp;
&nbsp;

## Tests and Results

**✅ 36 scenarios: 36 passed, 0 failed; took 2.1 s** (from the last run, `logs/behave.log`).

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
- Item Pricing
- Order Total
- Check Credit
- Shipping Message
- B2B Order Intake
- Security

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
<summary>Show the 36 scenarios, each with the rules it ran and its logic log</summary>


&nbsp;
&nbsp;

### Feature: B2B Order Intake  

&nbsp;
&nbsp;

#### Scenario: A partner order posted to /OrderB2B is created and priced ✅ (0.08 s)
&emsp;  Scenario: A partner order posted to /OrderB2B is created and priced  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    When a partner order for "Ann" with 1 Widget and 2 Gadget is posted  
&emsp;&emsp;    Then the post answers 201  
&emsp;&emsp;    And the order total is 390  
&emsp;&emsp;    And the order's CreatedOn is today  
&emsp;&emsp;    And the balance of "Ann" is 390  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A partner order posted to /OrderB2B is created and priced
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Item  
    2. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    3. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    5. RowEvent Order._publish_order_shipping() name: shipping_publish  
    6. RowEvent Order._created_on_default() name: created_on_default  
```
**Logic Log** in Scenario: A partner order posted to /OrderB2B is created and priced (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e9dda90) (sqlalchemy before_flush)			 - 2026-12-01 17:50:22,539 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: B2B test, customer_id: 6, CreatedOn: 2026-12-01 00:00:00, date_shipped: None, amount_total: None  row: 0x10e9a44d0  session: 0x10e9dda90  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,539 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: B2B test, customer_id: 6, CreatedOn: 2026-12-01 00:00:00, date_shipped: None, amount_total: 0  row: 0x10e9a44d0  session: 0x10e9dda90  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,539 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10e96f5d0  session: 0x10e9dda90  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,539 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10e96f5d0  session: 0x10e9dda90  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,540 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10e96f5d0  session: 0x10e9dda90  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,540 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: B2B test, customer_id: 6, CreatedOn: 2026-12-01 00:00:00, date_shipped: None, amount_total:  [0-->] 90.0000000000  row: 0x10e9a44d0  session: 0x10e9dda90  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,540 - logic_logger - INFO
....Order[None] {Event nesting suppressed: _created_on_default} id: None, notes: B2B test, customer_id: 6, CreatedOn: 2026-12-01 00:00:00, date_shipped: None, amount_total:  [0-->] 90.0000000000  row: 0x10e9a44d0  session: 0x10e9dda90  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,540 - logic_logger - INFO
......Customer[6] {Update - Adjusting customer: balance} id: 6, name: Ann 1796176222472, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ea211d0  session: 0x10e9dda90  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,540 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10e9a5350  session: 0x10e9dda90  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,540 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10e9a5350  session: 0x10e9dda90  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,541 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10e9a5350  session: 0x10e9dda90  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,541 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: B2B test, customer_id: 6, CreatedOn: 2026-12-01 00:00:00, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10e9a44d0  session: 0x10e9dda90  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,541 - logic_logger - INFO
....Order[None] {Event nesting suppressed: _created_on_default} id: None, notes: B2B test, customer_id: 6, CreatedOn: 2026-12-01 00:00:00, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10e9a44d0  session: 0x10e9dda90  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,541 - logic_logger - INFO
......Customer[6] {Update - Adjusting customer: balance} id: 6, name: Ann 1796176222472, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ea211d0  session: 0x10e9dda90  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,541 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9dda90)   										 - 2026-12-01 17:50:22,541 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9dda90)   										 - 2026-12-01 17:50:22,543 - logic_logger - INFO
..Order[7] {AfterFlush Event} id: 7, notes: B2B test, customer_id: 6, CreatedOn: 2026-12-01 00:00:00, date_shipped: None, amount_total: 390.0000000000  row: 0x10e9a44d0  session: 0x10e9dda90  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,543 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A partner order for an unknown customer is rejected ✅ (0.03 s)
&emsp;  Scenario: A partner order for an unknown customer is rejected  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    When a partner order for an unknown account is posted  
&emsp;&emsp;    Then the post answers 422 with "unknown customer"  

_No rules fired in this scenario's logic log._

&nbsp;
&nbsp;

#### Scenario: A partner order with no Items is rejected ✅ (0.03 s)
&emsp;  Scenario: A partner order with no Items is rejected  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    When a partner order for "Ann" with no Items is posted  
&emsp;&emsp;    Then the post answers 400 with "order has no Items"  

_No rules fired in this scenario's logic log._

&nbsp;
&nbsp;

#### Scenario: A partner order with an unknown product is rejected ✅ (0.03 s)
&emsp;  Scenario: A partner order with an unknown product is rejected  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    When a partner order for "Ann" with an unknown product is posted  
&emsp;&emsp;    Then the post answers 422 with "unknown product"  

_No rules fired in this scenario's logic log._

&nbsp;
&nbsp;

#### Scenario: A partner order with a bad quantity is rejected ✅ (0.03 s)
&emsp;  Scenario: A partner order with a bad quantity is rejected  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    When a partner order for "Ann" with quantity 0 is posted  
&emsp;&emsp;    Then the post answers 400 with "bad QuantityOrdered"  
&emsp;&emsp;    And "Ann" has no orders  

_No rules fired in this scenario's logic log._

&nbsp;
&nbsp;

#### Scenario: A partner order over the credit limit is rejected ✅ (0.03 s)
&emsp;  Scenario: A partner order over the credit limit is rejected  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 100  
&emsp;&emsp;    When a partner order for "Ann" with 1 Widget and 2 Gadget is posted  
&emsp;&emsp;    Then the post answers 400 with "exceeds credit limit"  
&emsp;&emsp;    And "Ann" has no orders  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A partner order over the credit limit is rejected
```
  Customer  
    1. Constraint Customer.credit_limit_check  
    2. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Item  
    3. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    4. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    6. RowEvent Order._created_on_default() name: created_on_default  
```
**Logic Log** in Scenario: A partner order over the credit limit is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e9cb790) (sqlalchemy before_flush)			 - 2026-12-01 17:50:22,694 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: B2B test, customer_id: 11, CreatedOn: 2026-12-01 00:00:00, date_shipped: None, amount_total: None  row: 0x10e9a7b50  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,694 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: B2B test, customer_id: 11, CreatedOn: 2026-12-01 00:00:00, date_shipped: None, amount_total: 0  row: 0x10e9a7b50  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,694 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ea201d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,695 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ea201d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,695 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ea201d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,695 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: B2B test, customer_id: 11, CreatedOn: 2026-12-01 00:00:00, date_shipped: None, amount_total:  [0-->] 90.0000000000  row: 0x10e9a7b50  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,695 - logic_logger - INFO
....Order[None] {Event nesting suppressed: _created_on_default} id: None, notes: B2B test, customer_id: 11, CreatedOn: 2026-12-01 00:00:00, date_shipped: None, amount_total:  [0-->] 90.0000000000  row: 0x10e9a7b50  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,695 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Ann 1796176222670, balance:  [0E-10-->] 90.0000000000, credit_limit: 100.0000000000, email: None, email_opt_out: None  row: 0x10ebe04d0  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,695 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ea238d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,695 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ea238d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,696 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ea238d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,696 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: B2B test, customer_id: 11, CreatedOn: 2026-12-01 00:00:00, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10e9a7b50  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,696 - logic_logger - INFO
....Order[None] {Event nesting suppressed: _created_on_default} id: None, notes: B2B test, customer_id: 11, CreatedOn: 2026-12-01 00:00:00, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10e9a7b50  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,696 - logic_logger - INFO
......Customer[11] {Update - Adjusting customer: balance} id: 11, name: Ann 1796176222670, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 100.0000000000, email: None, email_opt_out: None  row: 0x10ebe04d0  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,696 - logic_logger - INFO
......Customer[11] {Constraint Failure (Customer.credit_limit_check): Ann 1796176222670: balance 390.0000000000 exceeds credit limit 100.0000000000} id: 11, name: Ann 1796176222670, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 100.0000000000, email: None, email_opt_out: None  row: 0x10ebe04d0  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,696 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A partner order without a token is rejected ✅ (0.01 s)
&emsp;  Scenario: A partner order without a token is rejected  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    When a partner order for "Ann" is posted without a token  
&emsp;&emsp;    Then the post answers 401  

_No rules fired in this scenario's logic log._

&nbsp;
&nbsp;

#### Scenario: An inbound order message delivered to topic order_b2b creates the order ✅ (0.54 s)
&emsp;  Scenario: An inbound order message delivered to topic order_b2b creates the order  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    When an inbound order message for "Ann" with 1 Widget and 2 Gadget is delivered to topic order_b2b  
&emsp;&emsp;    Then the message is consumed  
&emsp;&emsp;    And "Ann" has 1 order with total 390  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: An inbound order message delivered to topic order_b2b creates the order
```
  OrderB2bMessage  
    1. RowEvent OrderB2bMessage._publish_order_b2b_blob() name: b2b_bridge  
  Customer  
    2. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Item  
    3. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    4. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    6. RowEvent Order._publish_order_shipping() name: shipping_publish  
    7. RowEvent Order._created_on_default() name: created_on_default  
```
**Logic Log** in Scenario: An inbound order message delivered to topic order_b2b creates the order (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e9cbf00) (sqlalchemy before_flush)			 - 2026-12-01 17:50:22,721 - logic_logger - INFO
..OrderB2bMessage[None] {Insert - client} id: None, received_at: 2026-12-02 01:50:22.721210+00:00, payload: {"Account": "Ann 1796176222709", "Notes": "Kafka test", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 2}]}, is_processed: False, error_text: None  row: 0x10ea762d0  session: 0x10e9cbf00  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,721 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cbf00)   										 - 2026-12-01 17:50:22,721 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cbf00)   										 - 2026-12-01 17:50:22,722 - logic_logger - INFO
..OrderB2bMessage[3] {AfterFlush Event} id: 3, received_at: 2026-12-02 01:50:22.721210+00:00, payload: {"Account": "Ann 1796176222709", "Notes": "Kafka test", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 2}]}, is_processed: False, error_text: None  row: 0x10ea762d0  session: 0x10e9cbf00  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,722 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cb790) (sqlalchemy before_flush)			 - 2026-12-01 17:50:22,727 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: Kafka test, customer_id: 13, CreatedOn: 2026-12-01, date_shipped: None, amount_total: None  row: 0x10e94c950  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,727 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: Kafka test, customer_id: 13, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10e94c950  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,727 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10e91d9d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,727 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10e91d9d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,727 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10e91d9d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,727 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: Kafka test, customer_id: 13, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0-->] 90.0000000000  row: 0x10e94c950  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,727 - logic_logger - INFO
....Order[None] {Event nesting suppressed: _created_on_default} id: None, notes: Kafka test, customer_id: 13, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0-->] 90.0000000000  row: 0x10e94c950  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,728 - logic_logger - INFO
......Customer[13] {Update - Adjusting customer: balance} id: 13, name: Ann 1796176222709, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ebe1550  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,728 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10e91dd50  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,728 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10e91dd50  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,728 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10e91dd50  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,728 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: Kafka test, customer_id: 13, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10e94c950  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,728 - logic_logger - INFO
....Order[None] {Event nesting suppressed: _created_on_default} id: None, notes: Kafka test, customer_id: 13, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10e94c950  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,728 - logic_logger - INFO
......Customer[13] {Update - Adjusting customer: balance} id: 13, name: Ann 1796176222709, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ebe1550  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,728 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb790)   										 - 2026-12-01 17:50:22,728 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb790)   										 - 2026-12-01 17:50:22,729 - logic_logger - INFO
..Order[8] {AfterFlush Event} id: 8, notes: Kafka test, customer_id: 13, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 390.0000000000  row: 0x10e94c950  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:22,729 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cb790) (sqlalchemy before_flush)			 - 2026-12-01 17:50:22,730 - logic_logger - INFO
..OrderB2bMessage[3] {Update - client} id: 3, received_at: 2026-12-02 01:50:22.721210, payload: {"Account": "Ann 1796176222709", "Notes": "Kafka test", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 2}]}, is_processed:  [False-->] True, error_text: None  row: 0x10ec1ceb0  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,730 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb790)   										 - 2026-12-01 17:50:22,730 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb790)   										 - 2026-12-01 17:50:22,730 - logic_logger - INFO
..OrderB2bMessage[3] {AfterFlush Event} id: 3, received_at: 2026-12-02 01:50:22.721210, payload: {"Account": "Ann 1796176222709", "Notes": "Kafka test", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 2}]}, is_processed:  [False-->] True, error_text: None  row: 0x10ec1ceb0  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:22,730 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A rejected inbound message is recorded on its blob (live Kafka only) ✅ (0.55 s)
&emsp;  Scenario: A rejected inbound message is recorded on its blob (live Kafka only)  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    When an inbound order message for "Ann" with an unknown product is delivered live to topic order_b2b  
&emsp;&emsp;    Then the message blob is not processed and its error_text has "unknown product"  
&emsp;&emsp;    And "Ann" has no orders  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A rejected inbound message is recorded on its blob (live Kafka only)
```
  OrderB2bMessage  
    1. RowEvent OrderB2bMessage._publish_order_b2b_blob() name: b2b_bridge  
```
**Logic Log** in Scenario: A rejected inbound message is recorded on its blob (live Kafka only) (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ec34490) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,267 - logic_logger - INFO
..OrderB2bMessage[None] {Insert - client} id: None, received_at: 2026-12-02 01:50:23.266698+00:00, payload: {"Account": "Ann 1796176223253", "Notes": "Kafka test", "Items": [{"Name": "No such product", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10ea43430  session: 0x10ec34490  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,267 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34490)   										 - 2026-12-01 17:50:23,267 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34490)   										 - 2026-12-01 17:50:23,268 - logic_logger - INFO
..OrderB2bMessage[4] {AfterFlush Event} id: 4, received_at: 2026-12-02 01:50:23.266698+00:00, payload: {"Account": "Ann 1796176223253", "Notes": "Kafka test", "Items": [{"Name": "No such product", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10ea43430  session: 0x10ec34490  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,268 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cb790) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,276 - logic_logger - INFO
..OrderB2bMessage[4] {Update - client} id: 4, received_at: 2026-12-02 01:50:23.266698, payload: {"Account": "Ann 1796176223253", "Notes": "Kafka test", "Items": [{"Name": "No such product", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [None-->] unknown product: 'No such product'  row: 0x10ea43750  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,276 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb790)   										 - 2026-12-01 17:50:23,276 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb790)   										 - 2026-12-01 17:50:23,276 - logic_logger - INFO
..OrderB2bMessage[4] {AfterFlush Event} id: 4, received_at: 2026-12-02 01:50:23.266698, payload: {"Account": "Ann 1796176223253", "Notes": "Kafka test", "Items": [{"Name": "No such product", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [None-->] unknown product: 'No such product'  row: 0x10ea43750  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,276 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A REST order gets today's CreatedOn ✅ (0.03 s)
&emsp;  Scenario: A REST order gets today's CreatedOn  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    When an order for "Ann" is created with 1 Widget  
&emsp;&emsp;    Then the order's CreatedOn is today  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: A REST item with zero quantity is rejected ✅ (0.03 s)
&emsp;  Scenario: A REST item with zero quantity is rejected  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And an order for "Ann" is created with 1 Widget  
&emsp;&emsp;    When an item with quantity 0 is added to the order  
&emsp;&emsp;    Then the request is rejected with "must be positive"  
&emsp;&emsp;    And the order total is 90  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A REST item with zero quantity is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
    7. Constraint Item.quantity_positive  
```
**Logic Log** in Scenario: A REST item with zero quantity is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ec347c0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,834 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ebe3350  session: 0x10ec347c0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,834 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 16, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ebe3350  session: 0x10ec347c0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,834 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec347c0)   										 - 2026-12-01 17:50:23,834 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec347c0)   										 - 2026-12-01 17:50:23,835 - logic_logger - INFO
..Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 16, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ebe3350  session: 0x10ec347c0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,835 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec346b0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,838 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 10, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ebe32d0  session: 0x10ec346b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,838 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 10, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ebe32d0  session: 0x10ec346b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,838 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 10, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ebe32d0  session: 0x10ec346b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,838 - logic_logger - INFO
....Order[10] {Update - Adjusting order: amount_total} id: 10, notes: test, customer_id: 16, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ec71fd0  session: 0x10ec346b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,838 - logic_logger - INFO
......Customer[16] {Update - Adjusting customer: balance} id: 16, name: Ann 1796176223826, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ec72750  session: 0x10ec346b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,839 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec346b0)   										 - 2026-12-01 17:50:23,839 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec346b0)   										 - 2026-12-01 17:50:23,839 - logic_logger - INFO
....Order[10] {AfterFlush Event} id: 10, notes: test, customer_id: 16, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ec71fd0  session: 0x10ec346b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,839 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cb790) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,845 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 10, product_id: 2, quantity: 0, amount: None, unit_price: None  row: 0x10ea6fcd0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,845 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 10, product_id: 2, quantity: 0, amount: None, unit_price: 90.0000000000  row: 0x10ea6fcd0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,846 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 10, product_id: 2, quantity: 0, amount: 0E-10, unit_price: 90.0000000000  row: 0x10ea6fcd0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,846 - logic_logger - INFO
..Item[None] {Constraint Failure (Item.quantity_positive): bad quantity: 0 (must be positive)} id: None, order_id: 10, product_id: 2, quantity: 0, amount: 0E-10, unit_price: 90.0000000000  row: 0x10ea6fcd0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,846 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Check Credit  

&nbsp;
&nbsp;

#### Scenario: An order within the credit limit is accepted ✅ (0.02 s)
&emsp;  Scenario: An order within the credit limit is accepted  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 1000  
&emsp;&emsp;    When an order for "Ann" is created with 1 Widget  
&emsp;&emsp;    Then the last request is accepted  
&emsp;&emsp;    And the balance of "Ann" is 90  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: An order within the credit limit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: An order within the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ec347c0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,861 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ea6ced0  session: 0x10ec347c0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,862 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 17, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ea6ced0  session: 0x10ec347c0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,862 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec347c0)   										 - 2026-12-01 17:50:23,862 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec347c0)   										 - 2026-12-01 17:50:23,862 - logic_logger - INFO
..Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 17, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ea6ced0  session: 0x10ec347c0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,862 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec34270) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,865 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 11, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ea6f8d0  session: 0x10ec34270  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,865 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 11, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ea6f8d0  session: 0x10ec34270  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,866 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 11, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ea6f8d0  session: 0x10ec34270  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,866 - logic_logger - INFO
....Order[11] {Update - Adjusting order: amount_total} id: 11, notes: test, customer_id: 17, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10eda8250  session: 0x10ec34270  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,866 - logic_logger - INFO
......Customer[17] {Update - Adjusting customer: balance} id: 17, name: Ann 1796176223855, balance:  [0E-10-->] 90.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10eda8fd0  session: 0x10ec34270  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,866 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34270)   										 - 2026-12-01 17:50:23,866 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34270)   										 - 2026-12-01 17:50:23,867 - logic_logger - INFO
....Order[11] {AfterFlush Event} id: 11, notes: test, customer_id: 17, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10eda8250  session: 0x10ec34270  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,867 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: An order exactly at the credit limit is accepted ✅ (0.02 s)
&emsp;  Scenario: An order exactly at the credit limit is accepted  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 390  
&emsp;&emsp;    When an order for "Ann" is created with 1 Widget and 2 Gadget  
&emsp;&emsp;    Then the last request is accepted  
&emsp;&emsp;    And the balance of "Ann" is 390  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: An order exactly at the credit limit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: An order exactly at the credit limit is accepted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ec35040) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,880 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ea6fc50  session: 0x10ec35040  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,880 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ea6fc50  session: 0x10ec35040  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,880 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec35040)   										 - 2026-12-01 17:50:23,880 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec35040)   										 - 2026-12-01 17:50:23,880 - logic_logger - INFO
..Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 18, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ea6fc50  session: 0x10ec35040  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,880 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cb790) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,883 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 12, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ea6fad0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,883 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 12, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ea6fad0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,883 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 12, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ea6fad0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,883 - logic_logger - INFO
....Order[12] {Update - Adjusting order: amount_total} id: 12, notes: test, customer_id: 18, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ed8eb50  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,883 - logic_logger - INFO
......Customer[18] {Update - Adjusting customer: balance} id: 18, name: Ann 1796176223872, balance:  [0E-10-->] 90.0000000000, credit_limit: 390.0000000000, email: None, email_opt_out: None  row: 0x10ebe3250  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,883 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb790)   										 - 2026-12-01 17:50:23,884 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb790)   										 - 2026-12-01 17:50:23,884 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 18, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ed8eb50  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,884 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec34160) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,886 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 12, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ea6fbd0  session: 0x10ec34160  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,887 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 12, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ea6fbd0  session: 0x10ec34160  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,887 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 12, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ea6fbd0  session: 0x10ec34160  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,887 - logic_logger - INFO
....Order[12] {Update - Adjusting order: amount_total} id: 12, notes: test, customer_id: 18, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10ed8f950  session: 0x10ec34160  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,887 - logic_logger - INFO
......Customer[18] {Update - Adjusting customer: balance} id: 18, name: Ann 1796176223872, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 390.0000000000, email: None, email_opt_out: None  row: 0x10ebe2650  session: 0x10ec34160  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,887 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34160)   										 - 2026-12-01 17:50:23,887 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34160)   										 - 2026-12-01 17:50:23,888 - logic_logger - INFO
....Order[12] {AfterFlush Event} id: 12, notes: test, customer_id: 18, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10ed8f950  session: 0x10ec34160  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,888 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: An order over the credit limit is rejected ✅ (0.02 s)
&emsp;  Scenario: An order over the credit limit is rejected  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 1000  
&emsp;&emsp;    When an order for "Ann" is created with 1 Thingamajig  
&emsp;&emsp;    Then the request is rejected with "exceeds credit limit"  
&emsp;&emsp;    And the balance of "Ann" is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: An order over the credit limit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
    2. Constraint Customer.credit_limit_check  
  Order  
    3. RowEvent Order._publish_order_shipping() name: shipping_publish  
    4. RowEvent Order._created_on_default() name: created_on_default  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: An order over the credit limit is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ec34050) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,899 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ebe33d0  session: 0x10ec34050  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,899 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ebe33d0  session: 0x10ec34050  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,899 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34050)   										 - 2026-12-01 17:50:23,900 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34050)   										 - 2026-12-01 17:50:23,900 - logic_logger - INFO
..Order[13] {AfterFlush Event} id: 13, notes: test, customer_id: 19, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ebe33d0  session: 0x10ec34050  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,900 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec346b0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,903 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 13, product_id: 3, quantity: 1, amount: None, unit_price: None  row: 0x10ebe1250  session: 0x10ec346b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,903 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 13, product_id: 3, quantity: 1, amount: None, unit_price: 5075.0000000000  row: 0x10ebe1250  session: 0x10ec346b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,903 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 13, product_id: 3, quantity: 1, amount: 5075.0000000000, unit_price: 5075.0000000000  row: 0x10ebe1250  session: 0x10ec346b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,904 - logic_logger - INFO
....Order[13] {Update - Adjusting order: amount_total} id: 13, notes: test, customer_id: 19, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 5075.0000000000  row: 0x10edaa7d0  session: 0x10ec346b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,904 - logic_logger - INFO
......Customer[19] {Update - Adjusting customer: balance} id: 19, name: Ann 1796176223893, balance:  [0E-10-->] 5075.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10eda9f50  session: 0x10ec346b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,904 - logic_logger - INFO
......Customer[19] {Constraint Failure (Customer.credit_limit_check): Ann 1796176223893: balance 5075.0000000000 exceeds credit limit 1000.0000000000} id: 19, name: Ann 1796176223893, balance:  [0E-10-->] 5075.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10eda9f50  session: 0x10ec346b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,904 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Lowering the credit limit below the balance is rejected ✅ (0.03 s)
&emsp;  Scenario: Lowering the credit limit below the balance is rejected  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And an order for "Ann" is created with 1 Widget and 2 Gadget  
&emsp;&emsp;    When the credit limit of "Ann" is changed to 100  
&emsp;&emsp;    Then the request is rejected with "exceeds credit limit"  
&emsp;&emsp;    And the credit limit of "Ann" is 5000  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Lowering the credit limit below the balance is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
    2. Constraint Customer.credit_limit_check  
  Order  
    3. RowEvent Order._publish_order_shipping() name: shipping_publish  
    4. RowEvent Order._created_on_default() name: created_on_default  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Lowering the credit limit below the balance is rejected (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e9cb790) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,918 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ebe2650  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,919 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ebe2650  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,919 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb790)   										 - 2026-12-01 17:50:23,919 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb790)   										 - 2026-12-01 17:50:23,919 - logic_logger - INFO
..Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 20, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ebe2650  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,919 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec359d0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,922 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 14, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ebe2fd0  session: 0x10ec359d0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,922 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 14, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ebe2fd0  session: 0x10ec359d0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,922 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 14, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ebe2fd0  session: 0x10ec359d0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,922 - logic_logger - INFO
....Order[14] {Update - Adjusting order: amount_total} id: 14, notes: test, customer_id: 20, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ed8e5d0  session: 0x10ec359d0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,922 - logic_logger - INFO
......Customer[20] {Update - Adjusting customer: balance} id: 20, name: Ann 1796176223910, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ea6c6d0  session: 0x10ec359d0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,923 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec359d0)   										 - 2026-12-01 17:50:23,923 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec359d0)   										 - 2026-12-01 17:50:23,923 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 20, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ed8e5d0  session: 0x10ec359d0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,923 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec357b0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,926 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 14, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ebe3050  session: 0x10ec357b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,926 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 14, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ebe3050  session: 0x10ec357b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,926 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 14, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ebe3050  session: 0x10ec357b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,926 - logic_logger - INFO
....Order[14] {Update - Adjusting order: amount_total} id: 14, notes: test, customer_id: 20, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10ed8fa50  session: 0x10ec357b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,926 - logic_logger - INFO
......Customer[20] {Update - Adjusting customer: balance} id: 20, name: Ann 1796176223910, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ea6f8d0  session: 0x10ec357b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,927 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec357b0)   										 - 2026-12-01 17:50:23,927 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec357b0)   										 - 2026-12-01 17:50:23,928 - logic_logger - INFO
....Order[14] {AfterFlush Event} id: 14, notes: test, customer_id: 20, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10ed8fa50  session: 0x10ec357b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,928 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec34f30) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,932 - logic_logger - INFO
..Customer[20] {Update - client} id: 20, name: Ann 1796176223910, balance: 390.0000000000, credit_limit:  [5000.0000000000-->] 100, email: None, email_opt_out: None  row: 0x10ed8ec50  session: 0x10ec34f30  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,932 - logic_logger - INFO
..Customer[20] {Constraint Failure (Customer.credit_limit_check): Ann 1796176223910: balance 390.0000000000 exceeds credit limit 100} id: 20, name: Ann 1796176223910, balance: 390.0000000000, credit_limit:  [5000.0000000000-->] 100, email: None, email_opt_out: None  row: 0x10ed8ec50  session: 0x10ec34f30  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,932 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A customer with no credit limit has no limit ✅ (0.01 s)
&emsp;  Scenario: A customer with no credit limit has no limit  
&emsp;&emsp;    Given a new customer "Ann" with no credit limit  
&emsp;&emsp;    When an order for "Ann" is created with 1 Thingamajig  
&emsp;&emsp;    Then the last request is accepted  
&emsp;&emsp;    And the balance of "Ann" is 5075  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A customer with no credit limit has no limit
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: A customer with no credit limit has no limit (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ec34050) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,943 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ea23750  session: 0x10ec34050  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,943 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ea23750  session: 0x10ec34050  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,943 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34050)   										 - 2026-12-01 17:50:23,943 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34050)   										 - 2026-12-01 17:50:23,943 - logic_logger - INFO
..Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 21, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ea23750  session: 0x10ec34050  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,943 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec34af0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,946 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 15, product_id: 3, quantity: 1, amount: None, unit_price: None  row: 0x10ea6c550  session: 0x10ec34af0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,946 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 15, product_id: 3, quantity: 1, amount: None, unit_price: 5075.0000000000  row: 0x10ea6c550  session: 0x10ec34af0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,946 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 15, product_id: 3, quantity: 1, amount: 5075.0000000000, unit_price: 5075.0000000000  row: 0x10ea6c550  session: 0x10ec34af0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,946 - logic_logger - INFO
....Order[15] {Update - Adjusting order: amount_total} id: 15, notes: test, customer_id: 21, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 5075.0000000000  row: 0x10edaa550  session: 0x10ec34af0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,946 - logic_logger - INFO
......Customer[21] {Update - Adjusting customer: balance} id: 21, name: Ann 1796176223937, balance:  [0E-10-->] 5075.0000000000, credit_limit: None, email: None, email_opt_out: None  row: 0x10eda8250  session: 0x10ec34af0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,946 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34af0)   										 - 2026-12-01 17:50:23,947 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34af0)   										 - 2026-12-01 17:50:23,947 - logic_logger - INFO
....Order[15] {AfterFlush Event} id: 15, notes: test, customer_id: 21, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 5075.0000000000  row: 0x10edaa550  session: 0x10ec34af0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,947 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Shipping an order removes it from the balance ✅ (0.03 s)
&emsp;  Scenario: Shipping an order removes it from the balance  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And an order for "Ann" is created with 1 Widget and 2 Gadget  
&emsp;&emsp;    When the order is shipped  
&emsp;&emsp;    Then the balance of "Ann" is 0  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping an order removes it from the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Shipping an order removes it from the balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e9cb790) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,960 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10edab9d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,960 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10edab9d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,960 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb790)   										 - 2026-12-01 17:50:23,961 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb790)   										 - 2026-12-01 17:50:23,961 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 22, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10edab9d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,961 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec34160) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,964 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 16, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10eda9ed0  session: 0x10ec34160  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,964 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 16, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10eda9ed0  session: 0x10ec34160  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,964 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 16, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10eda9ed0  session: 0x10ec34160  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,964 - logic_logger - INFO
....Order[16] {Update - Adjusting order: amount_total} id: 16, notes: test, customer_id: 22, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10edabc50  session: 0x10ec34160  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,964 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Ann 1796176223952, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10eda8ed0  session: 0x10ec34160  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,964 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34160)   										 - 2026-12-01 17:50:23,964 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34160)   										 - 2026-12-01 17:50:23,965 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 22, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10edabc50  session: 0x10ec34160  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,965 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec35150) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,967 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 16, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10edabd50  session: 0x10ec35150  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,968 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 16, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10edabd50  session: 0x10ec35150  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,968 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 16, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10edabd50  session: 0x10ec35150  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,968 - logic_logger - INFO
....Order[16] {Update - Adjusting order: amount_total} id: 16, notes: test, customer_id: 22, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10edab350  session: 0x10ec35150  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,968 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Ann 1796176223952, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ea6f750  session: 0x10ec35150  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,968 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec35150)   										 - 2026-12-01 17:50:23,968 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec35150)   										 - 2026-12-01 17:50:23,969 - logic_logger - INFO
....Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 22, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10edab350  session: 0x10ec35150  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,969 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec349e0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,972 - logic_logger - INFO
..Order[16] {Update - client} id: 16, notes: test, customer_id: 22, CreatedOn: 2026-12-01, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 390.0000000000  row: 0x10eda9c50  session: 0x10ec349e0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,972 - logic_logger - INFO
....Customer[22] {Update - Adjusting customer: balance} id: 22, name: Ann 1796176223952, balance:  [390.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ed8e450  session: 0x10ec349e0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,972 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec349e0)   										 - 2026-12-01 17:50:23,972 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec349e0)   										 - 2026-12-01 17:50:23,973 - logic_logger - INFO
..Order[16] {AfterFlush Event} id: 16, notes: test, customer_id: 22, CreatedOn: 2026-12-01, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 390.0000000000  row: 0x10eda9c50  session: 0x10ec349e0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,973 - logic_logger - INFO
..Order[16] {order_shipping: published order 16 (live)} id: 16, notes: test, customer_id: 22, CreatedOn: 2026-12-01, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 390.0000000000  row: 0x10eda9c50  session: 0x10ec349e0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,978 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Unshipping an order adds it back to the balance ✅ (0.03 s)
&emsp;  Scenario: Unshipping an order adds it back to the balance  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And an order for "Ann" is created with 1 Widget and 2 Gadget  
&emsp;&emsp;    And the order is shipped  
&emsp;&emsp;    When the order is unshipped  
&emsp;&emsp;    Then the balance of "Ann" is 390  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Unshipping an order adds it back to the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Unshipping an order adds it back to the balance (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ec35370) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,991 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ed8fe50  session: 0x10ec35370  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,991 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ed8fe50  session: 0x10ec35370  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,991 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec35370)   										 - 2026-12-01 17:50:23,991 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec35370)   										 - 2026-12-01 17:50:23,992 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: test, customer_id: 23, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ed8fe50  session: 0x10ec35370  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,992 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9c9f20) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,994 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 17, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ebe28d0  session: 0x10e9c9f20  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,995 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 17, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ebe28d0  session: 0x10e9c9f20  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,995 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 17, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ebe28d0  session: 0x10e9c9f20  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,995 - logic_logger - INFO
....Order[17] {Update - Adjusting order: amount_total} id: 17, notes: test, customer_id: 23, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ed8fbd0  session: 0x10e9c9f20  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,995 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Ann 1796176223983, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ea6f450  session: 0x10e9c9f20  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,995 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9c9f20)   										 - 2026-12-01 17:50:23,995 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9c9f20)   										 - 2026-12-01 17:50:23,996 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: test, customer_id: 23, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ed8fbd0  session: 0x10e9c9f20  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,996 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec345a0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:23,998 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 17, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ebe0ad0  session: 0x10ec345a0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,998 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 17, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ebe0ad0  session: 0x10ec345a0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,999 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 17, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ebe0ad0  session: 0x10ec345a0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:23,999 - logic_logger - INFO
....Order[17] {Update - Adjusting order: amount_total} id: 17, notes: test, customer_id: 23, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10ea6ead0  session: 0x10ec345a0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,999 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Ann 1796176223983, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edaaad0  session: 0x10ec345a0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:23,999 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec345a0)   										 - 2026-12-01 17:50:23,999 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec345a0)   										 - 2026-12-01 17:50:24,000 - logic_logger - INFO
....Order[17] {AfterFlush Event} id: 17, notes: test, customer_id: 23, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10ea6ead0  session: 0x10ec345a0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,000 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec349e0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,003 - logic_logger - INFO
..Order[17] {Update - client} id: 17, notes: test, customer_id: 23, CreatedOn: 2026-12-01, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 390.0000000000  row: 0x10ebe2ad0  session: 0x10ec349e0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,003 - logic_logger - INFO
....Customer[23] {Update - Adjusting customer: balance} id: 23, name: Ann 1796176223983, balance:  [390.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edabf50  session: 0x10ec349e0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,003 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec349e0)   										 - 2026-12-01 17:50:24,003 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec349e0)   										 - 2026-12-01 17:50:24,004 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: test, customer_id: 23, CreatedOn: 2026-12-01, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 390.0000000000  row: 0x10ebe2ad0  session: 0x10ec349e0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,004 - logic_logger - INFO
..Order[17] {order_shipping: published order 17 (live)} id: 17, notes: test, customer_id: 23, CreatedOn: 2026-12-01, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 390.0000000000  row: 0x10ebe2ad0  session: 0x10ec349e0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,007 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec34af0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,009 - logic_logger - INFO
..Order[17] {Update - client} id: 17, notes: test, customer_id: 23, CreatedOn: 2026-12-01, date_shipped:  [2026-12-01-->] None, amount_total: 390.0000000000  row: 0x10ed8e8d0  session: 0x10ec34af0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,010 - logic_logger - INFO
....Customer[23] {Update - Adjusting customer: balance} id: 23, name: Ann 1796176223983, balance:  [0E-10-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edab350  session: 0x10ec34af0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,010 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34af0)   										 - 2026-12-01 17:50:24,010 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34af0)   										 - 2026-12-01 17:50:24,010 - logic_logger - INFO
..Order[17] {AfterFlush Event} id: 17, notes: test, customer_id: 23, CreatedOn: 2026-12-01, date_shipped:  [2026-12-01-->] None, amount_total: 390.0000000000  row: 0x10ed8e8d0  session: 0x10ec34af0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,010 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an order to another customer adjusts both balances ✅ (0.03 s)
&emsp;  Scenario: Moving an order to another customer adjusts both balances  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And a new customer "Bob" with credit limit 5000  
&emsp;&emsp;    And an order for "Ann" is created with 1 Widget and 2 Gadget  
&emsp;&emsp;    When the order is moved to "Bob"  
&emsp;&emsp;    Then the balance of "Ann" is 0  
&emsp;&emsp;    And the balance of "Bob" is 390  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an order to another customer adjusts both balances
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an order to another customer adjusts both balances (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ec357b0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,026 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10eda82d0  session: 0x10ec357b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,026 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10eda82d0  session: 0x10ec357b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,026 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec357b0)   										 - 2026-12-01 17:50:24,026 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec357b0)   										 - 2026-12-01 17:50:24,026 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 24, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10eda82d0  session: 0x10ec357b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,026 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cb020) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,029 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 18, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10eda9650  session: 0x10e9cb020  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,029 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 18, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10eda9650  session: 0x10e9cb020  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,029 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 18, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10eda9650  session: 0x10e9cb020  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,029 - logic_logger - INFO
....Order[18] {Update - Adjusting order: amount_total} id: 18, notes: test, customer_id: 24, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10edda2d0  session: 0x10e9cb020  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,029 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: Ann 1796176224015, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10eddaa50  session: 0x10e9cb020  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,030 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb020)   										 - 2026-12-01 17:50:24,030 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb020)   										 - 2026-12-01 17:50:24,030 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 24, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10edda2d0  session: 0x10e9cb020  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,031 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cb790) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,033 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 18, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10eda81d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,033 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 18, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10eda81d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,034 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 18, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10eda81d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,034 - logic_logger - INFO
....Order[18] {Update - Adjusting order: amount_total} id: 18, notes: test, customer_id: 24, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10edabd50  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,034 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: Ann 1796176224015, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10eda9950  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,034 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb790)   										 - 2026-12-01 17:50:24,034 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb790)   										 - 2026-12-01 17:50:24,035 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: test, customer_id: 24, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10edabd50  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,035 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec34f30) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,038 - logic_logger - INFO
..Order[18] {Update - client} id: 18, notes: test, customer_id:  [24-->] 25, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 390.0000000000  row: 0x10edaa5d0  session: 0x10ec34f30  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,038 - logic_logger - INFO
....Customer[25] {Update - Adjusting customer: balance, balance} id: 25, name: Bob 1796176224018, balance:  [0E-10-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ebe25d0  session: 0x10ec34f30  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,038 - logic_logger - INFO
....Customer[24] {Update - Adjusting Old customer} id: 24, name: Ann 1796176224015, balance:  [390.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ebe3dd0  session: 0x10ec34f30  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,038 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34f30)   										 - 2026-12-01 17:50:24,038 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34f30)   										 - 2026-12-01 17:50:24,039 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: test, customer_id:  [24-->] 25, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 390.0000000000  row: 0x10edaa5d0  session: 0x10ec34f30  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,039 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Item Pricing  

&nbsp;
&nbsp;

#### Scenario: Item price is copied from the product ✅ (0.02 s)
&emsp;  Scenario: Item price is copied from the product  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    When an order for "Ann" is created with 2 Widget  
&emsp;&emsp;    Then the item unit price is 90  
&emsp;&emsp;    And the item amount is 180  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Item price is copied from the product
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Item price is copied from the product (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ec35150) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,051 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10e95c950  session: 0x10ec35150  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,051 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10e95c950  session: 0x10ec35150  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,051 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec35150)   										 - 2026-12-01 17:50:24,051 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec35150)   										 - 2026-12-01 17:50:24,052 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 26, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10e95c950  session: 0x10ec35150  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,052 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec35260) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,054 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 19, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10eda8350  session: 0x10ec35260  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,054 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 19, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10eda8350  session: 0x10ec35260  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,055 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 19, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10eda8350  session: 0x10ec35260  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,055 - logic_logger - INFO
....Order[19] {Update - Adjusting order: amount_total} id: 19, notes: test, customer_id: 26, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000  row: 0x10ea6d750  session: 0x10ec35260  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,055 - logic_logger - INFO
......Customer[26] {Update - Adjusting customer: balance} id: 26, name: Ann 1796176224045, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edd8cd0  session: 0x10ec35260  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,055 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec35260)   										 - 2026-12-01 17:50:24,055 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec35260)   										 - 2026-12-01 17:50:24,056 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: test, customer_id: 26, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000  row: 0x10ea6d750  session: 0x10ec35260  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,056 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing the item's product re-copies the price ✅ (0.02 s)
&emsp;  Scenario: Changing the item's product re-copies the price  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And an order for "Ann" is created with 1 Widget  
&emsp;&emsp;    When the item's product is changed to Gadget  
&emsp;&emsp;    Then the item unit price is 150  
&emsp;&emsp;    And the order total is 150  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: A product price change does not reprice existing items ✅ (0.02 s)
&emsp;  Scenario: A product price change does not reprice existing items  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And a new product priced 10  
&emsp;&emsp;    And an order for "Ann" is created with 3 of the new product  
&emsp;&emsp;    When the new product's price is changed to 20  
&emsp;&emsp;    Then the item unit price is 10  
&emsp;&emsp;    And the order total is 30  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A product price change does not reprice existing items
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: A product price change does not reprice existing items (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ec34af0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,093 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ed8e650  session: 0x10ec34af0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,093 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ed8e650  session: 0x10ec34af0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,093 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34af0)   										 - 2026-12-01 17:50:24,093 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34af0)   										 - 2026-12-01 17:50:24,093 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 28, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ed8e650  session: 0x10ec34af0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,093 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec35150) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,096 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 21, product_id: 7, quantity: 3, amount: None, unit_price: None  row: 0x10ebe3e50  session: 0x10ec35150  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,096 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 21, product_id: 7, quantity: 3, amount: None, unit_price: 10.0000000000  row: 0x10ebe3e50  session: 0x10ec35150  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,097 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 21, product_id: 7, quantity: 3, amount: 30.0000000000, unit_price: 10.0000000000  row: 0x10ebe3e50  session: 0x10ec35150  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,097 - logic_logger - INFO
....Order[21] {Update - Adjusting order: amount_total} id: 21, notes: test, customer_id: 28, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 30.0000000000  row: 0x10edd8950  session: 0x10ec35150  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,097 - logic_logger - INFO
......Customer[28] {Update - Adjusting customer: balance} id: 28, name: Ann 1796176224086, balance:  [0E-10-->] 30.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edd8850  session: 0x10ec35150  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,097 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec35150)   										 - 2026-12-01 17:50:24,097 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec35150)   										 - 2026-12-01 17:50:24,097 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: test, customer_id: 28, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 30.0000000000  row: 0x10edd8950  session: 0x10ec35150  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,098 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing the quantity recomputes the amount ✅ (0.02 s)
&emsp;  Scenario: Changing the quantity recomputes the amount  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And an order for "Ann" is created with 1 Widget  
&emsp;&emsp;    When the item quantity is changed to 3  
&emsp;&emsp;    Then the item amount is 270  
&emsp;&emsp;    And the order total is 270  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing the quantity recomputes the amount
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Changing the quantity recomputes the amount (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e9cb130) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,113 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10eda8ad0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,113 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10eda8ad0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,114 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb130)   										 - 2026-12-01 17:50:24,114 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb130)   										 - 2026-12-01 17:50:24,114 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 29, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10eda8ad0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,114 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec357b0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,117 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 22, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10edaa0d0  session: 0x10ec357b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,117 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 22, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10edaa0d0  session: 0x10ec357b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,117 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 22, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10edaa0d0  session: 0x10ec357b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,117 - logic_logger - INFO
....Order[22] {Update - Adjusting order: amount_total} id: 22, notes: test, customer_id: 29, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ebe23d0  session: 0x10ec357b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,117 - logic_logger - INFO
......Customer[29] {Update - Adjusting customer: balance} id: 29, name: Ann 1796176224107, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ed8fed0  session: 0x10ec357b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,117 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec357b0)   										 - 2026-12-01 17:50:24,117 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec357b0)   										 - 2026-12-01 17:50:24,118 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 29, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ebe23d0  session: 0x10ec357b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,118 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec35150) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,121 - logic_logger - INFO
..Item[29] {Update - client} id: 29, order_id: 22, product_id: 2, quantity:  [1-->] 3, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10edaa4d0  session: 0x10ec35150  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,121 - logic_logger - INFO
..Item[29] {Formula amount} id: 29, order_id: 22, product_id: 2, quantity:  [1-->] 3, amount:  [90.0000000000-->] 270.0000000000, unit_price: 90.0000000000  row: 0x10edaa4d0  session: 0x10ec35150  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,121 - logic_logger - INFO
....Order[22] {Update - Adjusting order: amount_total} id: 22, notes: test, customer_id: 29, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 270.0000000000  row: 0x10edd8050  session: 0x10ec35150  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,121 - logic_logger - INFO
......Customer[29] {Update - Adjusting customer: balance} id: 29, name: Ann 1796176224107, balance:  [90.0000000000-->] 270.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edd9cd0  session: 0x10ec35150  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,122 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec35150)   										 - 2026-12-01 17:50:24,122 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec35150)   										 - 2026-12-01 17:50:24,122 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: test, customer_id: 29, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 270.0000000000  row: 0x10edd8050  session: 0x10ec35150  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,122 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Order Total  

&nbsp;
&nbsp;

#### Scenario: Adding items totals the order ✅ (0.03 s)
&emsp;  Scenario: Adding items totals the order  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    When an order for "Ann" is created with 1 Widget and 2 Gadget  
&emsp;&emsp;    Then the order total is 390  
&emsp;&emsp;    And the balance of "Ann" is 390  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Adding items totals the order
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Adding items totals the order (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ec34af0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,139 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ebe2650  session: 0x10ec34af0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,139 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ebe2650  session: 0x10ec34af0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,139 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34af0)   										 - 2026-12-01 17:50:24,139 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34af0)   										 - 2026-12-01 17:50:24,139 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 30, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ebe2650  session: 0x10ec34af0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,139 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec349e0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,142 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 23, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ebe3e50  session: 0x10ec349e0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,142 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 23, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ebe3e50  session: 0x10ec349e0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,143 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 23, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ebe3e50  session: 0x10ec349e0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,143 - logic_logger - INFO
....Order[23] {Update - Adjusting order: amount_total} id: 23, notes: test, customer_id: 30, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10edd81d0  session: 0x10ec349e0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,143 - logic_logger - INFO
......Customer[30] {Update - Adjusting customer: balance} id: 30, name: Ann 1796176224130, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10eddbcd0  session: 0x10ec349e0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,143 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec349e0)   										 - 2026-12-01 17:50:24,143 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec349e0)   										 - 2026-12-01 17:50:24,145 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 30, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10edd81d0  session: 0x10ec349e0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,145 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cb790) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,147 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 23, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10edaa3d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,147 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 23, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10edaa3d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,148 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 23, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10edaa3d0  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,148 - logic_logger - INFO
....Order[23] {Update - Adjusting order: amount_total} id: 23, notes: test, customer_id: 30, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10eda81d0  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,148 - logic_logger - INFO
......Customer[30] {Update - Adjusting customer: balance} id: 30, name: Ann 1796176224130, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ed8e250  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,148 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb790)   										 - 2026-12-01 17:50:24,148 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb790)   										 - 2026-12-01 17:50:24,149 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: test, customer_id: 30, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10eda81d0  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,149 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting an item reduces the order total ✅ (0.03 s)
&emsp;  Scenario: Deleting an item reduces the order total  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And an order for "Ann" is created with 1 Widget and 2 Gadget  
&emsp;&emsp;    When the Gadget item is deleted  
&emsp;&emsp;    Then the order total is 90  
&emsp;&emsp;    And the balance of "Ann" is 90  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting an item reduces the order total
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Deleting an item reduces the order total (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e9cbce0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,163 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ed8e3d0  session: 0x10e9cbce0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,163 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ed8e3d0  session: 0x10e9cbce0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,163 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cbce0)   										 - 2026-12-01 17:50:24,163 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cbce0)   										 - 2026-12-01 17:50:24,163 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 31, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ed8e3d0  session: 0x10e9cbce0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,163 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec345a0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,166 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 24, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ed8e750  session: 0x10ec345a0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,166 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 24, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ed8e750  session: 0x10ec345a0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,167 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 24, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ed8e750  session: 0x10ec345a0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,167 - logic_logger - INFO
....Order[24] {Update - Adjusting order: amount_total} id: 24, notes: test, customer_id: 31, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ebe1ed0  session: 0x10ec345a0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,167 - logic_logger - INFO
......Customer[31] {Update - Adjusting customer: balance} id: 31, name: Ann 1796176224155, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ebe0fd0  session: 0x10ec345a0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,167 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec345a0)   										 - 2026-12-01 17:50:24,167 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec345a0)   										 - 2026-12-01 17:50:24,167 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 31, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ebe1ed0  session: 0x10ec345a0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,167 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec34050) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,170 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 24, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ed8e650  session: 0x10ec34050  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,170 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 24, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ed8e650  session: 0x10ec34050  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,170 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 24, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ed8e650  session: 0x10ec34050  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,171 - logic_logger - INFO
....Order[24] {Update - Adjusting order: amount_total} id: 24, notes: test, customer_id: 31, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10ebe20d0  session: 0x10ec34050  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,171 - logic_logger - INFO
......Customer[31] {Update - Adjusting customer: balance} id: 31, name: Ann 1796176224155, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ebe0250  session: 0x10ec34050  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,171 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34050)   										 - 2026-12-01 17:50:24,171 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34050)   										 - 2026-12-01 17:50:24,171 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 31, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10ebe20d0  session: 0x10ec34050  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,171 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec35d00) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,174 - logic_logger - INFO
..Item[33] {Delete - client} id: 33, order_id: 24, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ed8fed0  session: 0x10ec35d00  ins_upd_dlt: dlt, initial: dlt - 2026-12-01 17:50:24,174 - logic_logger - INFO
....Order[24] {Update - Adjusting order: amount_total} id: 24, notes: test, customer_id: 31, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [390.0000000000-->] 90.0000000000  row: 0x10eddb6d0  session: 0x10ec35d00  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,174 - logic_logger - INFO
......Customer[31] {Update - Adjusting customer: balance} id: 31, name: Ann 1796176224155, balance:  [390.0000000000-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edd8750  session: 0x10ec35d00  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,175 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec35d00)   										 - 2026-12-01 17:50:24,175 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec35d00)   										 - 2026-12-01 17:50:24,175 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test, customer_id: 31, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [390.0000000000-->] 90.0000000000  row: 0x10eddb6d0  session: 0x10ec35d00  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,175 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an item to another order adjusts both orders ✅ (0.04 s)
&emsp;  Scenario: Moving an item to another order adjusts both orders  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And an order for "Ann" is created with 1 Widget and 2 Gadget  
&emsp;&emsp;    And a second order for "Ann" is created with 1 Widget  
&emsp;&emsp;    When the Gadget item is moved to the second order  
&emsp;&emsp;    Then the order total is 90  
&emsp;&emsp;    And the second order total is 390  
&emsp;&emsp;    And the balance of "Ann" is 480  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an item to another order adjusts both orders
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an item to another order adjusts both orders (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e9cbce0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,189 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ebe2750  session: 0x10e9cbce0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,189 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ebe2750  session: 0x10e9cbce0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,189 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cbce0)   										 - 2026-12-01 17:50:24,190 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cbce0)   										 - 2026-12-01 17:50:24,190 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 32, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ebe2750  session: 0x10e9cbce0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,190 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cbf00) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,192 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 25, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ea6f5d0  session: 0x10e9cbf00  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,192 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 25, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ea6f5d0  session: 0x10e9cbf00  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,193 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 25, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ea6f5d0  session: 0x10e9cbf00  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,193 - logic_logger - INFO
....Order[25] {Update - Adjusting order: amount_total} id: 25, notes: test, customer_id: 32, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ed8e1d0  session: 0x10e9cbf00  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,193 - logic_logger - INFO
......Customer[32] {Update - Adjusting customer: balance} id: 32, name: Ann 1796176224181, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ed8edd0  session: 0x10e9cbf00  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,193 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cbf00)   										 - 2026-12-01 17:50:24,193 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cbf00)   										 - 2026-12-01 17:50:24,194 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 32, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ed8e1d0  session: 0x10e9cbf00  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,194 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cb130) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,196 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 25, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10e9a5ed0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,196 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 25, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10e9a5ed0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,197 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 25, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10e9a5ed0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,197 - logic_logger - INFO
....Order[25] {Update - Adjusting order: amount_total} id: 25, notes: test, customer_id: 32, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10ed8e5d0  session: 0x10e9cb130  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,197 - logic_logger - INFO
......Customer[32] {Update - Adjusting customer: balance} id: 32, name: Ann 1796176224181, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10eda8ad0  session: 0x10e9cb130  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,197 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb130)   										 - 2026-12-01 17:50:24,197 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb130)   										 - 2026-12-01 17:50:24,198 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 32, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10ed8e5d0  session: 0x10e9cb130  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,198 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec35ae0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,202 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ed8eb50  session: 0x10ec35ae0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,202 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ed8eb50  session: 0x10ec35ae0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,202 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec35ae0)   										 - 2026-12-01 17:50:24,203 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec35ae0)   										 - 2026-12-01 17:50:24,203 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 32, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ed8eb50  session: 0x10ec35ae0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,203 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec359d0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,205 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 26, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ea6d3d0  session: 0x10ec359d0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,205 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 26, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ea6d3d0  session: 0x10ec359d0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,206 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 26, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ea6d3d0  session: 0x10ec359d0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,206 - logic_logger - INFO
....Order[26] {Update - Adjusting order: amount_total} id: 26, notes: test, customer_id: 32, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10edab1d0  session: 0x10ec359d0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,206 - logic_logger - INFO
......Customer[32] {Update - Adjusting customer: balance} id: 32, name: Ann 1796176224181, balance:  [390.0000000000-->] 480.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edaa1d0  session: 0x10ec359d0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,206 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec359d0)   										 - 2026-12-01 17:50:24,206 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec359d0)   										 - 2026-12-01 17:50:24,207 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 32, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10edab1d0  session: 0x10ec359d0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,207 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec34050) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,210 - logic_logger - INFO
..Item[35] {Update - client} id: 35, order_id:  [25-->] 26, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ebe33d0  session: 0x10ec34050  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,210 - logic_logger - INFO
..Item[35] {Prune Formula: amount [['quantity', 'unit_price']]} id: 35, order_id:  [25-->] 26, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ebe33d0  session: 0x10ec34050  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,210 - logic_logger - INFO
....Order[26] {Update - Adjusting order: amount_total, amount_total} id: 26, notes: test, customer_id: 32, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10edaae50  session: 0x10ec34050  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,210 - logic_logger - INFO
......Customer[32] {Update - Adjusting customer: balance} id: 32, name: Ann 1796176224181, balance:  [480.0000000000-->] 780.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edd9850  session: 0x10ec34050  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,210 - logic_logger - INFO
....Order[25] {Update - Adjusting Old order} id: 25, notes: test, customer_id: 32, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [390.0000000000-->] 90.0000000000  row: 0x10eda88d0  session: 0x10ec34050  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,210 - logic_logger - INFO
......Customer[32] {Update - Adjusting customer: balance} id: 32, name: Ann 1796176224181, balance:  [780.0000000000-->] 480.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edd9850  session: 0x10ec34050  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,210 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34050)   										 - 2026-12-01 17:50:24,211 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34050)   										 - 2026-12-01 17:50:24,211 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: test, customer_id: 32, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10edaae50  session: 0x10ec34050  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,211 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test, customer_id: 32, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [390.0000000000-->] 90.0000000000  row: 0x10eda88d0  session: 0x10ec34050  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,211 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting an order deletes its items ✅ (0.03 s)
&emsp;  Scenario: Deleting an order deletes its items  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And an order for "Ann" is created with 1 Widget and 2 Gadget  
&emsp;&emsp;    When the order is deleted  
&emsp;&emsp;    Then the order has no items left  
&emsp;&emsp;    And the balance of "Ann" is 0  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting an order deletes its items
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Deleting an order deletes its items (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e9cb130) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,228 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ea6f7d0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,228 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ea6f7d0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,228 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb130)   										 - 2026-12-01 17:50:24,228 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb130)   										 - 2026-12-01 17:50:24,228 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 33, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ea6f7d0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,228 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cb790) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,231 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 27, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ebe1d50  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,231 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 27, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ebe1d50  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,232 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 27, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ebe1d50  session: 0x10e9cb790  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,232 - logic_logger - INFO
....Order[27] {Update - Adjusting order: amount_total} id: 27, notes: test, customer_id: 33, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10edaa7d0  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,232 - logic_logger - INFO
......Customer[33] {Update - Adjusting customer: balance} id: 33, name: Ann 1796176224219, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edabf50  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,232 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb790)   										 - 2026-12-01 17:50:24,232 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb790)   										 - 2026-12-01 17:50:24,233 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 33, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10edaa7d0  session: 0x10e9cb790  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,233 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cb020) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,235 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 27, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ebe0bd0  session: 0x10e9cb020  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,235 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 27, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ebe0bd0  session: 0x10e9cb020  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,236 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 27, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ebe0bd0  session: 0x10e9cb020  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,236 - logic_logger - INFO
....Order[27] {Update - Adjusting order: amount_total} id: 27, notes: test, customer_id: 33, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10edaaed0  session: 0x10e9cb020  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,236 - logic_logger - INFO
......Customer[33] {Update - Adjusting customer: balance} id: 33, name: Ann 1796176224219, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edab8d0  session: 0x10e9cb020  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,236 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb020)   										 - 2026-12-01 17:50:24,236 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb020)   										 - 2026-12-01 17:50:24,237 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 33, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10edaaed0  session: 0x10e9cb020  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,237 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec35260) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,240 - logic_logger - INFO
..Order[27] {Delete - client} id: 27, notes: test, customer_id: 33, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 390.0000000000  row: 0x10ea6d1d0  session: 0x10ec35260  ins_upd_dlt: dlt, initial: dlt - 2026-12-01 17:50:24,240 - logic_logger - INFO
....Customer[33] {Update - Adjusting customer: balance} id: 33, name: Ann 1796176224219, balance:  [390.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ed8f650  session: 0x10ec35260  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,240 - logic_logger - INFO
..Item[37] {Delete - client} id: 37, order_id: 27, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10eda8ad0  session: 0x10ec35260  ins_upd_dlt: dlt, initial: dlt - 2026-12-01 17:50:24,240 - logic_logger - INFO
..Item[37] {No adjustment on deleted parent: order} id: 37, order_id: 27, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10eda8ad0  session: 0x10ec35260  ins_upd_dlt: dlt, initial: dlt - 2026-12-01 17:50:24,240 - logic_logger - INFO
..Item[38] {Delete - client} id: 38, order_id: 27, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10eda9a50  session: 0x10ec35260  ins_upd_dlt: dlt, initial: dlt - 2026-12-01 17:50:24,240 - logic_logger - INFO
..Item[38] {No adjustment on deleted parent: order} id: 38, order_id: 27, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10eda9a50  session: 0x10ec35260  ins_upd_dlt: dlt, initial: dlt - 2026-12-01 17:50:24,240 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec35260)   										 - 2026-12-01 17:50:24,240 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec35260)   										 - 2026-12-01 17:50:24,241 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test, customer_id: 33, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 390.0000000000  row: 0x10ea6d1d0  session: 0x10ec35260  ins_upd_dlt: dlt, initial: dlt - 2026-12-01 17:50:24,241 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: An order for an unknown customer is rejected ✅ (0.01 s)
&emsp;  Scenario: An order for an unknown customer is rejected  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    When an order is created for a customer that does not exist  
&emsp;&emsp;    Then the request is rejected with "Missing Parent"  

_No rules fired in this scenario's logic log._

&nbsp;
&nbsp;

#### Scenario: Product supplier count follows its supplier links ✅ (0.01 s)
&emsp;  Scenario: Product supplier count follows its supplier links  
&emsp;&emsp;    Given a new product priced 10  
&emsp;&emsp;    When a supplier link is added for the new product  
&emsp;&emsp;    Then the new product's supplier count is 1  
&emsp;&emsp;    When the supplier link is deleted  
&emsp;&emsp;    Then the new product's supplier count is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Product supplier count follows its supplier links
```
  Product  
    1. Derive Product.count_suppliers as Count(ProductSupplier Where  - None)  
```
**Logic Log** in Scenario: Product supplier count follows its supplier links (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ec35590) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,259 - logic_logger - INFO
..ProductSupplier[None] {Insert - client} id: None, product_id: 8, supplier_id: 1, supplier_part_number: None, unit_cost: 5, lead_time_days: None  row: 0x10eda9dd0  session: 0x10ec35590  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,259 - logic_logger - INFO
....Product[8] {Update - Adjusting product: count_suppliers} id: 8, name: Test product 1796176224255, count_suppliers:  [0-->] 1, unit_price: 10.0000000000  row: 0x10ed9b150  session: 0x10ec35590  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,260 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec35590)   										 - 2026-12-01 17:50:24,260 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec35590)   										 - 2026-12-01 17:50:24,260 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cabe0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,265 - logic_logger - INFO
..ProductSupplier[3] {Delete - client} id: 3, product_id: 8, supplier_id: 1, supplier_part_number: None, unit_cost: 5.0000000000, lead_time_days: None  row: 0x10ed8fed0  session: 0x10e9cabe0  ins_upd_dlt: dlt, initial: dlt - 2026-12-01 17:50:24,265 - logic_logger - INFO
....Product[8] {Update - Adjusting product: count_suppliers} id: 8, name: Test product 1796176224255, count_suppliers:  [1-->] 0, unit_price: 10.0000000000  row: 0x10ed9baf0  session: 0x10e9cabe0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,266 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cabe0)   										 - 2026-12-01 17:50:24,266 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cabe0)   										 - 2026-12-01 17:50:24,266 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Security  

&nbsp;
&nbsp;

#### Scenario: A request without a token is rejected ✅ (0.00 s)
&emsp;  Scenario: A request without a token is rejected  
&emsp;&emsp;    When customers are read without a token  
&emsp;&emsp;    Then the read answers 401  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: The health check needs no token ✅ (0.00 s)
&emsp;  Scenario: The health check needs no token  
&emsp;&emsp;    When the health check is called without a token  
&emsp;&emsp;    Then the read answers 200  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: A sales user sees only qualifying customers ✅ (0.04 s)
&emsp;  Scenario: A sales user sees only qualifying customers  
&emsp;&emsp;    Given a new customer "Low" with credit limit 1000  
&emsp;&emsp;    And a new customer "High" with credit limit 5000  
&emsp;&emsp;    When sales user s1 reads the customers  
&emsp;&emsp;    Then the sales user sees "High"  
&emsp;&emsp;    And the sales user does not see "Low"  

_No rules fired in this scenario's logic log._

&nbsp;
&nbsp;

### Feature: Shipping Message  

&nbsp;
&nbsp;

#### Scenario: Shipping an order publishes it ✅ (0.03 s)
&emsp;  Scenario: Shipping an order publishes it  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And an order for "Ann" is created with 1 Widget and 2 Gadget  
&emsp;&emsp;    When the order is shipped  
&emsp;&emsp;    Then 1 order_shipping message is published for the order  
&emsp;&emsp;    And the message has total 390, the customer name, and items Widget then Gadget  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping an order publishes it
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Shipping an order publishes it (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e9cb130) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,323 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ea6edd0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,323 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ea6edd0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,323 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb130)   										 - 2026-12-01 17:50:24,324 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb130)   										 - 2026-12-01 17:50:24,324 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 37, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ea6edd0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,324 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cabe0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,326 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 28, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ebe0ad0  session: 0x10e9cabe0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,327 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 28, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ebe0ad0  session: 0x10e9cabe0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,327 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 28, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ebe0ad0  session: 0x10e9cabe0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,327 - logic_logger - INFO
....Order[28] {Update - Adjusting order: amount_total} id: 28, notes: test, customer_id: 37, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10edab050  session: 0x10e9cabe0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,327 - logic_logger - INFO
......Customer[37] {Update - Adjusting customer: balance} id: 37, name: Ann 1796176224314, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10eda8ed0  session: 0x10e9cabe0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,327 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cabe0)   										 - 2026-12-01 17:50:24,327 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cabe0)   										 - 2026-12-01 17:50:24,328 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 37, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10edab050  session: 0x10e9cabe0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,328 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec346b0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,330 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 28, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ebe32d0  session: 0x10ec346b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,331 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 28, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ebe32d0  session: 0x10ec346b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,331 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 28, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ebe32d0  session: 0x10ec346b0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,331 - logic_logger - INFO
....Order[28] {Update - Adjusting order: amount_total} id: 28, notes: test, customer_id: 37, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10eda9650  session: 0x10ec346b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,331 - logic_logger - INFO
......Customer[37] {Update - Adjusting customer: balance} id: 37, name: Ann 1796176224314, balance:  [90.0000000000-->] 390.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edd8b50  session: 0x10ec346b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,331 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec346b0)   										 - 2026-12-01 17:50:24,331 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec346b0)   										 - 2026-12-01 17:50:24,332 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 37, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10eda9650  session: 0x10ec346b0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,332 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec34f30) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,335 - logic_logger - INFO
..Order[28] {Update - client} id: 28, notes: test, customer_id: 37, CreatedOn: 2026-12-01, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 390.0000000000  row: 0x10ebe0bd0  session: 0x10ec34f30  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,335 - logic_logger - INFO
....Customer[37] {Update - Adjusting customer: balance} id: 37, name: Ann 1796176224314, balance:  [390.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10edd9850  session: 0x10ec34f30  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,335 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34f30)   										 - 2026-12-01 17:50:24,335 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34f30)   										 - 2026-12-01 17:50:24,336 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test, customer_id: 37, CreatedOn: 2026-12-01, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 390.0000000000  row: 0x10ebe0bd0  session: 0x10ec34f30  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,336 - logic_logger - INFO
..Order[28] {order_shipping: published order 28 (live)} id: 28, notes: test, customer_id: 37, CreatedOn: 2026-12-01, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 390.0000000000  row: 0x10ebe0bd0  session: 0x10ec34f30  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,337 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: An order inserted already shipped is published ✅ (0.01 s)
&emsp;  Scenario: An order inserted already shipped is published  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    When an order for "Ann" is created already shipped  
&emsp;&emsp;    Then 1 order_shipping message is published for the order  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: An order inserted already shipped is published
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
```
**Logic Log** in Scenario: An order inserted already shipped is published (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10ec359d0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,345 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 38, CreatedOn: None, date_shipped: 2026-12-01 00:00:00, amount_total: None  row: 0x10ed8e950  session: 0x10ec359d0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,345 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 38, CreatedOn: None, date_shipped: 2026-12-01 00:00:00, amount_total: 0  row: 0x10ed8e950  session: 0x10ec359d0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,345 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec359d0)   										 - 2026-12-01 17:50:24,346 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec359d0)   										 - 2026-12-01 17:50:24,346 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test, customer_id: 38, CreatedOn: 2026-12-01, date_shipped: 2026-12-01 00:00:00, amount_total: 0  row: 0x10ed8e950  session: 0x10ec359d0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,346 - logic_logger - INFO
..Order[29] {order_shipping: published order 29 (live)} id: 29, notes: test, customer_id: 38, CreatedOn: 2026-12-01, date_shipped: 2026-12-01 00:00:00, amount_total: 0  row: 0x10ed8e950  session: 0x10ec359d0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,347 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Re-dating a shipped order does not publish again ✅ (0.03 s)
&emsp;  Scenario: Re-dating a shipped order does not publish again  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And an order for "Ann" is created with 1 Widget  
&emsp;&emsp;    And the order is shipped  
&emsp;&emsp;    When the ship date is changed to another date  
&emsp;&emsp;    Then 1 order_shipping message is published for the order  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Re-dating a shipped order does not publish again
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Re-dating a shipped order does not publish again (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e9cabe0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,358 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10eda9f50  session: 0x10e9cabe0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,358 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 39, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10eda9f50  session: 0x10e9cabe0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,358 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cabe0)   										 - 2026-12-01 17:50:24,359 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cabe0)   										 - 2026-12-01 17:50:24,359 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 39, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10eda9f50  session: 0x10e9cabe0  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,359 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9cb130) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,362 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 30, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10eda86d0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,362 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 30, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10eda86d0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,362 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 30, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10eda86d0  session: 0x10e9cb130  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,362 - logic_logger - INFO
....Order[30] {Update - Adjusting order: amount_total} id: 30, notes: test, customer_id: 39, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ed8fed0  session: 0x10e9cb130  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,362 - logic_logger - INFO
......Customer[39] {Update - Adjusting customer: balance} id: 39, name: Ann 1796176224351, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ea6f7d0  session: 0x10e9cb130  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,363 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9cb130)   										 - 2026-12-01 17:50:24,363 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9cb130)   										 - 2026-12-01 17:50:24,363 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 39, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ed8fed0  session: 0x10e9cb130  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,363 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e9c9f20) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,367 - logic_logger - INFO
..Order[30] {Update - client} id: 30, notes: test, customer_id: 39, CreatedOn: 2026-12-01, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 90.0000000000  row: 0x10eda9550  session: 0x10e9c9f20  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,367 - logic_logger - INFO
....Customer[39] {Update - Adjusting customer: balance} id: 39, name: Ann 1796176224351, balance:  [90.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ebe1ed0  session: 0x10e9c9f20  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,367 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e9c9f20)   										 - 2026-12-01 17:50:24,367 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e9c9f20)   										 - 2026-12-01 17:50:24,367 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 39, CreatedOn: 2026-12-01, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 90.0000000000  row: 0x10eda9550  session: 0x10e9c9f20  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,367 - logic_logger - INFO
..Order[30] {order_shipping: published order 30 (live)} id: 30, notes: test, customer_id: 39, CreatedOn: 2026-12-01, date_shipped:  [None-->] 2026-12-01 00:00:00, amount_total: 90.0000000000  row: 0x10eda9550  session: 0x10e9c9f20  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,369 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec34af0) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,372 - logic_logger - INFO
..Order[30] {Update - client} id: 30, notes: test, customer_id: 39, CreatedOn: 2026-12-01, date_shipped:  [2026-12-01-->] 2030-01-01 00:00:00, amount_total: 90.0000000000  row: 0x10eda9a50  session: 0x10ec34af0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,372 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34af0)   										 - 2026-12-01 17:50:24,373 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34af0)   										 - 2026-12-01 17:50:24,373 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test, customer_id: 39, CreatedOn: 2026-12-01, date_shipped:  [2026-12-01-->] 2030-01-01 00:00:00, amount_total: 90.0000000000  row: 0x10eda9a50  session: 0x10ec34af0  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,373 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing an unshipped order does not publish ✅ (0.02 s)
&emsp;  Scenario: Changing an unshipped order does not publish  
&emsp;&emsp;    Given a new customer "Ann" with credit limit 5000  
&emsp;&emsp;    And an order for "Ann" is created with 1 Widget  
&emsp;&emsp;    When the order notes are changed  
&emsp;&emsp;    Then 0 order_shipping messages are published for the order  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing an unshipped order does not publish
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6)  
  Order  
    2. RowEvent Order._publish_order_shipping() name: shipping_publish  
    3. RowEvent Order._created_on_default() name: created_on_default  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Changing an unshipped order does not publish (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ec35d00) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,383 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ebe2650  session: 0x10ec35d00  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,383 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ebe2650  session: 0x10ec35d00  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,383 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec35d00)   										 - 2026-12-01 17:50:24,384 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec35d00)   										 - 2026-12-01 17:50:24,384 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 40, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 0  row: 0x10ebe2650  session: 0x10ec35d00  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,384 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec35480) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,386 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 31, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10edaa1d0  session: 0x10ec35480  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,387 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 31, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10edaa1d0  session: 0x10ec35480  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,387 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 31, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10edaa1d0  session: 0x10ec35480  ins_upd_dlt: ins, initial: ins - 2026-12-01 17:50:24,387 - logic_logger - INFO
....Order[31] {Update - Adjusting order: amount_total} id: 31, notes: test, customer_id: 40, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10eddbb50  session: 0x10ec35480  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,387 - logic_logger - INFO
......Customer[40] {Update - Adjusting customer: balance} id: 40, name: Ann 1796176224377, balance:  [0E-10-->] 90.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ee48650  session: 0x10ec35480  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,387 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec35480)   										 - 2026-12-01 17:50:24,387 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec35480)   										 - 2026-12-01 17:50:24,388 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: test, customer_id: 40, CreatedOn: 2026-12-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10eddbb50  session: 0x10ec35480  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,388 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ec34f30) (sqlalchemy before_flush)			 - 2026-12-01 17:50:24,391 - logic_logger - INFO
..Order[31] {Update - client} id: 31, notes:  [test-->] changed, customer_id: 40, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 90.0000000000  row: 0x10eda8ad0  session: 0x10ec34f30  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,391 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ec34f30)   										 - 2026-12-01 17:50:24,391 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ec34f30)   										 - 2026-12-01 17:50:24,391 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes:  [test-->] changed, customer_id: 40, CreatedOn: 2026-12-01, date_shipped: None, amount_total: 90.0000000000  row: 0x10eda8ad0  session: 0x10ec34f30  ins_upd_dlt: upd, initial: upd - 2026-12-01 17:50:24,391 - logic_logger - INFO

```
</details>

&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/demo_eai_modernized/test/api_logic_server_behave/behave_run.py completed at December 01, 2026 17:50:24  
Behave run time: 2.111 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | December 15, 2026 09:44 |
| Generator | `requirements_traceability_report.py` 2.41 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 41a5610aa4f5) |
| Tests last ran | December 01, 2026 17:50 |
| Project | demo_eai_modernized |
| Source commit | d0273b60 (uncommitted changes) |
| Project created | December 01, 2026 17:38:37 |
| Requirement files read | `docs/requirements/b2b_order_intake/requirements.md` (sha256 0b5e9d84)<br>`docs/requirements/check_credit/requirements.md` (sha256 606fd540)<br>`docs/requirements/item_pricing/requirements.md` (sha256 ac2348ad)<br>`docs/requirements/order_entry/requirements.md` (sha256 a6a58a38)<br>`docs/requirements/order_total/requirements.md` (sha256 9a706f09)<br>`docs/requirements/shipping_message/requirements.md` (sha256 98c0aa74) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

