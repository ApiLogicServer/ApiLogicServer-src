# Requirements Traceability Report (RTR)

*Unlike most requirements documents, this one is derived from the running system, so it cannot drift from what the system does. That is possible because the logic is rules, not code: declarations you can read, enforced on every update. Each requirement is shown with the rules that implement it and the tests that prove it.*

<blockquote>

**About this system** _(from [readme.md](../../readme.md))_

<div style="float: right; width: 400px; margin: 0 0 0.5em 1.5em;" markdown>

![demo-eai](https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/images/integration/demo-eai.png)

</div>

**What it is:** an order system. Partners send orders through a B2B API and a Kafka topic; rules enforce credit limits; shipping is notified by Kafka; the sales role sees only its customers; and the home page shows that orders are flowing.

**How it's created:** you paste a short script into your AI assistant. It creates the project, implements six requirements (Gherkin), then writes and runs the tests, and creates a traceability report. About 20 minutes, nothing written by hand.

<div style="clear: both;"></div>

</blockquote>

&nbsp;


**Project:** basic_demo_eai &nbsp;|&nbsp; **Generated:** January 01, 2027 09:24 &nbsp;|&nbsp; **Rules:** 19 &nbsp;|&nbsp; **Test scenarios:** 34 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.42

**Last test run:** January 01, 2027 09:23, took 7.2 s (0m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 6 requirements implemented; all tested; all 34 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 34 passed, 0 failed (January 01, 2027 09:23, 0m ago); took 7.2 s |
| Rules | 19 (16 declarative, 3 Python events) |
| Rule coverage | 17 of 19 rules ran in tests - not run: §1 Business Logic — Check Credit; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **4 to review** 🔴, 14 FYI 🟡: the assumptions the AI made beyond the requirements ([demo_eai/ad-libs.md](demo_eai/ad-libs.md)) |
| Security | enabled (Keycloak provider); 11 roles, 1 row-level grant |
| Messages and APIs | 2 Kafka topics in, 2 out; 5 HTTP endpoints |
| Kafka | live (localhost:9092): subscribe tested through the broker; outbound messages checked in the log |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._



&nbsp;

### What flows in and out

```mermaid
flowchart LR
    sys[["basic_demo_eai<br/>19 rules, enforced at every commit"]]
    app("Admin App, JSON:API, agents") --> sys
    kin0[/"Kafka: order_b2b"/] --> sys
    hin0("POST /api/OrderB2B/OrderB2B") --> sys
    sys -.-> hget0("Dashboard: /chart_graphics/…, /dashboard")
    sys --> kout0[/"Kafka: order_shipping"/]
```

_Not drawn: `order_b2b_processed`, which the system both publishes and consumes (an internal step; see the table)._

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
| Requirements | 6 |
| Implemented (at least one file) | 6 of 6 |
| Tested (at least one scenario) | 6 of 6 |
| Implementation not traced to a requirement | none |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 34 passed, 0 failed; took 7.2 s |
| Scenarios with a logic log | 31 of 34 |
| Rules seen in at least one scenario's log | 17 of 19 - not seen: `Item: not logic_row.are_attributes_changed([Item.unit_price]) or logic_row.are_attributes_changed([Item.product_id])` (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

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

| Requirement | Implemented by | Rules | Tests |
|---|---|---|---|
| §1 Business Logic — Check Credit | [logic/logic_discovery/check_credit.py](../../logic/logic_discovery/check_credit.py) | 6 | ✅ 14 scenarios: 14 passed |
| §2 B2B API — Accept orders from external partners | [api/api_discovery/order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) | 0 | ✅ 2 scenarios: 2 passed |
| §3 Kafka Subscribe — Inbound orders from sales channel | [logic/logic_discovery/order_b2b_consume.py](../../logic/logic_discovery/order_b2b_consume.py)<br>[integration/kafka/kafka_subscribe_discovery/order_b2b.py](../../integration/kafka/kafka_subscribe_discovery/order_b2b.py)<br>[integration/OrderB2BMessageMapper.py](../../integration/OrderB2BMessageMapper.py)<br>[api/api_discovery/order_b2b_kafka_consume_debug.py](../../api/api_discovery/order_b2b_kafka_consume_debug.py) | 1 | ✅ 2 scenarios: 2 passed |
| §4 Kafka Publish — Notify shipping on dispatch | [logic/logic_discovery/shipping_notification.py](../../logic/logic_discovery/shipping_notification.py)<br>[integration/kafka/kafka_publish_discovery/order_shipping.py](../../integration/kafka/kafka_publish_discovery/order_shipping.py) | 1 | ✅ 3 scenarios: 3 passed |
| §5 Security | [security/declare_security.py](../../security/declare_security.py) | 0 | ✅ 3 scenarios: 3 passed |
| §6 Operations Dashboard — Order flow | [logic/logic_discovery/order_flow_dashboard.py](../../logic/logic_discovery/order_flow_dashboard.py)<br>[logic/logic_discovery/system/all_classes_stamping.py](../../logic/logic_discovery/system/all_classes_stamping.py)<br>[api/api_discovery/dashboard_services.py](../../api/api_discovery/dashboard_services.py) | 11 | ✅ 10 scenarios: 10 passed |

</details>



&nbsp;

### Rule coverage by tests

**18 of 19 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `Item.unit_price = copy of Product.unit_price` | §1 Business Logic — Check Credit | 27: Partner order is accepted and priced by the rules; Partner order over the credit limit is rejected; Order within the credit limit is accepted; +24 more |
| `Item: not logic_row.are_attributes_changed([Item.unit_price]) or logic_row.are_attributes_changed([Item.product_id])` | §1 Business Logic — Check Credit | ⚠ not seen in any scenario's log |
| `Item.amount = quantity * unit_price` | §1 Business Logic — Check Credit | 27: Partner order is accepted and priced by the rules; Partner order over the credit limit is rejected; Order within the credit limit is accepted; +24 more |
| `Order.amount_total = sum(Item.amount)` | §1 Business Logic — Check Credit | 27: Partner order is accepted and priced by the rules; Partner order over the credit limit is rejected; Order within the credit limit is accepted; +24 more |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None` | §1 Business Logic — Check Credit | 27: Partner order is accepted and priced by the rules; Partner order over the credit limit is rejected; Order within the credit limit is accepted; +24 more |
| `Customer: balance <= credit_limit` | §1 Business Logic — Check Credit | 4: Partner order over the credit limit is rejected; Order over the credit limit is rejected; Raising an item quantity over the credit limit is rejected; +1 more |
| `OrderB2bMessage.after_flush_row_event → _publish_order_b2b() [if logic_row.is_inserted() and bool(payload)]` | §3 Kafka Subscribe — Inbound orders from sales channel | 5: Order message for a known customer creates the order; Order message for an unknown customer is kept with its error (live Kafka only); A processed message is counted; +2 more |
| `DailyFlow.order_count = count(Order)` | §6 Operations Dashboard — Order flow | 27: Partner order is accepted and priced by the rules; Partner order over the credit limit is rejected; Order within the credit limit is accepted; +24 more |
| `DailyFlow.order_amount = sum(Order.amount_total)` | §6 Operations Dashboard — Order flow | 27: Partner order is accepted and priced by the rules; Partner order over the credit limit is rejected; Order within the credit limit is accepted; +24 more |
| `DailyFlow.message_received_count = count(OrderB2bMessage)` | §6 Operations Dashboard — Order flow | 5: Order message for a known customer creates the order; Order message for an unknown customer is kept with its error (live Kafka only); A processed message is counted; +2 more |
| `DailyFlow.message_processed_count = count(OrderB2bMessage) where is_processed == True` | §6 Operations Dashboard — Order flow | 5: Order message for a known customer creates the order; Order message for an unknown customer is kept with its error (live Kafka only); A processed message is counted; +2 more |
| `DailyFlow.message_rejected_count = count(OrderB2bMessage) where error_text is not None` | §6 Operations Dashboard — Order flow | 5: Order message for a known customer creates the order; Order message for an unknown customer is kept with its error (live Kafka only); A processed message is counted; +2 more |
| `DailyFlow.message_pending_count = (message_received_count or 0) - (message_processed_count or 0) - (message_rejected_count or 0)` | §6 Operations Dashboard — Order flow | 6: Partner order is accepted and priced by the rules; Order message for a known customer creates the order; Order message for an unknown customer is kept with its error (live Kafka only); +3 more |
| `DailyFlow.request_received_count = count(OrderB2bRequest)` | §6 Operations Dashboard — Order flow | 4: Partner order is accepted and priced by the rules; Partner order over the credit limit is rejected; Accepted and rejected requests are counted; +1 more |
| `DailyFlow.request_processed_count = count(OrderB2bRequest) where is_processed == True` | §6 Operations Dashboard — Order flow | 4: Partner order is accepted and priced by the rules; Partner order over the credit limit is rejected; Accepted and rejected requests are counted; +1 more |
| `DailyFlow.request_rejected_count = count(OrderB2bRequest) where error_text is not None` | §6 Operations Dashboard — Order flow | 4: Partner order is accepted and priced by the rules; Partner order over the credit limit is rejected; Accepted and rejected requests are counted; +1 more |
| `DailyFlow.request_pending_count = (request_received_count or 0) - (request_processed_count or 0) - (request_rejected_count or 0)` | §6 Operations Dashboard — Order flow | 4: Partner order is accepted and priced by the rules; Partner order over the credit limit is rejected; Accepted and rejected requests are counted; +1 more |
| `Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when date_shipped is not None]` | §4 Kafka Publish — Notify shipping on dispatch | 26: Partner order is accepted and priced by the rules; Order within the credit limit is accepted; Order exactly at the credit limit is accepted; +23 more |
| `all classes.early_row_event → handle_all()` | §6 Operations Dashboard — Order flow | n/a - cannot be matched to the engine's log |

</details>


_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**19 rules implement these requirements** (16 declarative, 3 Python events).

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


#### §1 Business Logic — Check Credit

Tests: ✅ 14 scenarios: 14 passed

```
Feature: Check Credit

  Scenario: Place an order
    Given a customer with a credit limit
    When an order is placed
    Then copy the price from the product
    And multiply by quantity to get the item amount
    And sum item amounts to get the order total
    And sum unpaid order totals to get the customer balance
    And reject if balance exceeds the credit limit
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Item.unit_price = copy of Product.unit_price` | copy | declarative |  | [check_credit.py](../../logic/logic_discovery/check_credit.py) |
| `Item: not logic_row.are_attributes_changed([Item.unit_price]) or logic_row.are_attributes_changed([Item.product_id])` | constraint | declarative | Error: Item unit_price comes from the Product: it cannot be changed directly | [check_credit.py](../../logic/logic_discovery/check_credit.py) |
| `Item.amount = quantity * unit_price` | formula | declarative |  | [check_credit.py](../../logic/logic_discovery/check_credit.py) |
| `Order.amount_total = sum(Item.amount)` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/check_credit.py) |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/check_credit.py) |
| `Customer: balance <= credit_limit` | constraint | declarative | Error: balance ({row.balance}) exceeds credit ({row.credit_limit}) | [check_credit.py](../../logic/logic_discovery/check_credit.py) |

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
4. `balance = sum(amount_total where date_shipped)`<br>
5. constraint: `Item`<br>
6. constraint: `Customer`

</td>
</tr></table>

</details>

#### §2 B2B API — Accept orders from external partners

Tests: ✅ 2 scenarios: 2 passed

```
Feature: B2B Order Integration

  Scenario: Accept order from external partner
    Given an inbound B2B order in partner format (message_formats/order_b2b.json)
    When the order is received via a Custom API endpoint named OrderB2B
    Then map Account to Customer by name
    And map Items.Name to Product by name
    And map Items.QuantityOrdered to Item.quantity
    And record each request, with its outcome, for the order flow dashboard
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `HTTP in: POST /api/OrderB2B/OrderB2B` | http | handler (Python) | API service OrderB2B: accepts orders from external partners (partner format), recording each request. | [order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) |

#### §3 Kafka Subscribe — Inbound orders from sales channel

Tests: ✅ 2 scenarios: 2 passed

```
Feature: Kafka Subscribe Order Integration

  Scenario: Accept inbound orders from sales channel
    Given an inbound order message in JSON format (message_formats/order_b2b.json)
    When the message is received from Kafka topic order_b2b
    Then map Account to Customer by name
    And map Items.Name to Product by name
    And map Items.QuantityOrdered to Item.quantity
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `OrderB2bMessage.after_flush_row_event → _publish_order_b2b() [if logic_row.is_inserted() and bool(payload)]` | after_flush_row_event | event (Python) | OrderB2bMessage event: publishes the raw blob to order_b2b_processed after Tx 1 commits, so Consumer 2 can parse it in a clean Tx 2 (2-message pattern). | [order_b2b_consume.py](../../logic/logic_discovery/order_b2b_consume.py) |
| `Kafka in: order_b2b` | kafka | handler (Python) | Kafka subscribe order_b2b (Consumer 1): saves the blob and commits; the bridge publishes to order_b2b_processed. | [order_b2b.py](../../integration/kafka/kafka_subscribe_discovery/order_b2b.py) |
| `Kafka in: order_b2b_processed` | kafka | handler (Python) | Kafka subscribe order_b2b_processed (Consumer 2): parses and persists the Order, marks the blob processed (Tx 2). | [order_b2b.py](../../integration/kafka/kafka_subscribe_discovery/order_b2b.py) |
| `OrderB2BMessageMapper.py` | module |  | Feature: Kafka Subscribe Order Integration | [OrderB2BMessageMapper.py](../../integration/OrderB2BMessageMapper.py) |
| `HTTP in: GET /consume_debug/order_b2b` | http | handler (Python) | EAI debug (development only, no authentication): sends the message in ?file= to the topic, live through Kafka or simulated | [order_b2b_kafka_consume_debug.py](../../api/api_discovery/order_b2b_kafka_consume_debug.py) |
| `HTTP in: POST /consume_debug/order_b2b/reset` | http | handler (Python) | EAI debug (development only, destructive): purges the messages in the pipeline's topics | [order_b2b_kafka_consume_debug.py](../../api/api_discovery/order_b2b_kafka_consume_debug.py) |

<details markdown>
<summary>Logic diagram: order_b2b_consume</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: order_b2b_consume](order_b2b_consume/logic_diagrams/logic_diagram_order_b2b_consume.svg)

</td>
<td width="35%">

**Rules**

1. `OrderB2bMessage` → `_publish_order_b2b` (after_flush) — OrderB2bMessage event: publishes the raw blob to order_b2b_processed after Tx 1 commits, so Consumer 2 can

</td>
</tr></table>

</details>

#### §4 Kafka Publish — Notify shipping on dispatch

Tests: ✅ 3 scenarios: 3 passed

```
Feature: Kafka Publish Shipping Notification

  Scenario: Notify shipping when an order is dispatched
    Given an Order exists
    When date_shipped is set
    Then publish to Kafka topic order_shipping
    And use message_formats/order_shipping.json as the message shape
    And use by-example publish rather than key-only publish
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when date_shipped is not None]` | after_flush_row_event | event (Python) | (no docstring) | [shipping_notification.py](../../logic/logic_discovery/shipping_notification.py) |
| `order_shipping.py` | module |  | Feature: Kafka Publish Shipping Notification | [order_shipping.py](../../integration/kafka/kafka_publish_discovery/order_shipping.py) |

<details markdown>
<summary>Logic diagram: shipping_notification</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: shipping_notification](shipping_notification/logic_diagrams/logic_diagram_shipping_notification.svg)

</td>
<td width="35%">

**Rules**

1. `Order` → `send_row_to_kafka` (after_flush)

</td>
</tr></table>

</details>

#### §5 Security

Tests: ✅ 3 scenarios: 3 passed

```
Feature: Row-Level Security
  Scenario: Sales role sees limited customers
    Given a user with the sales role
    When querying the Customer list
    Then only return customers where credit_limit >= 3000 or balance > 0
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Grant on Customer to role sales: credit_limit >= 3000 or balance > 0` | grant | declarative |  | [declare_security.py](../../security/declare_security.py) |

#### §6 Operations Dashboard — Order flow

Tests: ✅ 10 scenarios: 10 passed

```
Feature: Order Flow Dashboard

  Scenario: Show that orders are flowing
    Given orders arrive through the B2B API and the Kafka topic order_b2b
    When an operator opens the Admin App home page
    Then maintain daily totals of orders (count and total amount), and of order_b2b messages and B2B requests
         (received, processed, rejected, and not yet done)
    And chart the daily totals for the last 30 days, showing a day with no activity as zero
    And date each Order, message and request when it arrives
    And show current data each time the page is opened
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `DailyFlow.order_count = count(Order)` | count | declarative |  | [order_flow_dashboard.py](../../logic/logic_discovery/order_flow_dashboard.py) |
| `DailyFlow.order_amount = sum(Order.amount_total)` | sum | declarative |  | [order_flow_dashboard.py](../../logic/logic_discovery/order_flow_dashboard.py) |
| `DailyFlow.message_received_count = count(OrderB2bMessage)` | count | declarative |  | [order_flow_dashboard.py](../../logic/logic_discovery/order_flow_dashboard.py) |
| `DailyFlow.message_processed_count = count(OrderB2bMessage) where is_processed == True` | count | declarative |  | [order_flow_dashboard.py](../../logic/logic_discovery/order_flow_dashboard.py) |
| `DailyFlow.message_rejected_count = count(OrderB2bMessage) where error_text is not None` | count | declarative |  | [order_flow_dashboard.py](../../logic/logic_discovery/order_flow_dashboard.py) |
| `DailyFlow.message_pending_count = (message_received_count or 0) - (message_processed_count or 0) - (message_rejected_count or 0)` | formula | declarative |  | [order_flow_dashboard.py](../../logic/logic_discovery/order_flow_dashboard.py) |
| `DailyFlow.request_received_count = count(OrderB2bRequest)` | count | declarative |  | [order_flow_dashboard.py](../../logic/logic_discovery/order_flow_dashboard.py) |
| `DailyFlow.request_processed_count = count(OrderB2bRequest) where is_processed == True` | count | declarative |  | [order_flow_dashboard.py](../../logic/logic_discovery/order_flow_dashboard.py) |
| `DailyFlow.request_rejected_count = count(OrderB2bRequest) where error_text is not None` | count | declarative |  | [order_flow_dashboard.py](../../logic/logic_discovery/order_flow_dashboard.py) |
| `DailyFlow.request_pending_count = (request_received_count or 0) - (request_processed_count or 0) - (request_rejected_count or 0)` | formula | declarative |  | [order_flow_dashboard.py](../../logic/logic_discovery/order_flow_dashboard.py) |
| `all classes.early_row_event → handle_all()` | early_row_event_all_classes | event (Python) | Generic handler - executed for every row update across all classes. | [all_classes_stamping.py](../../logic/logic_discovery/system/all_classes_stamping.py) |
| `HTTP in: GET /dashboard` | http | handler (Python) | Dashboard: two rows of charts; relative src, so it works on any host. | [dashboard_services.py](../../api/api_discovery/dashboard_services.py) |
| `HTTP in: GET /chart_graphics/<path:path>` | http | handler (Python) | Dashboard chart: rendered on every request (never cached), so the page shows current data. | [dashboard_services.py](../../api/api_discovery/dashboard_services.py) |

<details markdown>
<summary>Logic diagram: order_flow_dashboard</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: order_flow_dashboard](order_flow_dashboard/logic_diagrams/logic_diagram_order_flow_dashboard.svg)

</td>
<td width="35%">

**Rules**

1. `message_pending_count = (message_received_count or 0) - (message_processed_count or 0) - (message_rejected_count or 0)`<br>
2. `request_pending_count = (request_received_count or 0) - (request_processed_count or 0) - (request_rejected_count or 0)`<br>
3. `order_amount = sum(amount_total)`<br>
4. `order_count = count(Order)`<br>
5. `message_received_count = count(OrderB2bMessage)`<br>
6. `message_processed_count = count(OrderB2bMessage where is_processed)`<br>
7. `message_rejected_count = count(OrderB2bMessage where error_text)`<br>
8. `request_received_count = count(OrderB2bRequest)`<br>
9. `request_processed_count = count(OrderB2bRequest where is_processed)`<br>
10. `request_rejected_count = count(OrderB2bRequest where error_text)`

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
<summary>Show the 14 derived columns and their rules</summary>

| Table | Column | Rule | Definition |
|---|---|---|---|
| Item | unit_price | copy | `Item.unit_price = copy of Product.unit_price` |
| Item | amount | formula | `Item.amount = quantity * unit_price` |
| Order | amount_total | sum | `Order.amount_total = sum(Item.amount)` |
| Customer | balance | sum | `Customer.balance = sum(Order.amount_total) where date_shipped is None` |
| DailyFlow | order_count | count | `DailyFlow.order_count = count(Order)` |
| DailyFlow | order_amount | sum | `DailyFlow.order_amount = sum(Order.amount_total)` |
| DailyFlow | message_received_count | count | `DailyFlow.message_received_count = count(OrderB2bMessage)` |
| DailyFlow | message_processed_count | count | `DailyFlow.message_processed_count = count(OrderB2bMessage) where is_processed == True` |
| DailyFlow | message_rejected_count | count | `DailyFlow.message_rejected_count = count(OrderB2bMessage) where error_text is not None` |
| DailyFlow | message_pending_count | formula | `DailyFlow.message_pending_count = (message_received_count or 0) - (message_processed_count or 0) - (message_rejected_count or 0)` |
| DailyFlow | request_received_count | count | `DailyFlow.request_received_count = count(OrderB2bRequest)` |
| DailyFlow | request_processed_count | count | `DailyFlow.request_processed_count = count(OrderB2bRequest) where is_processed == True` |
| DailyFlow | request_rejected_count | count | `DailyFlow.request_rejected_count = count(OrderB2bRequest) where error_text is not None` |
| DailyFlow | request_pending_count | formula | `DailyFlow.request_pending_count = (request_received_count or 0) - (request_processed_count or 0) - (request_rejected_count or 0)` |

</details>



&nbsp;

### Ontology and Lineage

The ontology describes this system's data for other tools, in the W3C standards OWL and SHACL: the classes, their subtypes and properties, every rule, and column-level lineage (which columns each value is computed from). It is generated from the models, rules and requirements, so it cannot drift from them. It describes; the rules engine enforces.


Open [basic_demo_eai.html](../ontology/basic_demo_eai.html) for the readable page. Files: [basic_demo_eai.shapes.ttl](../ontology/basic_demo_eai.shapes.ttl), [basic_demo_eai.ttl](../ontology/basic_demo_eai.ttl), [genai-logic.ttl](../ontology/genai-logic.ttl), [lineage.csv](../ontology/lineage.csv), [lineage.json](../ontology/lineage.json).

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
| sales | ✅ | — | — | — |


&nbsp;

### Row-level grants (Grant)

| Table | Role | Filter | Requirement |
|---|---|---|---|
| Customer | sales | `credit_limit >= 3000 or balance > 0` |  |


&nbsp;
&nbsp;

## Messages and APIs

How data enters and leaves beyond the standard API: Kafka topics in and out, custom HTTP endpoints — and whether any test touches each one.

**Kafka mode: live (localhost:9092).** The tests sent inbound messages through a real broker: `/consume_debug` published them to topic `order_b2b`, the server's consumers processed them, and the tests then checked the results. Outbound `order_shipping` messages are checked in the server log, not read back from the topic.

| Direction | Channel | Name | Tests mention it | Handler | Tables created | Message shape | Requirement |
|---|---|---|---|---|---|---|---|
| ➡ in | Kafka | `order_b2b` | ✅ live | `order_b2b()` - Kafka subscribe order_b2b (Consumer 1): saves the blob and commits; the bridge publishes to order_b2b_processed. | OrderB2bMessage | [order_b2b.json](../../integration/kafka/message_formats/order_b2b.json) | §3 Kafka Subscribe — Inbound orders from sales channel |
| ➡ in | Kafka | `order_b2b_processed` | ✅ live | `order_b2b_processed()` - Kafka subscribe order_b2b_processed (Consumer 2): parses and persists the Order, marks the blob processed (Tx 2). | Item, Order, OrderB2bMessage |  | §3 Kafka Subscribe — Inbound orders from sales channel |
| ⬅ out | Kafka | `order_b2b_processed` | ✅ live | OrderB2bMessage.after_flush_row_event → _publish_order_b2b() [if logic_row.is_inserted() and bool(payload)] - OrderB2bMessage event: publishes the raw blob to order_b2b_processed after Tx 1 commits, so Consumer 2 can parse it in a clean Tx 2 (2-message pattern). |  |  | §3 Kafka Subscribe — Inbound orders from sales channel |
| ⬅ out | Kafka | `order_shipping` | ⚠ message checked in the log, not on the topic | Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when date_shipped is not None] - (no docstring) |  | [order_shipping.json](../../integration/kafka/message_formats/order_shipping.json) | §4 Kafka Publish — Notify shipping on dispatch |
| ➡ in | HTTP | `GET /dashboard` | ✅ | `dashboard()` - Dashboard: two rows of charts; relative src, so it works on any host. |  |  | §6 Operations Dashboard — Order flow |
| ➡ in | HTTP | `GET /chart_graphics/<path:path>` | ⚠ no test mentions it | `chart_graphics()` - Dashboard chart: rendered on every request (never cached), so the page shows current data. |  |  | §6 Operations Dashboard — Order flow |
| ➡ in | HTTP | `GET /consume_debug/order_b2b` | ✅ | `register_consume_debug()` - EAI debug (development only, no authentication): sends the message in ?file= to the topic, live through Kafka or simulated |  |  | §3 Kafka Subscribe — Inbound orders from sales channel |
| ➡ in | HTTP | `POST /consume_debug/order_b2b/reset` | ⚠ no test mentions it | `register_queue_reset()` - EAI debug (development only, destructive): purges the messages in the pipeline's topics |  |  | §3 Kafka Subscribe — Inbound orders from sales channel |
| ➡ in | HTTP | `POST /api/OrderB2B/OrderB2B` | ✅ | `OrderB2B()` - API service OrderB2B: accepts orders from external partners (partner format), recording each request. |  |  | §2 B2B API — Accept orders from external partners |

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

<details markdown>
<summary>Message shape: order_shipping</summary>

```json
{
  "order_id": 1,
  "order_date": "2026-04-06",
  "customer_name": "Alfreds Futterkiste",
  "total": 100.00,
  "items": [
    { "quantity": 2, "product_name": "Chai", "unit_price": 25.00 }
  ]
}
```
</details>


&nbsp;
&nbsp;

## Tests and Results

**✅ 34 scenarios: 34 passed, 0 failed; took 7.2 s** (from the last run, `logs/behave.log`).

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
- Check Credit
- B2B Order Integration
- Kafka Subscribe Order Integration
- Kafka Publish Shipping Notification
- Row-Level Security
- Order Flow Dashboard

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
<summary>Show the 34 scenarios, each with the rules it ran and its logic log</summary>


&nbsp;
&nbsp;

### Feature: B2B Order Integration  

&nbsp;
&nbsp;

#### Scenario: Partner order is accepted and priced by the rules ✅ (0.05 s)
&emsp;  Scenario: Partner order is accepted and priced by the rules  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    When a partner posts an order with 2 Widget and 1 Gadget  
&emsp;&emsp;    Then the partner order is accepted  
&emsp;&emsp;    And the customer balance is 330  
&emsp;&emsp;    And the partner request is recorded as processed  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Partner order is accepted and priced by the rules
```
  DailyFlow  
    1. Derive DailyFlow.request_processed_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_processed_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    2. Derive DailyFlow.request_pending_count as Formula (2): Rule.formula(derive=models.DailyFlow.request_pend [...]  
    3. Derive DailyFlow.request_rejected_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_rejected_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    4. Derive DailyFlow.request_received_count as Count(OrderB2bRequest Where  - None, insert_parent)  
    5. Derive DailyFlow.message_pending_count as Formula (1): Rule.formula(derive=models.DailyFlow.message_pend [...]  
    6. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    7. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Customer  
    8. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    11. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    12. Derive Order.amount_total as Sum(Item.amount Where  - None)  
```
**Logic Log** in Scenario: Partner order is accepted and priced by the rules (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c8acb90, at=09:23:30.553, request=POST /api/OrderB2B/OrderB2B) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,553 - logic_logger - INFO
..OrderB2bRequest[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1798824210524", "Notes": "partner order 1798824210552", "Items": [{"Name": "Widget", "QuantityOrdered": 2}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10c7a3150  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,554 - logic_logger - INFO
..OrderB2bRequest[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2027-01-01 09:23:30.554050, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824210524", "Notes": "partner order 1798824210552", "Items": [{"Name": "Widget", "QuantityOrdered": 2}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10c7a3150  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,554 - logic_logger - INFO
..OrderB2bRequest[None] {Insert Parent: daily_flow} id: None, CreatedOn: 2027-01-01 09:23:30.554050, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824210524", "Notes": "partner order 1798824210552", "Items": [{"Name": "Widget", "QuantityOrdered": 2}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10c7a3150  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,554 - logic_logger - INFO
....DailyFlow[2027-01-01] {Insert - Insert Parent from OrderB2bRequest} day:  [None-->] 2027-01-01, order_count: None, order_amount: None, message_received_count: None, message_processed_count: None, message_rejected_count: None, message_pending_count: None, request_received_count: None, request_processed_count: None, request_rejected_count: None, request_pending_count: None  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,554 - logic_logger - INFO
....DailyFlow[2027-01-01] {server_defaults: order_count order_amount message_received_count message_processed_count message_rejected_count message_pending_count request_received_count request_processed_count request_rejected_count request_pending_count } day:  [None-->] 2027-01-01, order_count:  [None-->] 0, order_amount:  [None-->] 0, message_received_count:  [None-->] 0, message_processed_count:  [None-->] 0, message_rejected_count:  [None-->] 0, message_pending_count:  [None-->] 0, request_received_count:  [None-->] 0, request_processed_count:  [None-->] 0, request_rejected_count:  [None-->] 0, request_pending_count:  [None-->] 0  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,554 - logic_logger - INFO
....DailyFlow[2027-01-01] {server aggregate_defaults: order_count order_amount message_received_count message_processed_count message_rejected_count request_received_count request_processed_count request_rejected_count } day:  [None-->] 2027-01-01, order_count:  [None-->] 0, order_amount:  [None-->] 0, message_received_count:  [None-->] 0, message_processed_count:  [None-->] 0, message_rejected_count:  [None-->] 0, message_pending_count:  [None-->] 0, request_received_count:  [None-->] 0, request_processed_count:  [None-->] 0, request_rejected_count:  [None-->] 0, request_pending_count:  [None-->] 0  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,555 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: request_received_count} day: 2027-01-01, order_count: 0, order_amount: 0, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count:  [0-->] 1, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,555 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 0, order_amount: 0, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count:  [0-->] 1, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,555 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula request_pending_count} day: 2027-01-01, order_count: 0, order_amount: 0, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count:  [0-->] 1, request_processed_count: 0, request_rejected_count: 0, request_pending_count:  [0-->] 1  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,555 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8acb90, at=09:23:30.555, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:30,555 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8acb90, at=09:23:30.556, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:30,556 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c8acb90, at=09:23:30.560, request=POST /api/OrderB2B/OrderB2B) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,560 - logic_logger - INFO
..Product[1] {Update - client} id: 1, name: Gadget, count_suppliers: 0, unit_price: 150.0000000000  row: 0x10ca04130  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,561 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: partner order 1798824210552, customer_id: 142, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10c841eb0  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,561 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: partner order 1798824210552, customer_id: 142, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10c841eb0  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,561 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: partner order 1798824210552, customer_id: 142, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10c841eb0  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,561 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [0-->] 1, order_amount: 0.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 1, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 1  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,561 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [0-->] 1, order_amount: 0.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 1, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 1  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,561 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [0-->] 1, order_amount: 0.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 1, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 1  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,561 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10c7f6e50  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,561 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10c7f6e50  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,562 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10c7f6e50  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,562 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: partner order 1798824210552, customer_id: 142, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0-->] 180.0000000000, CreatedOnDay: 2027-01-01  row: 0x10c841eb0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,562 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 1, order_amount:  [0.00-->] 180.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 1, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 1  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,562 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 1, order_amount:  [0.00-->] 180.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 1, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 1  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,562 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 1, order_amount:  [0.00-->] 180.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 1, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 1  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,562 - logic_logger - INFO
......Customer[142] {Update - Adjusting customer: balance} id: 142, name: Test Customer 1798824210524, balance:  [0E-10-->] 180.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10c5d6250  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,562 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: None  row: 0x10c7f7250  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,562 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: 150.0000000000  row: 0x10c7f7250  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,562 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: None, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000  row: 0x10c7f7250  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,562 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: partner order 1798824210552, customer_id: 142, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [180.0000000000-->] 330.0000000000, CreatedOnDay: 2027-01-01  row: 0x10c841eb0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,562 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 1, order_amount:  [180.0000000000-->] 330.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 1, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 1  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,562 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 1, order_amount:  [180.0000000000-->] 330.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 1, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 1  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,562 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 1, order_amount:  [180.0000000000-->] 330.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 1, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 1  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,562 - logic_logger - INFO
......Customer[142] {Update - Adjusting customer: balance} id: 142, name: Test Customer 1798824210524, balance:  [180.0000000000-->] 330.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10c5d6250  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,562 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8acb90, at=09:23:30.563, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:30,563 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8acb90, at=09:23:30.564, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:30,564 - logic_logger - INFO
..Order[230] {AfterFlush Event} id: 230, notes: partner order 1798824210552, customer_id: 142, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 330.0000000000, CreatedOnDay: 2027-01-01  row: 0x10c841eb0  session: 0x10c8acb90  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,564 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c8acb90, at=09:23:30.565, request=POST /api/OrderB2B/OrderB2B) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,565 - logic_logger - INFO
..OrderB2bRequest[85] {Update - client} id: 85, CreatedOn: 2027-01-01 09:23:30.554050, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824210524", "Notes": "partner order 1798824210552", "Items": [{"Name": "Widget", "QuantityOrdered": 2}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10c7a3150  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,565 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: request_processed_count} day: 2027-01-01, order_count: 1, order_amount: 330.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 1, request_processed_count:  [0-->] 1, request_rejected_count: 0, request_pending_count: 1  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,565 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 1, order_amount: 330.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 1, request_processed_count:  [0-->] 1, request_rejected_count: 0, request_pending_count: 1  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,565 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula request_pending_count} day: 2027-01-01, order_count: 1, order_amount: 330.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 1, request_processed_count:  [0-->] 1, request_rejected_count: 0, request_pending_count:  [1-->] 0  row: 0x10c8703c0  session: 0x10c8acb90  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,565 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8acb90, at=09:23:30.566, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:30,566 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8acb90, at=09:23:30.566, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:30,566 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Partner order over the credit limit is rejected ✅ (0.02 s)
&emsp;  Scenario: Partner order over the credit limit is rejected  
&emsp;&emsp;    Given a new customer with credit limit 100  
&emsp;&emsp;    When a partner posts an order with 1 Thingamajig  
&emsp;&emsp;    Then the partner order is rejected with "exceeds credit"  
&emsp;&emsp;    And the customer balance is 0  
&emsp;&emsp;    And the partner request is recorded with its error  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Partner order over the credit limit is rejected
```
  DailyFlow  
    1. Derive DailyFlow.request_received_count as Count(OrderB2bRequest Where  - None, insert_parent)  
    2. Derive DailyFlow.request_processed_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_processed_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    3. Derive DailyFlow.request_pending_count as Formula (2): Rule.formula(derive=models.DailyFlow.request_pend [...]  
    4. Derive DailyFlow.request_rejected_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_rejected_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    5. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    6. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Customer  
    7. Constraint Customer.credit_limit_check  
    8. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    11. Derive Order.amount_total as Sum(Item.amount Where  - None)  
```
**Logic Log** in Scenario: Partner order over the credit limit is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c867020, at=09:23:30.582, request=POST /api/OrderB2B/OrderB2B) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,582 - logic_logger - INFO
..OrderB2bRequest[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1798824210577", "Notes": "partner order 1798824210581", "Items": [{"Name": "Thingamajig", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10c7a2950  session: 0x10c867020  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,582 - logic_logger - INFO
..OrderB2bRequest[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2027-01-01 09:23:30.582562, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824210577", "Notes": "partner order 1798824210581", "Items": [{"Name": "Thingamajig", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10c7a2950  session: 0x10c867020  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,582 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: request_received_count} day: 2027-01-01, order_count: 1, order_amount: 330.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count:  [1-->] 2, request_processed_count: 1, request_rejected_count: 0, request_pending_count: 0  row: 0x10c5c7ee0  session: 0x10c867020  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,582 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 1, order_amount: 330.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count:  [1-->] 2, request_processed_count: 1, request_rejected_count: 0, request_pending_count: 0  row: 0x10c5c7ee0  session: 0x10c867020  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,583 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula request_pending_count} day: 2027-01-01, order_count: 1, order_amount: 330.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count:  [1-->] 2, request_processed_count: 1, request_rejected_count: 0, request_pending_count:  [0-->] 1  row: 0x10c5c7ee0  session: 0x10c867020  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,583 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867020, at=09:23:30.583, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:30,583 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867020, at=09:23:30.583, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:30,583 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867020, at=09:23:30.586, request=POST /api/OrderB2B/OrderB2B) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,586 - logic_logger - INFO
..Product[3] {Update - client} id: 3, name: Thingamajig, count_suppliers: 0, unit_price: 5075.0000000000  row: 0x10ca05470  session: 0x10c867020  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,586 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: partner order 1798824210581, customer_id: 143, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10c843bf0  session: 0x10c867020  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,586 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: partner order 1798824210581, customer_id: 143, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10c843bf0  session: 0x10c867020  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,586 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: partner order 1798824210581, customer_id: 143, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10c843bf0  session: 0x10c867020  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,586 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [1-->] 2, order_amount: 330.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 0, request_pending_count: 1  row: 0x10c5c7ee0  session: 0x10c867020  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,586 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [1-->] 2, order_amount: 330.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 0, request_pending_count: 1  row: 0x10c5c7ee0  session: 0x10c867020  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,586 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [1-->] 2, order_amount: 330.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 0, request_pending_count: 1  row: 0x10c5c7ee0  session: 0x10c867020  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,586 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: None  row: 0x10c850d50  session: 0x10c867020  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,586 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: 5075.0000000000  row: 0x10c850d50  session: 0x10c867020  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,586 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: None, quantity: 1, amount: 5075.0000000000, unit_price: 5075.0000000000  row: 0x10c850d50  session: 0x10c867020  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,586 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: partner order 1798824210581, customer_id: 143, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0-->] 5075.0000000000, CreatedOnDay: 2027-01-01  row: 0x10c843bf0  session: 0x10c867020  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,587 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 2, order_amount:  [330.00-->] 5405.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 0, request_pending_count: 1  row: 0x10c5c7ee0  session: 0x10c867020  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,587 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 2, order_amount:  [330.00-->] 5405.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 0, request_pending_count: 1  row: 0x10c5c7ee0  session: 0x10c867020  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,587 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 2, order_amount:  [330.00-->] 5405.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 0, request_pending_count: 1  row: 0x10c5c7ee0  session: 0x10c867020  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,587 - logic_logger - INFO
......Customer[143] {Update - Adjusting customer: balance} id: 143, name: Test Customer 1798824210577, balance:  [0E-10-->] 5075.0000000000, credit_limit: 100.0000000000, email: None, email_opt_out: None  row: 0x10c7bfdd0  session: 0x10c867020  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,587 - logic_logger - INFO
......Customer[143] {Constraint Failure (Customer.credit_limit_check): balance (5075.0000000000) exceeds credit (100.0000000000)} id: 143, name: Test Customer 1798824210577, balance:  [0E-10-->] 5075.0000000000, credit_limit: 100.0000000000, email: None, email_opt_out: None  row: 0x10c7bfdd0  session: 0x10c867020  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,587 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Check Credit  

&nbsp;
&nbsp;

#### Scenario: Order within the credit limit is accepted ✅ (0.03 s)
&emsp;  Scenario: Order within the credit limit is accepted  
&emsp;&emsp;    Given a new customer with credit limit 1000  
&emsp;&emsp;    When an order is created with 2 Widget and 1 Gadget  
&emsp;&emsp;    Then the item unit prices are copied from the products  
&emsp;&emsp;    And the order total is 330  
&emsp;&emsp;    And the customer balance is 330  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order within the credit limit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order within the credit limit is accepted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c866250, at=09:23:30.607, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,607 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824210605, customer_id: 144, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10c843bf0  session: 0x10c866250  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,607 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824210605, customer_id: 144, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10c843bf0  session: 0x10c866250  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,607 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824210605, customer_id: 144, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10c843bf0  session: 0x10c866250  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,607 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [1-->] 2, order_amount: 330.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872c50  session: 0x10c866250  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,607 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [1-->] 2, order_amount: 330.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872c50  session: 0x10c866250  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,607 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [1-->] 2, order_amount: 330.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872c50  session: 0x10c866250  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,608 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c866250, at=09:23:30.608, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,608 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c866250, at=09:23:30.608, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,608 - logic_logger - INFO
..Order[231] {AfterFlush Event} id: 231, notes: test order 1798824210605, customer_id: 144, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10c843bf0  session: 0x10c866250  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,608 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c866be0, at=09:23:30.614, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,615 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 231, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10cb3bdd0  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,615 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 231, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10cb3bdd0  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,615 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 231, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10cb3bdd0  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,615 - logic_logger - INFO
....Order[231] {Update - Adjusting order: amount_total} id: 231, notes: test order 1798824210605, customer_id: 144, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3e330  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,615 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 2, order_amount:  [330.00-->] 510.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872c50  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,616 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 2, order_amount:  [330.00-->] 510.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872c50  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,616 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 2, order_amount:  [330.00-->] 510.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872c50  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,616 - logic_logger - INFO
......Customer[144] {Update - Adjusting customer: balance} id: 144, name: Test Customer 1798824210602, balance:  [0E-10-->] 180.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca00b50  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,616 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c866be0, at=09:23:30.617, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,617 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c866be0, at=09:23:30.618, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,618 - logic_logger - INFO
....Order[231] {AfterFlush Event} id: 231, notes: test order 1798824210605, customer_id: 144, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3e330  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,618 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867130, at=09:23:30.621, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,621 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 231, product_id: 1, quantity: 1, amount: None, unit_price: None  row: 0x10c826ed0  session: 0x10c867130  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,621 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 231, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000  row: 0x10c826ed0  session: 0x10c867130  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,622 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 231, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000  row: 0x10c826ed0  session: 0x10c867130  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,622 - logic_logger - INFO
....Order[231] {Update - Adjusting order: amount_total} id: 231, notes: test order 1798824210605, customer_id: 144, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [180.0000000000-->] 330.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3e840  session: 0x10c867130  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,622 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 2, order_amount:  [510.00-->] 660.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c870520  session: 0x10c867130  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,622 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 2, order_amount:  [510.00-->] 660.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c870520  session: 0x10c867130  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,622 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 2, order_amount:  [510.00-->] 660.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c870520  session: 0x10c867130  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,622 - logic_logger - INFO
......Customer[144] {Update - Adjusting customer: balance} id: 144, name: Test Customer 1798824210602, balance:  [180.0000000000-->] 330.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cb4d7d0  session: 0x10c867130  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,622 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867130, at=09:23:30.623, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,623 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867130, at=09:23:30.623, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,623 - logic_logger - INFO
....Order[231] {AfterFlush Event} id: 231, notes: test order 1798824210605, customer_id: 144, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [180.0000000000-->] 330.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3e840  session: 0x10c867130  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,623 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order exactly at the credit limit is accepted ✅ (0.02 s)
&emsp;  Scenario: Order exactly at the credit limit is accepted  
&emsp;&emsp;    Given a new customer with credit limit 300  
&emsp;&emsp;    When an order is created with 2 Gadget  
&emsp;&emsp;    Then the order is accepted  
&emsp;&emsp;    And the customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order exactly at the credit limit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order exactly at the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c867240, at=09:23:30.641, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,641 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824210640, customer_id: 145, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cb3e960  session: 0x10c867240  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,641 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824210640, customer_id: 145, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cb3e960  session: 0x10c867240  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,641 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824210640, customer_id: 145, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cb3e960  session: 0x10c867240  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,642 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [2-->] 3, order_amount: 660.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872fc0  session: 0x10c867240  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,642 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [2-->] 3, order_amount: 660.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872fc0  session: 0x10c867240  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,642 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [2-->] 3, order_amount: 660.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872fc0  session: 0x10c867240  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,642 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867240, at=09:23:30.642, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,642 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867240, at=09:23:30.643, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,643 - logic_logger - INFO
..Order[232] {AfterFlush Event} id: 232, notes: test order 1798824210640, customer_id: 145, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cb3e960  session: 0x10c867240  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,643 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867460, at=09:23:30.645, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,646 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 232, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca01750  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,646 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 232, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca01750  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,646 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 232, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca01750  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,646 - logic_logger - INFO
....Order[232] {Update - Adjusting order: amount_total} id: 232, notes: test order 1798824210640, customer_id: 145, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ecc0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,646 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 3, order_amount:  [660.00-->] 960.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872ba0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,646 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 3, order_amount:  [660.00-->] 960.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872ba0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,646 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 3, order_amount:  [660.00-->] 960.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872ba0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,646 - logic_logger - INFO
......Customer[145] {Update - Adjusting customer: balance} id: 145, name: Test Customer 1798824210637, balance:  [0E-10-->] 300.0000000000, credit_limit: 300.0000000000, email: None, email_opt_out: None  row: 0x10cb929d0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,647 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867460, at=09:23:30.647, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,647 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867460, at=09:23:30.647, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,647 - logic_logger - INFO
....Order[232] {AfterFlush Event} id: 232, notes: test order 1798824210640, customer_id: 145, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ecc0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,647 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order over the credit limit is rejected ✅ (0.01 s)
&emsp;  Scenario: Order over the credit limit is rejected  
&emsp;&emsp;    Given a new customer with credit limit 100  
&emsp;&emsp;    When an order is created with 2 Gadget  
&emsp;&emsp;    Then the order is rejected with "exceeds credit"  
&emsp;&emsp;    And the customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order over the credit limit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
    2. Constraint Customer.credit_limit_check  
  DailyFlow  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    4. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order over the credit limit is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c867460, at=09:23:30.656, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,657 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824210655, customer_id: 146, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cb3ef00  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,657 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824210655, customer_id: 146, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cb3ef00  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,657 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824210655, customer_id: 146, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cb3ef00  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,657 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [3-->] 4, order_amount: 960.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c870520  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,657 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [3-->] 4, order_amount: 960.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c870520  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,657 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [3-->] 4, order_amount: 960.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c870520  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,657 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867460, at=09:23:30.657, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,657 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867460, at=09:23:30.658, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,658 - logic_logger - INFO
..Order[233] {AfterFlush Event} id: 233, notes: test order 1798824210655, customer_id: 146, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cb3ef00  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,658 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c8669c0, at=09:23:30.660, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,660 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 233, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca3c450  session: 0x10c8669c0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,660 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 233, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca3c450  session: 0x10c8669c0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,661 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 233, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca3c450  session: 0x10c8669c0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,661 - logic_logger - INFO
....Order[233] {Update - Adjusting order: amount_total} id: 233, notes: test order 1798824210655, customer_id: 146, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ec30  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,661 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 4, order_amount:  [960.00-->] 1260.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872fc0  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,661 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 4, order_amount:  [960.00-->] 1260.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872fc0  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,661 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 4, order_amount:  [960.00-->] 1260.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872fc0  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,661 - logic_logger - INFO
......Customer[146] {Update - Adjusting customer: balance} id: 146, name: Test Customer 1798824210652, balance:  [0E-10-->] 300.0000000000, credit_limit: 100.0000000000, email: None, email_opt_out: None  row: 0x10cb4eed0  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,661 - logic_logger - INFO
......Customer[146] {Constraint Failure (Customer.credit_limit_check): balance (300.0000000000) exceeds credit (100.0000000000)} id: 146, name: Test Customer 1798824210652, balance:  [0E-10-->] 300.0000000000, credit_limit: 100.0000000000, email: None, email_opt_out: None  row: 0x10cb4eed0  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,661 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Raising an item quantity over the credit limit is rejected ✅ (0.02 s)
&emsp;  Scenario: Raising an item quantity over the credit limit is rejected  
&emsp;&emsp;    Given a new customer with credit limit 500  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    When the item quantity is changed to 10  
&emsp;&emsp;    Then the change is rejected with "exceeds credit"  
&emsp;&emsp;    And the customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Raising an item quantity over the credit limit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
    2. Constraint Customer.credit_limit_check  
  DailyFlow  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    4. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Raising an item quantity over the credit limit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c867ce0, at=09:23:30.671, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,671 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824210670, customer_id: 147, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba4a70  session: 0x10c867ce0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,671 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824210670, customer_id: 147, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba4a70  session: 0x10c867ce0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,671 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824210670, customer_id: 147, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba4a70  session: 0x10c867ce0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,671 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [4-->] 5, order_amount: 960.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873070  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,671 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [4-->] 5, order_amount: 960.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873070  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,672 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [4-->] 5, order_amount: 960.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873070  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,672 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867ce0, at=09:23:30.672, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,672 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867ce0, at=09:23:30.672, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,672 - logic_logger - INFO
..Order[234] {AfterFlush Event} id: 234, notes: test order 1798824210670, customer_id: 147, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba4a70  session: 0x10c867ce0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,672 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867df0, at=09:23:30.675, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,675 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 234, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca3d250  session: 0x10c867df0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,675 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 234, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca3d250  session: 0x10c867df0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,675 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 234, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca3d250  session: 0x10c867df0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,675 - logic_logger - INFO
....Order[234] {Update - Adjusting order: amount_total} id: 234, notes: test order 1798824210670, customer_id: 147, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba4d40  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,675 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 5, order_amount:  [960.00-->] 1260.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8738b0  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,675 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 5, order_amount:  [960.00-->] 1260.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8738b0  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,675 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 5, order_amount:  [960.00-->] 1260.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8738b0  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,675 - logic_logger - INFO
......Customer[147] {Update - Adjusting customer: balance} id: 147, name: Test Customer 1798824210667, balance:  [0E-10-->] 300.0000000000, credit_limit: 500.0000000000, email: None, email_opt_out: None  row: 0x10cbbdc50  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,676 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867df0, at=09:23:30.676, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,676 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867df0, at=09:23:30.676, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,676 - logic_logger - INFO
....Order[234] {AfterFlush Event} id: 234, notes: test order 1798824210670, customer_id: 147, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba4d40  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,677 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867f00, at=09:23:30.680, user=admin, request=PATCH /api/Item/316) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,680 - logic_logger - INFO
..Item[316] {Update - client} id: 316, order_id: 234, product_id: 1, quantity:  [2-->] 10, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cb91450  session: 0x10c867f00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,680 - logic_logger - INFO
..Item[316] {Formula amount} id: 316, order_id: 234, product_id: 1, quantity:  [2-->] 10, amount:  [300.0000000000-->] 1500.0000000000, unit_price: 150.0000000000  row: 0x10cb91450  session: 0x10c867f00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,680 - logic_logger - INFO
....Order[234] {Update - Adjusting order: amount_total} id: 234, notes: test order 1798824210670, customer_id: 147, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [300.0000000000-->] 1500.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba4ef0  session: 0x10c867f00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,681 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 5, order_amount:  [1260.00-->] 2460.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873800  session: 0x10c867f00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,681 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 5, order_amount:  [1260.00-->] 2460.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873800  session: 0x10c867f00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,681 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 5, order_amount:  [1260.00-->] 2460.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873800  session: 0x10c867f00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,681 - logic_logger - INFO
......Customer[147] {Update - Adjusting customer: balance} id: 147, name: Test Customer 1798824210667, balance:  [300.0000000000-->] 1500.0000000000, credit_limit: 500.0000000000, email: None, email_opt_out: None  row: 0x10cbbf7d0  session: 0x10c867f00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,681 - logic_logger - INFO
......Customer[147] {Constraint Failure (Customer.credit_limit_check): balance (1500.0000000000) exceeds credit (500.0000000000)} id: 147, name: Test Customer 1798824210667, balance:  [300.0000000000-->] 1500.0000000000, credit_limit: 500.0000000000, email: None, email_opt_out: None  row: 0x10cbbf7d0  session: 0x10c867f00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,681 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing an item quantity adjusts the totals ✅ (0.02 s)
&emsp;  Scenario: Changing an item quantity adjusts the totals  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    When the item quantity is changed to 5  
&emsp;&emsp;    Then the item amount is 750  
&emsp;&emsp;    And the order total is 750  
&emsp;&emsp;    And the customer balance is 750  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing an item quantity adjusts the totals
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Changing an item quantity adjusts the totals (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c8678a0, at=09:23:30.690, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,690 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824210689, customer_id: 148, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba5370  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,690 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824210689, customer_id: 148, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba5370  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,690 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824210689, customer_id: 148, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba5370  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,690 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [5-->] 6, order_amount: 1260.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873d80  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,691 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [5-->] 6, order_amount: 1260.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873d80  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,691 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [5-->] 6, order_amount: 1260.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873d80  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,691 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8678a0, at=09:23:30.691, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,691 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8678a0, at=09:23:30.691, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,691 - logic_logger - INFO
..Order[235] {AfterFlush Event} id: 235, notes: test order 1798824210689, customer_id: 148, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba5370  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,691 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867df0, at=09:23:30.694, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,694 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 235, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cbbf450  session: 0x10c867df0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,694 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 235, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cbbf450  session: 0x10c867df0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,694 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 235, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cbbf450  session: 0x10c867df0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,695 - logic_logger - INFO
....Order[235] {Update - Adjusting order: amount_total} id: 235, notes: test order 1798824210689, customer_id: 148, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ec30  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,695 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 6, order_amount:  [1260.00-->] 1560.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,695 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 6, order_amount:  [1260.00-->] 1560.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,695 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 6, order_amount:  [1260.00-->] 1560.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,695 - logic_logger - INFO
......Customer[148] {Update - Adjusting customer: balance} id: 148, name: Test Customer 1798824210686, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbbce50  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,695 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867df0, at=09:23:30.695, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,695 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867df0, at=09:23:30.696, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,696 - logic_logger - INFO
....Order[235] {AfterFlush Event} id: 235, notes: test order 1798824210689, customer_id: 148, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ec30  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,696 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867ce0, at=09:23:30.699, user=admin, request=PATCH /api/Item/317) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,699 - logic_logger - INFO
..Item[317] {Update - client} id: 317, order_id: 235, product_id: 1, quantity:  [2-->] 5, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cbbf7d0  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,699 - logic_logger - INFO
..Item[317] {Formula amount} id: 317, order_id: 235, product_id: 1, quantity:  [2-->] 5, amount:  [300.0000000000-->] 750.0000000000, unit_price: 150.0000000000  row: 0x10cbbf7d0  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,699 - logic_logger - INFO
....Order[235] {Update - Adjusting order: amount_total} id: 235, notes: test order 1798824210689, customer_id: 148, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [300.0000000000-->] 750.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ef00  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,699 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 6, order_amount:  [1560.00-->] 2010.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873ac0  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,700 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 6, order_amount:  [1560.00-->] 2010.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873ac0  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,700 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 6, order_amount:  [1560.00-->] 2010.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873ac0  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,700 - logic_logger - INFO
......Customer[148] {Update - Adjusting customer: balance} id: 148, name: Test Customer 1798824210686, balance:  [300.0000000000-->] 750.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cb3bf50  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,700 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867ce0, at=09:23:30.700, user=admin, request=PATCH /api/Item/317)   										 - 2027-01-01 09:23:30,700 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867ce0, at=09:23:30.701, user=admin, request=PATCH /api/Item/317)   										 - 2027-01-01 09:23:30,701 - logic_logger - INFO
....Order[235] {AfterFlush Event} id: 235, notes: test order 1798824210689, customer_id: 148, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [300.0000000000-->] 750.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ef00  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,701 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing an item's product re-copies the price ✅ (0.02 s)
&emsp;  Scenario: Changing an item's product re-copies the price  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    When the item's product is changed to Widget  
&emsp;&emsp;    Then the item unit price is 90  
&emsp;&emsp;    And the item amount is 180  
&emsp;&emsp;    And the order total is 180  
&emsp;&emsp;    And the customer balance is 180  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: An item's unit price cannot be set directly ✅ (0.02 s)
&emsp;  Scenario: An item's unit price cannot be set directly  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    When the item unit price is set to 1  
&emsp;&emsp;    Then the change is rejected with "comes from the Product"  
&emsp;&emsp;    And the item unit price is 150  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: Adding an item adjusts the totals ✅ (0.02 s)
&emsp;  Scenario: Adding an item adjusts the totals  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    When an item with 1 Doodad is added  
&emsp;&emsp;    Then the order total is 410  
&emsp;&emsp;    And the customer balance is 410  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Adding an item adjusts the totals
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Adding an item adjusts the totals (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c867df0, at=09:23:30.755, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,755 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824210754, customer_id: 151, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba5010  session: 0x10c867df0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,755 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824210754, customer_id: 151, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba5010  session: 0x10c867df0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,755 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824210754, customer_id: 151, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba5010  session: 0x10c867df0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,755 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [8-->] 9, order_amount: 2490.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873070  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,755 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [8-->] 9, order_amount: 2490.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873070  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,755 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [8-->] 9, order_amount: 2490.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873070  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,755 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867df0, at=09:23:30.755, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,756 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867df0, at=09:23:30.756, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,756 - logic_logger - INFO
..Order[238] {AfterFlush Event} id: 238, notes: test order 1798824210754, customer_id: 151, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba5010  session: 0x10c867df0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,756 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867350, at=09:23:30.758, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,758 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 238, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca00d50  session: 0x10c867350  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,758 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 238, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca00d50  session: 0x10c867350  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,759 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 238, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca00d50  session: 0x10c867350  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,759 - logic_logger - INFO
....Order[238] {Update - Adjusting order: amount_total} id: 238, notes: test order 1798824210754, customer_id: 151, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba50a0  session: 0x10c867350  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,759 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 9, order_amount:  [2490.00-->] 2790.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c867350  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,759 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 9, order_amount:  [2490.00-->] 2790.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c867350  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,759 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 9, order_amount:  [2490.00-->] 2790.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c867350  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,759 - logic_logger - INFO
......Customer[151] {Update - Adjusting customer: balance} id: 151, name: Test Customer 1798824210751, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cb93cd0  session: 0x10c867350  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,759 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867350, at=09:23:30.760, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,760 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867350, at=09:23:30.760, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,760 - logic_logger - INFO
....Order[238] {AfterFlush Event} id: 238, notes: test order 1798824210754, customer_id: 151, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba50a0  session: 0x10c867350  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,760 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd05a0, at=09:23:30.763, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,763 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 238, product_id: 4, quantity: 1, amount: None, unit_price: None  row: 0x10ca02e50  session: 0x10cbd05a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,763 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 238, product_id: 4, quantity: 1, amount: None, unit_price: 110.0000000000  row: 0x10ca02e50  session: 0x10cbd05a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,764 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 238, product_id: 4, quantity: 1, amount: 110.0000000000, unit_price: 110.0000000000  row: 0x10ca02e50  session: 0x10cbd05a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,764 - logic_logger - INFO
....Order[238] {Update - Adjusting order: amount_total} id: 238, notes: test order 1798824210754, customer_id: 151, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [300.0000000000-->] 410.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba52e0  session: 0x10cbd05a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,764 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 9, order_amount:  [2790.00-->] 2900.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10cbd05a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,764 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 9, order_amount:  [2790.00-->] 2900.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10cbd05a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,764 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 9, order_amount:  [2790.00-->] 2900.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10cbd05a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,764 - logic_logger - INFO
......Customer[151] {Update - Adjusting customer: balance} id: 151, name: Test Customer 1798824210751, balance:  [300.0000000000-->] 410.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbbe950  session: 0x10cbd05a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,764 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd05a0, at=09:23:30.764, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,764 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd05a0, at=09:23:30.765, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,765 - logic_logger - INFO
....Order[238] {AfterFlush Event} id: 238, notes: test order 1798824210754, customer_id: 151, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [300.0000000000-->] 410.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba52e0  session: 0x10cbd05a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,765 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting an item adjusts the totals ✅ (0.02 s)
&emsp;  Scenario: Deleting an item adjusts the totals  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget and 1 Widget  
&emsp;&emsp;    When the first item is deleted  
&emsp;&emsp;    Then the order total is 90  
&emsp;&emsp;    And the customer balance is 90  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting an item adjusts the totals
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Deleting an item adjusts the totals (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cbd0160, at=09:23:30.775, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,775 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824210774, customer_id: 152, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba5520  session: 0x10cbd0160  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,775 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824210774, customer_id: 152, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba5520  session: 0x10cbd0160  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,775 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824210774, customer_id: 152, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba5520  session: 0x10cbd0160  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,775 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [9-->] 10, order_amount: 2900.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872d00  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,775 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [9-->] 10, order_amount: 2900.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872d00  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,775 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [9-->] 10, order_amount: 2900.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872d00  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,776 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd0160, at=09:23:30.776, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,776 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd0160, at=09:23:30.776, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,776 - logic_logger - INFO
..Order[239] {AfterFlush Event} id: 239, notes: test order 1798824210774, customer_id: 152, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba5520  session: 0x10cbd0160  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,776 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd09e0, at=09:23:30.779, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,779 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 239, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10c7f4ed0  session: 0x10cbd09e0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,779 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 239, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10c7f4ed0  session: 0x10cbd09e0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,779 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 239, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10c7f4ed0  session: 0x10cbd09e0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,779 - logic_logger - INFO
....Order[239] {Update - Adjusting order: amount_total} id: 239, notes: test order 1798824210774, customer_id: 152, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba56d0  session: 0x10cbd09e0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,779 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 10, order_amount:  [2900.00-->] 3200.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8738b0  session: 0x10cbd09e0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,779 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 10, order_amount:  [2900.00-->] 3200.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8738b0  session: 0x10cbd09e0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,779 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 10, order_amount:  [2900.00-->] 3200.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8738b0  session: 0x10cbd09e0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,779 - logic_logger - INFO
......Customer[152] {Update - Adjusting customer: balance} id: 152, name: Test Customer 1798824210771, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbbd5d0  session: 0x10cbd09e0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,780 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd09e0, at=09:23:30.780, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,780 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd09e0, at=09:23:30.780, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,780 - logic_logger - INFO
....Order[239] {AfterFlush Event} id: 239, notes: test order 1798824210774, customer_id: 152, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba56d0  session: 0x10cbd09e0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,780 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd0d10, at=09:23:30.783, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,783 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 239, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10cb4fb50  session: 0x10cbd0d10  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,783 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 239, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10cb4fb50  session: 0x10cbd0d10  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,784 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 239, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10cb4fb50  session: 0x10cbd0d10  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,784 - logic_logger - INFO
....Order[239] {Update - Adjusting order: amount_total} id: 239, notes: test order 1798824210774, customer_id: 152, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba57f0  session: 0x10cbd0d10  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,784 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 10, order_amount:  [3200.00-->] 3290.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c321e90  session: 0x10cbd0d10  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,784 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 10, order_amount:  [3200.00-->] 3290.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c321e90  session: 0x10cbd0d10  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,784 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 10, order_amount:  [3200.00-->] 3290.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c321e90  session: 0x10cbd0d10  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,784 - logic_logger - INFO
......Customer[152] {Update - Adjusting customer: balance} id: 152, name: Test Customer 1798824210771, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbbcad0  session: 0x10cbd0d10  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,784 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd0d10, at=09:23:30.785, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,785 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd0d10, at=09:23:30.785, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,785 - logic_logger - INFO
....Order[239] {AfterFlush Event} id: 239, notes: test order 1798824210774, customer_id: 152, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba57f0  session: 0x10cbd0d10  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,785 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867df0, at=09:23:30.788, user=admin, request=DELETE /api/Item/322) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,788 - logic_logger - INFO
..Item[322] {Delete - client} id: 322, order_id: 239, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cbbf7d0  session: 0x10c867df0  ins_upd_dlt: dlt, initial: dlt - 2027-01-01 09:23:30,788 - logic_logger - INFO
....Order[239] {Update - Adjusting order: amount_total} id: 239, notes: test order 1798824210774, customer_id: 152, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [390.0000000000-->] 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ec30  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,788 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 10, order_amount:  [3290.00-->] 2990.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8738b0  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,788 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 10, order_amount:  [3290.00-->] 2990.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8738b0  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,788 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 10, order_amount:  [3290.00-->] 2990.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8738b0  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,788 - logic_logger - INFO
......Customer[152] {Update - Adjusting customer: balance} id: 152, name: Test Customer 1798824210771, balance:  [390.0000000000-->] 90.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cb93dd0  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,789 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867df0, at=09:23:30.789, user=admin, request=DELETE /api/Item/322)   										 - 2027-01-01 09:23:30,789 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867df0, at=09:23:30.789, user=admin, request=DELETE /api/Item/322)   										 - 2027-01-01 09:23:30,790 - logic_logger - INFO
....Order[239] {AfterFlush Event} id: 239, notes: test order 1798824210774, customer_id: 152, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [390.0000000000-->] 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ec30  session: 0x10c867df0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,790 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an item to another order adjusts both orders ✅ (0.03 s)
&emsp;  Scenario: Moving an item to another order adjusts both orders  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget and 1 Widget  
&emsp;&emsp;    And a second unshipped order with 1 Doodad  
&emsp;&emsp;    When the first item is moved to the second order  
&emsp;&emsp;    Then the order total is 90  
&emsp;&emsp;    And the second order total is 410  
&emsp;&emsp;    And the customer balance is 500  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an item to another order adjusts both orders
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an item to another order adjusts both orders (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c867ce0, at=09:23:30.799, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,799 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824210798, customer_id: 153, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba55b0  session: 0x10c867ce0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,799 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824210798, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba55b0  session: 0x10c867ce0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,799 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824210798, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba55b0  session: 0x10c867ce0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,799 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [10-->] 11, order_amount: 2990.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,799 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [10-->] 11, order_amount: 2990.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,799 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [10-->] 11, order_amount: 2990.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c867ce0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,799 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867ce0, at=09:23:30.799, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,800 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867ce0, at=09:23:30.800, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,800 - logic_logger - INFO
..Order[240] {AfterFlush Event} id: 240, notes: test order 1798824210798, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba55b0  session: 0x10c867ce0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,800 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c8669c0, at=09:23:30.802, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,802 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 240, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cb91050  session: 0x10c8669c0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,802 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 240, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cb91050  session: 0x10c8669c0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,803 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 240, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cb91050  session: 0x10c8669c0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,803 - logic_logger - INFO
....Order[240] {Update - Adjusting order: amount_total} id: 240, notes: test order 1798824210798, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba4cb0  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,803 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 11, order_amount:  [2990.00-->] 3290.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872ba0  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,803 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 11, order_amount:  [2990.00-->] 3290.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872ba0  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,803 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 11, order_amount:  [2990.00-->] 3290.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872ba0  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,803 - logic_logger - INFO
......Customer[153] {Update - Adjusting customer: balance} id: 153, name: Test Customer 1798824210795, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cb4fcd0  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,803 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8669c0, at=09:23:30.804, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,804 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8669c0, at=09:23:30.804, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,804 - logic_logger - INFO
....Order[240] {AfterFlush Event} id: 240, notes: test order 1798824210798, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba4cb0  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,804 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867790, at=09:23:30.807, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,807 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 240, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10cb91450  session: 0x10c867790  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,807 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 240, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10cb91450  session: 0x10c867790  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,807 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 240, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10cb91450  session: 0x10c867790  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,807 - logic_logger - INFO
....Order[240] {Update - Adjusting order: amount_total} id: 240, notes: test order 1798824210798, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba5130  session: 0x10c867790  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,807 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 11, order_amount:  [3290.00-->] 3380.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c867790  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,808 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 11, order_amount:  [3290.00-->] 3380.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c867790  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,808 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 11, order_amount:  [3290.00-->] 3380.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c867790  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,808 - logic_logger - INFO
......Customer[153] {Update - Adjusting customer: balance} id: 153, name: Test Customer 1798824210795, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ca006d0  session: 0x10c867790  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,808 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867790, at=09:23:30.808, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,808 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867790, at=09:23:30.808, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,809 - logic_logger - INFO
....Order[240] {AfterFlush Event} id: 240, notes: test order 1798824210798, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba5130  session: 0x10c867790  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,809 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867240, at=09:23:30.811, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,811 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824210810, customer_id: 153, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba52e0  session: 0x10c867240  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,811 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824210810, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba52e0  session: 0x10c867240  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,811 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824210810, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba52e0  session: 0x10c867240  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,811 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [11-->] 12, order_amount: 3380.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873070  session: 0x10c867240  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,812 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [11-->] 12, order_amount: 3380.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873070  session: 0x10c867240  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,812 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [11-->] 12, order_amount: 3380.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873070  session: 0x10c867240  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,812 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867240, at=09:23:30.812, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,812 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867240, at=09:23:30.812, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,812 - logic_logger - INFO
..Order[241] {AfterFlush Event} id: 241, notes: test order 1798824210810, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba52e0  session: 0x10c867240  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,812 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c866250, at=09:23:30.815, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,815 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 241, product_id: 4, quantity: 1, amount: None, unit_price: None  row: 0x10cb93c50  session: 0x10c866250  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,815 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 241, product_id: 4, quantity: 1, amount: None, unit_price: 110.0000000000  row: 0x10cb93c50  session: 0x10c866250  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,815 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 241, product_id: 4, quantity: 1, amount: 110.0000000000, unit_price: 110.0000000000  row: 0x10cb93c50  session: 0x10c866250  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,815 - logic_logger - INFO
....Order[241] {Update - Adjusting order: amount_total} id: 241, notes: test order 1798824210810, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba51c0  session: 0x10c866250  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,815 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 12, order_amount:  [3380.00-->] 3490.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873a10  session: 0x10c866250  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,816 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 12, order_amount:  [3380.00-->] 3490.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873a10  session: 0x10c866250  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,816 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 12, order_amount:  [3380.00-->] 3490.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873a10  session: 0x10c866250  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,816 - logic_logger - INFO
......Customer[153] {Update - Adjusting customer: balance} id: 153, name: Test Customer 1798824210795, balance:  [390.0000000000-->] 500.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbe2ad0  session: 0x10c866250  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,816 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c866250, at=09:23:30.816, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,816 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c866250, at=09:23:30.817, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,817 - logic_logger - INFO
....Order[241] {AfterFlush Event} id: 241, notes: test order 1798824210810, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba51c0  session: 0x10c866250  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,817 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd0160, at=09:23:30.819, user=admin, request=PATCH /api/Item/324) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,820 - logic_logger - INFO
..Item[324] {Update - client} id: 324, order_id:  [240-->] 241, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca00fd0  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,820 - logic_logger - INFO
..Item[324] {Prune Formula: amount [['quantity', 'unit_price']]} id: 324, order_id:  [240-->] 241, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca00fd0  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,820 - logic_logger - INFO
....Order[241] {Update - Adjusting order: amount_total, amount_total} id: 241, notes: test order 1798824210810, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [110.0000000000-->] 410.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba4e60  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,820 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 12, order_amount:  [3490.00-->] 3790.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,820 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 12, order_amount:  [3490.00-->] 3790.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,820 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 12, order_amount:  [3490.00-->] 3790.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,820 - logic_logger - INFO
......Customer[153] {Update - Adjusting customer: balance} id: 153, name: Test Customer 1798824210795, balance:  [500.0000000000-->] 800.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbe0cd0  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,820 - logic_logger - INFO
....Order[240] {Update - Adjusting Old order} id: 240, notes: test order 1798824210798, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [390.0000000000-->] 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba4d40  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,821 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 12, order_amount:  [3790.0000000000-->] 3490.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,821 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 12, order_amount:  [3790.0000000000-->] 3490.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,821 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 12, order_amount:  [3790.0000000000-->] 3490.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,821 - logic_logger - INFO
......Customer[153] {Update - Adjusting customer: balance} id: 153, name: Test Customer 1798824210795, balance:  [800.0000000000-->] 500.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbe0cd0  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,821 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd0160, at=09:23:30.821, user=admin, request=PATCH /api/Item/324)   										 - 2027-01-01 09:23:30,821 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd0160, at=09:23:30.822, user=admin, request=PATCH /api/Item/324)   										 - 2027-01-01 09:23:30,822 - logic_logger - INFO
....Order[241] {AfterFlush Event} id: 241, notes: test order 1798824210810, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [110.0000000000-->] 410.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba4e60  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,822 - logic_logger - INFO
....Order[240] {AfterFlush Event} id: 240, notes: test order 1798824210798, customer_id: 153, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [390.0000000000-->] 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba4d40  session: 0x10cbd0160  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,822 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting an order reduces the balance ✅ (0.02 s)
&emsp;  Scenario: Deleting an order reduces the balance  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    When the order is deleted  
&emsp;&emsp;    Then the customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting an order reduces the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Deleting an order reduces the balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c866250, at=09:23:30.834, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,834 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824210833, customer_id: 154, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cb3ed50  session: 0x10c866250  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,834 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824210833, customer_id: 154, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cb3ed50  session: 0x10c866250  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,834 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824210833, customer_id: 154, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cb3ed50  session: 0x10c866250  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,834 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [12-->] 13, order_amount: 3490.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873a10  session: 0x10c866250  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,835 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [12-->] 13, order_amount: 3490.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873a10  session: 0x10c866250  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,835 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [12-->] 13, order_amount: 3490.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873a10  session: 0x10c866250  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,835 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c866250, at=09:23:30.835, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,835 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c866250, at=09:23:30.835, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,835 - logic_logger - INFO
..Order[242] {AfterFlush Event} id: 242, notes: test order 1798824210833, customer_id: 154, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cb3ed50  session: 0x10c866250  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,836 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867790, at=09:23:30.838, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,838 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 242, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cbe3bd0  session: 0x10c867790  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,838 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 242, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cbe3bd0  session: 0x10c867790  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,838 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 242, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cbe3bd0  session: 0x10c867790  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,838 - logic_logger - INFO
....Order[242] {Update - Adjusting order: amount_total} id: 242, notes: test order 1798824210833, customer_id: 154, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ede0  session: 0x10c867790  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,839 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 13, order_amount:  [3490.00-->] 3790.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10c867790  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,839 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 13, order_amount:  [3490.00-->] 3790.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10c867790  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,839 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 13, order_amount:  [3490.00-->] 3790.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10c867790  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,839 - logic_logger - INFO
......Customer[154] {Update - Adjusting customer: balance} id: 154, name: Test Customer 1798824210829, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbe2450  session: 0x10c867790  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,839 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867790, at=09:23:30.839, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,839 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867790, at=09:23:30.840, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,840 - logic_logger - INFO
....Order[242] {AfterFlush Event} id: 242, notes: test order 1798824210833, customer_id: 154, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ede0  session: 0x10c867790  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,840 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c8669c0, at=09:23:30.842, user=admin, request=DELETE /api/Item/327) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,843 - logic_logger - INFO
..Item[327] {Delete - client} id: 327, order_id: 242, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cbe2550  session: 0x10c8669c0  ins_upd_dlt: dlt, initial: dlt - 2027-01-01 09:23:30,843 - logic_logger - INFO
....Order[242] {Update - Adjusting order: amount_total} id: 242, notes: test order 1798824210833, customer_id: 154, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, CreatedOnDay: 2027-01-01  row: 0x10cb3e570  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,843 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 13, order_amount:  [3790.00-->] 3490.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873070  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,843 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 13, order_amount:  [3790.00-->] 3490.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873070  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,843 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 13, order_amount:  [3790.00-->] 3490.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873070  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,843 - logic_logger - INFO
......Customer[154] {Update - Adjusting customer: balance} id: 154, name: Test Customer 1798824210829, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbbe7d0  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,843 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8669c0, at=09:23:30.843, user=admin, request=DELETE /api/Item/327)   										 - 2027-01-01 09:23:30,843 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8669c0, at=09:23:30.844, user=admin, request=DELETE /api/Item/327)   										 - 2027-01-01 09:23:30,844 - logic_logger - INFO
....Order[242] {AfterFlush Event} id: 242, notes: test order 1798824210833, customer_id: 154, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, CreatedOnDay: 2027-01-01  row: 0x10cb3e570  session: 0x10c8669c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,844 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c866e00, at=09:23:30.846, user=admin, request=DELETE /api/Order/242) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,846 - logic_logger - INFO
..Order[242] {Delete - client} id: 242, notes: test order 1798824210833, customer_id: 154, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0E-10, CreatedOnDay: 2027-01-01  row: 0x10cb3eba0  session: 0x10c866e00  ins_upd_dlt: dlt, initial: dlt - 2027-01-01 09:23:30,846 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [13-->] 12, order_amount: 3490.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c866e00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,846 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [13-->] 12, order_amount: 3490.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c866e00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,846 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [13-->] 12, order_amount: 3490.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c866e00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,846 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c866e00, at=09:23:30.847, user=admin, request=DELETE /api/Order/242)   										 - 2027-01-01 09:23:30,847 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c866e00, at=09:23:30.847, user=admin, request=DELETE /api/Order/242)   										 - 2027-01-01 09:23:30,847 - logic_logger - INFO
..Order[242] {AfterFlush Event} id: 242, notes: test order 1798824210833, customer_id: 154, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0E-10, CreatedOnDay: 2027-01-01  row: 0x10cb3eba0  session: 0x10c866e00  ins_upd_dlt: dlt, initial: dlt - 2027-01-01 09:23:30,847 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an order to another customer adjusts both balances ✅ (0.02 s)
&emsp;  Scenario: Moving an order to another customer adjusts both balances  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    And a second new customer with credit limit 2000  
&emsp;&emsp;    When the order is moved to the second customer  
&emsp;&emsp;    Then the customer balance is 0  
&emsp;&emsp;    And the second customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an order to another customer adjusts both balances
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an order to another customer adjusts both balances (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c8678a0, at=09:23:33.723, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,723 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824213722, customer_id: 167, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba7800  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,723 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba7800  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,723 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7800  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,723 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [21-->] 22, order_amount: 6280.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8940  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,724 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [21-->] 22, order_amount: 6280.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8940  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,724 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [21-->] 22, order_amount: 6280.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8940  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,724 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8678a0, at=09:23:33.724, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:33,724 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8678a0, at=09:23:33.724, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:33,724 - logic_logger - INFO
..Order[253] {AfterFlush Event} id: 253, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7800  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,724 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd1d00, at=09:23:33.727, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,727 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 253, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10d603050  session: 0x10cbd1d00  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,727 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 253, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10d603050  session: 0x10cbd1d00  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,728 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 253, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10d603050  session: 0x10cbd1d00  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,728 - logic_logger - INFO
....Order[253] {Update - Adjusting order: amount_total} id: 253, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6c30  session: 0x10cbd1d00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,728 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 22, order_amount:  [6280.00-->] 6580.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8ec0  session: 0x10cbd1d00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,728 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount:  [6280.00-->] 6580.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8ec0  session: 0x10cbd1d00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,728 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount:  [6280.00-->] 6580.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8ec0  session: 0x10cbd1d00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,728 - logic_logger - INFO
......Customer[167] {Update - Adjusting customer: balance} id: 167, name: Test Customer 1798824213719, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10d5e61d0  session: 0x10cbd1d00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,728 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1d00, at=09:23:33.728, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:33,728 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1d00, at=09:23:33.729, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:33,729 - logic_logger - INFO
....Order[253] {AfterFlush Event} id: 253, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6c30  session: 0x10cbd1d00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,729 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd1ae0, at=09:23:33.735, user=admin, request=PATCH /api/Order/253) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,735 - logic_logger - INFO
..Order[253] {Update - client} id: 253, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay:  [2027-01-01-->] 2001-01-01  row: 0x10cba7530  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,735 - logic_logger - INFO
....DailyFlow[2001-01-01] {Update - Adjusting daily_flow: order_count, order_count, order_amount, order_amount} day: 2001-01-01, order_count:  [4-->] 5, order_amount:  [1200.00-->] 1500.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 0, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10d5b8f70  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,736 - logic_logger - INFO
....DailyFlow[2001-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2001-01-01, order_count:  [4-->] 5, order_amount:  [1200.00-->] 1500.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 0, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10d5b8f70  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,736 - logic_logger - INFO
....DailyFlow[2001-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2001-01-01, order_count:  [4-->] 5, order_amount:  [1200.00-->] 1500.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 0, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10d5b8f70  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,736 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting Old daily_flow} day: 2027-01-01, order_count:  [22-->] 21, order_amount:  [6580.00-->] 6280.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9020  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,736 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [22-->] 21, order_amount:  [6580.00-->] 6280.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9020  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,736 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [22-->] 21, order_amount:  [6580.00-->] 6280.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9020  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,736 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1ae0, at=09:23:33.736, user=admin, request=PATCH /api/Order/253)   										 - 2027-01-01 09:23:33,736 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1ae0, at=09:23:33.737, user=admin, request=PATCH /api/Order/253)   										 - 2027-01-01 09:23:33,737 - logic_logger - INFO
..Order[253] {AfterFlush Event} id: 253, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay:  [2027-01-01-->] 2001-01-01  row: 0x10cba7530  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,737 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Shipping an order removes it from the balance ✅ (0.03 s)
&emsp;  Scenario: Shipping an order removes it from the balance  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    When the order is shipped  
&emsp;&emsp;    Then the customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping an order removes it from the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Shipping an order removes it from the balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c866be0, at=09:23:30.879, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,879 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824210878, customer_id: 157, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cb3e330  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,879 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824210878, customer_id: 157, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cb3e330  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,879 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824210878, customer_id: 157, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cb3e330  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,879 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [13-->] 14, order_amount: 3790.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,879 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [13-->] 14, order_amount: 3790.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,880 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [13-->] 14, order_amount: 3790.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,880 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c866be0, at=09:23:30.880, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,880 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c866be0, at=09:23:30.880, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,880 - logic_logger - INFO
..Order[244] {AfterFlush Event} id: 244, notes: test order 1798824210878, customer_id: 157, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cb3e330  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,880 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c8678a0, at=09:23:30.883, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,883 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 244, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cb3b4d0  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,883 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 244, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cb3b4d0  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,883 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 244, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cb3b4d0  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,883 - logic_logger - INFO
....Order[244] {Update - Adjusting order: amount_total} id: 244, notes: test order 1798824210878, customer_id: 157, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3e570  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,883 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 14, order_amount:  [3790.00-->] 4090.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,884 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 14, order_amount:  [3790.00-->] 4090.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,884 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 14, order_amount:  [3790.00-->] 4090.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,884 - logic_logger - INFO
......Customer[157] {Update - Adjusting customer: balance} id: 157, name: Test Customer 1798824210875, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbbcbd0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,884 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8678a0, at=09:23:30.884, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,884 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8678a0, at=09:23:30.885, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,885 - logic_logger - INFO
....Order[244] {AfterFlush Event} id: 244, notes: test order 1798824210878, customer_id: 157, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3e570  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,885 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867460, at=09:23:30.888, user=admin, request=PATCH /api/Order/244) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,889 - logic_logger - INFO
..Order[244] {Update - client} id: 244, notes: test order 1798824210878, customer_id: 157, CreatedOn: 2027-01-01, date_shipped:  [None-->] 2027-01-01 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ef00  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,889 - logic_logger - INFO
....Customer[157] {Update - Adjusting customer: balance} id: 157, name: Test Customer 1798824210875, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbbe050  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,889 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867460, at=09:23:30.889, user=admin, request=PATCH /api/Order/244)   										 - 2027-01-01 09:23:30,889 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867460, at=09:23:30.889, user=admin, request=PATCH /api/Order/244)   										 - 2027-01-01 09:23:30,889 - logic_logger - INFO
..Order[244] {AfterFlush Event} id: 244, notes: test order 1798824210878, customer_id: 157, CreatedOn: 2027-01-01, date_shipped:  [None-->] 2027-01-01 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ef00  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,890 - logic_logger - INFO
..Order[244] {publish_kafka_message: topic='order_shipping', key={'id': 244}} id: 244, notes: test order 1798824210878, customer_id: 157, CreatedOn: 2027-01-01, date_shipped:  [None-->] 2027-01-01 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ef00  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,897 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Unshipping an order adds it back to the balance ✅ (0.02 s)
&emsp;  Scenario: Unshipping an order adds it back to the balance  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    And the order is shipped  
&emsp;&emsp;    When the order is unshipped  
&emsp;&emsp;    Then the customer balance is 300  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Unshipping an order adds it back to the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Unshipping an order adds it back to the balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c867460, at=09:23:30.906, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,906 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824210905, customer_id: 158, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cb3ec30  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,906 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824210905, customer_id: 158, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cb3ec30  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,906 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824210905, customer_id: 158, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cb3ec30  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,906 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [14-->] 15, order_amount: 4090.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873e30  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,907 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [14-->] 15, order_amount: 4090.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873e30  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,907 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [14-->] 15, order_amount: 4090.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873e30  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,907 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867460, at=09:23:30.907, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,907 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867460, at=09:23:30.907, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,907 - logic_logger - INFO
..Order[245] {AfterFlush Event} id: 245, notes: test order 1798824210905, customer_id: 158, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cb3ec30  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,907 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867680, at=09:23:30.910, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,910 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 245, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cbe10d0  session: 0x10c867680  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,910 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 245, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cbe10d0  session: 0x10c867680  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,910 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 245, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cbe10d0  session: 0x10c867680  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,910 - logic_logger - INFO
....Order[245] {Update - Adjusting order: amount_total} id: 245, notes: test order 1798824210905, customer_id: 158, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3e570  session: 0x10c867680  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,910 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 15, order_amount:  [4090.00-->] 4390.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873ee0  session: 0x10c867680  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,910 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 15, order_amount:  [4090.00-->] 4390.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873ee0  session: 0x10c867680  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,911 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 15, order_amount:  [4090.00-->] 4390.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873ee0  session: 0x10c867680  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,911 - logic_logger - INFO
......Customer[158] {Update - Adjusting customer: balance} id: 158, name: Test Customer 1798824210902, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbbd0d0  session: 0x10c867680  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,911 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867680, at=09:23:30.911, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,911 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867680, at=09:23:30.911, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,911 - logic_logger - INFO
....Order[245] {AfterFlush Event} id: 245, notes: test order 1798824210905, customer_id: 158, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3e570  session: 0x10c867680  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,912 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867570, at=09:23:30.914, user=admin, request=PATCH /api/Order/245) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,914 - logic_logger - INFO
..Order[245] {Update - client} id: 245, notes: test order 1798824210905, customer_id: 158, CreatedOn: 2027-01-01, date_shipped:  [None-->] 2027-01-01 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ecc0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,915 - logic_logger - INFO
....Customer[158] {Update - Adjusting customer: balance} id: 158, name: Test Customer 1798824210902, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cb93e50  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,915 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867570, at=09:23:30.915, user=admin, request=PATCH /api/Order/245)   										 - 2027-01-01 09:23:30,915 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867570, at=09:23:30.915, user=admin, request=PATCH /api/Order/245)   										 - 2027-01-01 09:23:30,915 - logic_logger - INFO
..Order[245] {AfterFlush Event} id: 245, notes: test order 1798824210905, customer_id: 158, CreatedOn: 2027-01-01, date_shipped:  [None-->] 2027-01-01 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ecc0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,915 - logic_logger - INFO
..Order[245] {publish_kafka_message: topic='order_shipping', key={'id': 245}} id: 245, notes: test order 1798824210905, customer_id: 158, CreatedOn: 2027-01-01, date_shipped:  [None-->] 2027-01-01 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ecc0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,916 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd0c00, at=09:23:30.919, user=admin, request=PATCH /api/Order/245) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,919 - logic_logger - INFO
..Order[245] {Update - client} id: 245, notes: test order 1798824210905, customer_id: 158, CreatedOn: 2027-01-01, date_shipped:  [2027-01-01-->] None, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10c841d90  session: 0x10cbd0c00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,919 - logic_logger - INFO
....Customer[158] {Update - Adjusting customer: balance} id: 158, name: Test Customer 1798824210902, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cb3bf50  session: 0x10cbd0c00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,920 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd0c00, at=09:23:30.920, user=admin, request=PATCH /api/Order/245)   										 - 2027-01-01 09:23:30,920 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd0c00, at=09:23:30.920, user=admin, request=PATCH /api/Order/245)   										 - 2027-01-01 09:23:30,920 - logic_logger - INFO
..Order[245] {AfterFlush Event} id: 245, notes: test order 1798824210905, customer_id: 158, CreatedOn: 2027-01-01, date_shipped:  [2027-01-01-->] None, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10c841d90  session: 0x10cbd0c00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,920 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Kafka Publish Shipping Notification  

&nbsp;
&nbsp;

#### Scenario: Shipping an order publishes it to order_shipping ✅ (0.52 s)
&emsp;  Scenario: Shipping an order publishes it to order_shipping  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    When the order is shipped  
&emsp;&emsp;    Then the order is published to order_shipping once  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping an order publishes it to order_shipping
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Shipping an order publishes it to order_shipping (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cbd0f30, at=09:23:30.929, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,929 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824210928, customer_id: 159, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba5c70  session: 0x10cbd0f30  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,929 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824210928, customer_id: 159, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba5c70  session: 0x10cbd0f30  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,930 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824210928, customer_id: 159, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba5c70  session: 0x10cbd0f30  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,930 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [15-->] 16, order_amount: 4390.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10cbd0f30  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,930 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [15-->] 16, order_amount: 4390.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10cbd0f30  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,930 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [15-->] 16, order_amount: 4390.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10cbd0f30  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,930 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd0f30, at=09:23:30.930, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,930 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd0f30, at=09:23:30.931, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:30,931 - logic_logger - INFO
..Order[246] {AfterFlush Event} id: 246, notes: test order 1798824210928, customer_id: 159, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba5c70  session: 0x10cbd0f30  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,931 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd1150, at=09:23:30.933, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,933 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 246, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca3c0d0  session: 0x10cbd1150  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,933 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 246, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca3c0d0  session: 0x10cbd1150  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,934 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 246, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca3c0d0  session: 0x10cbd1150  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:30,934 - logic_logger - INFO
....Order[246] {Update - Adjusting order: amount_total} id: 246, notes: test order 1798824210928, customer_id: 159, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6210  session: 0x10cbd1150  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,934 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 16, order_amount:  [4390.00-->] 4690.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10cbd1150  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,934 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 16, order_amount:  [4390.00-->] 4690.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10cbd1150  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,934 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 16, order_amount:  [4390.00-->] 4690.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10cbd1150  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,934 - logic_logger - INFO
......Customer[159] {Update - Adjusting customer: balance} id: 159, name: Test Customer 1798824210925, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10d562050  session: 0x10cbd1150  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,934 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1150, at=09:23:30.935, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,935 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1150, at=09:23:30.935, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:30,935 - logic_logger - INFO
....Order[246] {AfterFlush Event} id: 246, notes: test order 1798824210928, customer_id: 159, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6210  session: 0x10cbd1150  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,935 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd1370, at=09:23:30.938, user=admin, request=PATCH /api/Order/246) (sqlalchemy before_flush)			 - 2027-01-01 09:23:30,939 - logic_logger - INFO
..Order[246] {Update - client} id: 246, notes: test order 1798824210928, customer_id: 159, CreatedOn: 2027-01-01, date_shipped:  [None-->] 2027-01-01 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba62a0  session: 0x10cbd1370  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,939 - logic_logger - INFO
....Customer[159] {Update - Adjusting customer: balance} id: 159, name: Test Customer 1798824210925, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10d5630d0  session: 0x10cbd1370  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,939 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1370, at=09:23:30.939, user=admin, request=PATCH /api/Order/246)   										 - 2027-01-01 09:23:30,939 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1370, at=09:23:30.940, user=admin, request=PATCH /api/Order/246)   										 - 2027-01-01 09:23:30,940 - logic_logger - INFO
..Order[246] {AfterFlush Event} id: 246, notes: test order 1798824210928, customer_id: 159, CreatedOn: 2027-01-01, date_shipped:  [None-->] 2027-01-01 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba62a0  session: 0x10cbd1370  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,940 - logic_logger - INFO
..Order[246] {publish_kafka_message: topic='order_shipping', key={'id': 246}} id: 246, notes: test order 1798824210928, customer_id: 159, CreatedOn: 2027-01-01, date_shipped:  [None-->] 2027-01-01 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba62a0  session: 0x10cbd1370  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:30,941 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: An unshipped order is not published ✅ (0.54 s)
&emsp;  Scenario: An unshipped order is not published  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    When an order is created with 2 Gadget  
&emsp;&emsp;    And the order notes are changed  
&emsp;&emsp;    Then the order is not published to order_shipping  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: An unshipped order is not published
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: An unshipped order is not published (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cbd17b0, at=09:23:31.461, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:31,461 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824211459, customer_id: 160, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba64e0  session: 0x10cbd17b0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:31,461 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824211459, customer_id: 160, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba64e0  session: 0x10cbd17b0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:31,461 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824211459, customer_id: 160, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba64e0  session: 0x10cbd17b0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:31,461 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [16-->] 17, order_amount: 4690.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8050  session: 0x10cbd17b0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:31,462 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [16-->] 17, order_amount: 4690.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8050  session: 0x10cbd17b0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:31,462 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [16-->] 17, order_amount: 4690.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8050  session: 0x10cbd17b0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:31,462 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd17b0, at=09:23:31.462, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:31,462 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd17b0, at=09:23:31.464, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:31,464 - logic_logger - INFO
..Order[247] {AfterFlush Event} id: 247, notes: test order 1798824211459, customer_id: 160, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba64e0  session: 0x10cbd17b0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:31,464 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c866be0, at=09:23:31.468, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:31,469 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 247, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cb3b750  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:31,469 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 247, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cb3b750  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:31,469 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 247, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cb3b750  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:31,470 - logic_logger - INFO
....Order[247] {Update - Adjusting order: amount_total} id: 247, notes: test order 1798824211459, customer_id: 160, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3e330  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:31,470 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 17, order_amount:  [4690.00-->] 4990.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:31,470 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 17, order_amount:  [4690.00-->] 4990.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:31,470 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 17, order_amount:  [4690.00-->] 4990.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c8736a0  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:31,470 - logic_logger - INFO
......Customer[160] {Update - Adjusting customer: balance} id: 160, name: Test Customer 1798824211451, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cb90250  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:31,470 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c866be0, at=09:23:31.471, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:31,471 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c866be0, at=09:23:31.472, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:31,472 - logic_logger - INFO
....Order[247] {AfterFlush Event} id: 247, notes: test order 1798824211459, customer_id: 160, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3e330  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:31,472 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c8678a0, at=09:23:31.476, user=admin, request=PATCH /api/Order/247) (sqlalchemy before_flush)			 - 2027-01-01 09:23:31,476 - logic_logger - INFO
..Order[247] {Update - client} id: 247, notes:  [test order 1798824211459-->] changed notes 1798824211474, customer_id: 160, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ecc0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:31,476 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8678a0, at=09:23:31.476, user=admin, request=PATCH /api/Order/247)   										 - 2027-01-01 09:23:31,476 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8678a0, at=09:23:31.477, user=admin, request=PATCH /api/Order/247)   										 - 2027-01-01 09:23:31,477 - logic_logger - INFO
..Order[247] {AfterFlush Event} id: 247, notes:  [test order 1798824211459-->] changed notes 1798824211474, customer_id: 160, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3ecc0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:31,477 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing a shipped order does not publish it again ✅ (0.55 s)
&emsp;  Scenario: Changing a shipped order does not publish it again  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    And the order is shipped  
&emsp;&emsp;    When the order notes are changed  
&emsp;&emsp;    Then the order is published to order_shipping once  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing a shipped order does not publish it again
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Changing a shipped order does not publish it again (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cbd1480, at=09:23:32.002, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:32,002 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824211999, customer_id: 161, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cb3eba0  session: 0x10cbd1480  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,002 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824211999, customer_id: 161, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cb3eba0  session: 0x10cbd1480  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,002 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824211999, customer_id: 161, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cb3eba0  session: 0x10cbd1480  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,002 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [17-->] 18, order_amount: 4990.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873e30  session: 0x10cbd1480  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,003 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [17-->] 18, order_amount: 4990.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873e30  session: 0x10cbd1480  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,003 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [17-->] 18, order_amount: 4990.00, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873e30  session: 0x10cbd1480  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,003 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1480, at=09:23:32.003, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:32,004 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1480, at=09:23:32.004, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:32,004 - logic_logger - INFO
..Order[248] {AfterFlush Event} id: 248, notes: test order 1798824211999, customer_id: 161, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cb3eba0  session: 0x10cbd1480  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,004 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd1260, at=09:23:32.010, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:32,010 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 248, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cb3bbd0  session: 0x10cbd1260  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,010 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 248, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cb3bbd0  session: 0x10cbd1260  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,011 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 248, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cb3bbd0  session: 0x10cbd1260  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,011 - logic_logger - INFO
....Order[248] {Update - Adjusting order: amount_total} id: 248, notes: test order 1798824211999, customer_id: 161, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6330  session: 0x10cbd1260  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,011 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 18, order_amount:  [4990.00-->] 5290.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10cbd1260  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,011 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 18, order_amount:  [4990.00-->] 5290.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10cbd1260  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,011 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 18, order_amount:  [4990.00-->] 5290.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873b70  session: 0x10cbd1260  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,011 - logic_logger - INFO
......Customer[161] {Update - Adjusting customer: balance} id: 161, name: Test Customer 1798824211990, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10ca02150  session: 0x10cbd1260  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,012 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1260, at=09:23:32.012, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:32,012 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1260, at=09:23:32.013, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:32,013 - logic_logger - INFO
....Order[248] {AfterFlush Event} id: 248, notes: test order 1798824211999, customer_id: 161, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6330  session: 0x10cbd1260  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,013 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd1040, at=09:23:32.019, user=admin, request=PATCH /api/Order/248) (sqlalchemy before_flush)			 - 2027-01-01 09:23:32,019 - logic_logger - INFO
..Order[248] {Update - client} id: 248, notes: test order 1798824211999, customer_id: 161, CreatedOn: 2027-01-01, date_shipped:  [None-->] 2027-01-01 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6570  session: 0x10cbd1040  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,019 - logic_logger - INFO
....Customer[161] {Update - Adjusting customer: balance} id: 161, name: Test Customer 1798824211990, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10d5635d0  session: 0x10cbd1040  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,019 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1040, at=09:23:32.019, user=admin, request=PATCH /api/Order/248)   										 - 2027-01-01 09:23:32,019 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1040, at=09:23:32.020, user=admin, request=PATCH /api/Order/248)   										 - 2027-01-01 09:23:32,020 - logic_logger - INFO
..Order[248] {AfterFlush Event} id: 248, notes: test order 1798824211999, customer_id: 161, CreatedOn: 2027-01-01, date_shipped:  [None-->] 2027-01-01 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6570  session: 0x10cbd1040  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,020 - logic_logger - INFO
..Order[248] {publish_kafka_message: topic='order_shipping', key={'id': 248}} id: 248, notes: test order 1798824211999, customer_id: 161, CreatedOn: 2027-01-01, date_shipped:  [None-->] 2027-01-01 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6570  session: 0x10cbd1040  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,022 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd0e20, at=09:23:32.027, user=admin, request=PATCH /api/Order/248) (sqlalchemy before_flush)			 - 2027-01-01 09:23:32,027 - logic_logger - INFO
..Order[248] {Update - client} id: 248, notes:  [test order 1798824211999-->] changed notes 1798824212025, customer_id: 161, CreatedOn: 2027-01-01, date_shipped: 2027-01-01, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba60f0  session: 0x10cbd0e20  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,027 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd0e20, at=09:23:32.027, user=admin, request=PATCH /api/Order/248)   										 - 2027-01-01 09:23:32,027 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd0e20, at=09:23:32.028, user=admin, request=PATCH /api/Order/248)   										 - 2027-01-01 09:23:32,028 - logic_logger - INFO
..Order[248] {AfterFlush Event} id: 248, notes:  [test order 1798824211999-->] changed notes 1798824212025, customer_id: 161, CreatedOn: 2027-01-01, date_shipped: 2027-01-01, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba60f0  session: 0x10cbd0e20  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,028 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Kafka Subscribe Order Integration  

&nbsp;
&nbsp;

#### Scenario: Order message for a known customer creates the order ✅ (0.55 s)
&emsp;  Scenario: Order message for a known customer creates the order  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    When an order message for that customer with 1 Widget and 1 Gadget is delivered to topic order_b2b  
&emsp;&emsp;    Then the message is processed  
&emsp;&emsp;    And the customer balance is 240  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order message for a known customer creates the order
```
  DailyFlow  
    1. Derive DailyFlow.message_received_count as Count(OrderB2bMessage Where  - None, insert_parent)  
    2. Derive DailyFlow.message_processed_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_processed_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    3. Derive DailyFlow.message_pending_count as Formula (1): Rule.formula(derive=models.DailyFlow.message_pend [...]  
    4. Derive DailyFlow.message_rejected_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_rejected_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    5. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    6. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  OrderB2bMessage  
    7. RowEvent OrderB2bMessage._publish_order_b2b() name: order_b2b_publish  
  Customer  
    8. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    11. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    12. Derive Order.amount_total as Sum(Item.amount Where  - None)  
```
**Logic Log** in Scenario: Order message for a known customer creates the order (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cbd05a0, at=09:23:32.557) (sqlalchemy before_flush)			 - 2027-01-01 09:23:32,558 - logic_logger - INFO
..OrderB2bMessage[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1798824212542", "Notes": "message 1798824212551", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10c6a3ed0  session: 0x10cbd05a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,558 - logic_logger - INFO
..OrderB2bMessage[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2027-01-01 09:23:32.558325, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824212542", "Notes": "message 1798824212551", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10c6a3ed0  session: 0x10cbd05a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,558 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: message_received_count} day: 2027-01-01, order_count: 18, order_amount: 5290.00, message_received_count:  [0-->] 1, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c321e90  session: 0x10cbd05a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,559 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula message_pending_count} day: 2027-01-01, order_count: 18, order_amount: 5290.00, message_received_count:  [0-->] 1, message_processed_count: 0, message_rejected_count: 0, message_pending_count:  [0-->] 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c321e90  session: 0x10cbd05a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,559 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 18, order_amount: 5290.00, message_received_count:  [0-->] 1, message_processed_count: 0, message_rejected_count: 0, message_pending_count:  [0-->] 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c321e90  session: 0x10cbd05a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,559 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd05a0, at=09:23:32.560)   										 - 2027-01-01 09:23:32,562 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd05a0, at=09:23:32.565)   										 - 2027-01-01 09:23:32,565 - logic_logger - INFO
..OrderB2bMessage[76] {AfterFlush Event} id: 76, CreatedOn: 2027-01-01 09:23:32.558325, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824212542", "Notes": "message 1798824212551", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10c6a3ed0  session: 0x10cbd05a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,565 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c8678a0, at=09:23:32.575) (sqlalchemy before_flush)			 - 2027-01-01 09:23:32,575 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: message 1798824212551, customer_id: 162, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cb3e330  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,575 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: message 1798824212551, customer_id: 162, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cb3e330  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,575 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: message 1798824212551, customer_id: 162, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cb3e330  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,575 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [18-->] 19, order_amount: 5290.00, message_received_count: 1, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,576 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [18-->] 19, order_amount: 5290.00, message_received_count: 1, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,576 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [18-->] 19, order_amount: 5290.00, message_received_count: 1, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,576 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10c56cdd0  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,576 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10c56cdd0  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,576 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10c56cdd0  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,576 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: message 1798824212551, customer_id: 162, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0-->] 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3e330  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,576 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 19, order_amount:  [5290.00-->] 5380.0000000000, message_received_count: 1, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,577 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 19, order_amount:  [5290.00-->] 5380.0000000000, message_received_count: 1, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,577 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 19, order_amount:  [5290.00-->] 5380.0000000000, message_received_count: 1, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,577 - logic_logger - INFO
......Customer[162] {Update - Adjusting customer: balance} id: 162, name: Test Customer 1798824212542, balance:  [0E-10-->] 90.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbbcdd0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,577 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 1, quantity: 1, amount: None, unit_price: None  row: 0x10c5d6250  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,577 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000  row: 0x10c5d6250  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,577 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000  row: 0x10c5d6250  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,577 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: message 1798824212551, customer_id: 162, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [90.0000000000-->] 240.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3e330  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,578 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 19, order_amount:  [5380.0000000000-->] 5530.0000000000, message_received_count: 1, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,578 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 19, order_amount:  [5380.0000000000-->] 5530.0000000000, message_received_count: 1, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,578 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 19, order_amount:  [5380.0000000000-->] 5530.0000000000, message_received_count: 1, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,578 - logic_logger - INFO
......Customer[162] {Update - Adjusting customer: balance} id: 162, name: Test Customer 1798824212542, balance:  [90.0000000000-->] 240.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10cbbcdd0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,578 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8678a0, at=09:23:32.578)   										 - 2027-01-01 09:23:32,578 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8678a0, at=09:23:32.579)   										 - 2027-01-01 09:23:32,579 - logic_logger - INFO
..Order[249] {AfterFlush Event} id: 249, notes: message 1798824212551, customer_id: 162, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 240.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cb3e330  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:32,579 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c8678a0, at=09:23:32.580) (sqlalchemy before_flush)			 - 2027-01-01 09:23:32,580 - logic_logger - INFO
..OrderB2bMessage[76] {Update - client} id: 76, CreatedOn: 2027-01-01 09:23:32.558325, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824212542", "Notes": "message 1798824212551", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10c7e9450  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,581 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: message_processed_count} day: 2027-01-01, order_count: 19, order_amount: 5530.0000000000, message_received_count: 1, message_processed_count:  [0-->] 1, message_rejected_count: 0, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,581 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula message_pending_count} day: 2027-01-01, order_count: 19, order_amount: 5530.0000000000, message_received_count: 1, message_processed_count:  [0-->] 1, message_rejected_count: 0, message_pending_count:  [1-->] 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,581 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 19, order_amount: 5530.0000000000, message_received_count: 1, message_processed_count:  [0-->] 1, message_rejected_count: 0, message_pending_count:  [1-->] 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,581 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8678a0, at=09:23:32.581)   										 - 2027-01-01 09:23:32,581 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8678a0, at=09:23:32.582)   										 - 2027-01-01 09:23:32,582 - logic_logger - INFO
..OrderB2bMessage[76] {AfterFlush Event} id: 76, CreatedOn: 2027-01-01 09:23:32.558325, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824212542", "Notes": "message 1798824212551", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10c7e9450  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:32,582 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order message for an unknown customer is kept with its error (live Kafka only) ✅ (0.54 s)
&emsp;  Scenario: Order message for an unknown customer is kept with its error (live Kafka only)  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    When an order message for an unknown customer is delivered live to topic order_b2b  
&emsp;&emsp;    Then the message is kept unprocessed with an error  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order message for an unknown customer is kept with its error (live Kafka only)
```
  DailyFlow  
    1. Derive DailyFlow.message_received_count as Count(OrderB2bMessage Where  - None, insert_parent)  
    2. Derive DailyFlow.message_processed_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_processed_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    3. Derive DailyFlow.message_pending_count as Formula (1): Rule.formula(derive=models.DailyFlow.message_pend [...]  
    4. Derive DailyFlow.message_rejected_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_rejected_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
  OrderB2bMessage  
    5. RowEvent OrderB2bMessage._publish_order_b2b() name: order_b2b_publish  
```
**Logic Log** in Scenario: Order message for an unknown customer is kept with its error (live Kafka only) (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cbd18c0, at=09:23:33.102) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,102 - logic_logger - INFO
..OrderB2bMessage[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Unknown Partner 1798824213098", "Notes": "message 1798824213098", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10ca762d0  session: 0x10cbd18c0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,103 - logic_logger - INFO
..OrderB2bMessage[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2027-01-01 09:23:33.103121, CreatedOnDay: 2027-01-01, payload: {"Account": "Unknown Partner 1798824213098", "Notes": "message 1798824213098", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10ca762d0  session: 0x10cbd18c0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,103 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: message_received_count} day: 2027-01-01, order_count: 19, order_amount: 5530.00, message_received_count:  [1-->] 2, message_processed_count: 1, message_rejected_count: 0, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873ee0  session: 0x10cbd18c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,103 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula message_pending_count} day: 2027-01-01, order_count: 19, order_amount: 5530.00, message_received_count:  [1-->] 2, message_processed_count: 1, message_rejected_count: 0, message_pending_count:  [0-->] 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873ee0  session: 0x10cbd18c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,104 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 19, order_amount: 5530.00, message_received_count:  [1-->] 2, message_processed_count: 1, message_rejected_count: 0, message_pending_count:  [0-->] 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c873ee0  session: 0x10cbd18c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,107 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd18c0, at=09:23:33.107)   										 - 2027-01-01 09:23:33,107 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd18c0, at=09:23:33.110)   										 - 2027-01-01 09:23:33,110 - logic_logger - INFO
..OrderB2bMessage[77] {AfterFlush Event} id: 77, CreatedOn: 2027-01-01 09:23:33.103121, CreatedOnDay: 2027-01-01, payload: {"Account": "Unknown Partner 1798824213098", "Notes": "message 1798824213098", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10ca762d0  session: 0x10cbd18c0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,110 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c866be0, at=09:23:33.115) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,115 - logic_logger - INFO
..OrderB2bMessage[77] {Update - client} id: 77, CreatedOn: 2027-01-01 09:23:33.103121, CreatedOnDay: 2027-01-01, payload: {"Account": "Unknown Partner 1798824213098", "Notes": "message 1798824213098", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [None-->] resolve_lookups: no Customer found for fk_col='customer_id' from source fields  row: 0x10cb90050  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,115 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: message_rejected_count} day: 2027-01-01, order_count: 19, order_amount: 5530.00, message_received_count: 2, message_processed_count: 1, message_rejected_count:  [0-->] 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8730  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,116 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula message_pending_count} day: 2027-01-01, order_count: 19, order_amount: 5530.00, message_received_count: 2, message_processed_count: 1, message_rejected_count:  [0-->] 1, message_pending_count:  [1-->] 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8730  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,116 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 19, order_amount: 5530.00, message_received_count: 2, message_processed_count: 1, message_rejected_count:  [0-->] 1, message_pending_count:  [1-->] 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8730  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,116 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c866be0, at=09:23:33.116)   										 - 2027-01-01 09:23:33,116 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c866be0, at=09:23:33.117)   										 - 2027-01-01 09:23:33,117 - logic_logger - INFO
..OrderB2bMessage[77] {AfterFlush Event} id: 77, CreatedOn: 2027-01-01 09:23:33.103121, CreatedOnDay: 2027-01-01, payload: {"Account": "Unknown Partner 1798824213098", "Notes": "message 1798824213098", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [None-->] resolve_lookups: no Customer found for fk_col='customer_id' from source fields  row: 0x10cb90050  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,117 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Order Flow Dashboard  

&nbsp;
&nbsp;

#### Scenario: A new order is counted in today's totals ✅ (0.03 s)
&emsp;  Scenario: A new order is counted in today's totals  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And today's totals are noted  
&emsp;&emsp;    When an order is created with 2 Gadget  
&emsp;&emsp;    Then today's order count rose by 1  
&emsp;&emsp;    And today's order amount rose by 300  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A new order is counted in today's totals
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: A new order is counted in today's totals (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cbd1040, at=09:23:33.648, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,648 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824213646, customer_id: 164, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba7ad0  session: 0x10cbd1040  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,648 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824213646, customer_id: 164, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba7ad0  session: 0x10cbd1040  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,648 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824213646, customer_id: 164, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7ad0  session: 0x10cbd1040  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,648 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [19-->] 20, order_amount: 5530.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8e10  session: 0x10cbd1040  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,649 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [19-->] 20, order_amount: 5530.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8e10  session: 0x10cbd1040  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,649 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [19-->] 20, order_amount: 5530.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8e10  session: 0x10cbd1040  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,649 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1040, at=09:23:33.649, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:33,649 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1040, at=09:23:33.650, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:33,650 - logic_logger - INFO
..Order[250] {AfterFlush Event} id: 250, notes: test order 1798824213646, customer_id: 164, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7ad0  session: 0x10cbd1040  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,650 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd1260, at=09:23:33.654, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,654 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 250, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cbbd250  session: 0x10cbd1260  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,654 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 250, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cbbd250  session: 0x10cbd1260  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,655 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 250, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cbbd250  session: 0x10cbd1260  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,655 - logic_logger - INFO
....Order[250] {Update - Adjusting order: amount_total} id: 250, notes: test order 1798824213646, customer_id: 164, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba7c80  session: 0x10cbd1260  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,655 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 20, order_amount:  [5530.00-->] 5830.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8e10  session: 0x10cbd1260  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,656 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 20, order_amount:  [5530.00-->] 5830.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8e10  session: 0x10cbd1260  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,656 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 20, order_amount:  [5530.00-->] 5830.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8e10  session: 0x10cbd1260  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,656 - logic_logger - INFO
......Customer[164] {Update - Adjusting customer: balance} id: 164, name: Test Customer 1798824213633, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10d5606d0  session: 0x10cbd1260  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,656 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1260, at=09:23:33.656, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:33,656 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1260, at=09:23:33.657, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:33,657 - logic_logger - INFO
....Order[250] {AfterFlush Event} id: 250, notes: test order 1798824213646, customer_id: 164, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba7c80  session: 0x10cbd1260  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,657 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing an order's amount adjusts today's amount ✅ (0.03 s)
&emsp;  Scenario: Changing an order's amount adjusts today's amount  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    And today's totals are noted  
&emsp;&emsp;    When the item quantity is changed to 3  
&emsp;&emsp;    Then today's order count rose by 0  
&emsp;&emsp;    And today's order amount rose by 150  

_No logic log for this scenario: the test does not open one, so no rules are shown for it (see "How to add more tests")._

&nbsp;
&nbsp;

#### Scenario: Deleting an order removes it from today's totals ✅ (0.03 s)
&emsp;  Scenario: Deleting an order removes it from today's totals  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    And today's totals are noted  
&emsp;&emsp;    When the order is deleted  
&emsp;&emsp;    Then today's order count rose by -1  
&emsp;&emsp;    And today's order amount rose by -300  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting an order removes it from today's totals
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Deleting an order removes it from today's totals (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cbd1590, at=09:23:33.697, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,697 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824213696, customer_id: 166, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba7530  session: 0x10cbd1590  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,697 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824213696, customer_id: 166, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba7530  session: 0x10cbd1590  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,697 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824213696, customer_id: 166, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7530  session: 0x10cbd1590  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,697 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [21-->] 22, order_amount: 6280.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9020  session: 0x10cbd1590  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,698 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [21-->] 22, order_amount: 6280.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9020  session: 0x10cbd1590  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,698 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [21-->] 22, order_amount: 6280.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9020  session: 0x10cbd1590  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,698 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1590, at=09:23:33.698, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:33,698 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1590, at=09:23:33.699, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:33,699 - logic_logger - INFO
..Order[252] {AfterFlush Event} id: 252, notes: test order 1798824213696, customer_id: 166, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7530  session: 0x10cbd1590  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,699 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd1bf0, at=09:23:33.701, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,701 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 252, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10d563d50  session: 0x10cbd1bf0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,701 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 252, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10d563d50  session: 0x10cbd1bf0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,702 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 252, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10d563d50  session: 0x10cbd1bf0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,702 - logic_logger - INFO
....Order[252] {Update - Adjusting order: amount_total} id: 252, notes: test order 1798824213696, customer_id: 166, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba7410  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,702 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 22, order_amount:  [6280.00-->] 6580.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8940  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,702 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount:  [6280.00-->] 6580.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8940  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,702 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount:  [6280.00-->] 6580.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8940  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,702 - logic_logger - INFO
......Customer[166] {Update - Adjusting customer: balance} id: 166, name: Test Customer 1798824213693, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10d602c50  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,703 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1bf0, at=09:23:33.703, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:33,703 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1bf0, at=09:23:33.703, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:33,703 - logic_logger - INFO
....Order[252] {AfterFlush Event} id: 252, notes: test order 1798824213696, customer_id: 166, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba7410  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,704 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd1e10, at=09:23:33.710, user=admin, request=DELETE /api/Item/338) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,710 - logic_logger - INFO
..Item[338] {Delete - client} id: 338, order_id: 252, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10d6015d0  session: 0x10cbd1e10  ins_upd_dlt: dlt, initial: dlt - 2027-01-01 09:23:33,710 - logic_logger - INFO
....Order[252] {Update - Adjusting order: amount_total} id: 252, notes: test order 1798824213696, customer_id: 166, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, CreatedOnDay: 2027-01-01  row: 0x10cba7d10  session: 0x10cbd1e10  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,710 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 22, order_amount:  [6580.00-->] 6280.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8cb0  session: 0x10cbd1e10  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,710 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount:  [6580.00-->] 6280.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8cb0  session: 0x10cbd1e10  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,710 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount:  [6580.00-->] 6280.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8cb0  session: 0x10cbd1e10  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,710 - logic_logger - INFO
......Customer[166] {Update - Adjusting customer: balance} id: 166, name: Test Customer 1798824213693, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10d6155d0  session: 0x10cbd1e10  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,710 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1e10, at=09:23:33.711, user=admin, request=DELETE /api/Item/338)   										 - 2027-01-01 09:23:33,711 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1e10, at=09:23:33.711, user=admin, request=DELETE /api/Item/338)   										 - 2027-01-01 09:23:33,711 - logic_logger - INFO
....Order[252] {AfterFlush Event} id: 252, notes: test order 1798824213696, customer_id: 166, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, CreatedOnDay: 2027-01-01  row: 0x10cba7d10  session: 0x10cbd1e10  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,711 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd2030, at=09:23:33.713, user=admin, request=DELETE /api/Order/252) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,713 - logic_logger - INFO
..Order[252] {Delete - client} id: 252, notes: test order 1798824213696, customer_id: 166, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0E-10, CreatedOnDay: 2027-01-01  row: 0x10cba7da0  session: 0x10cbd2030  ins_upd_dlt: dlt, initial: dlt - 2027-01-01 09:23:33,713 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [22-->] 21, order_amount: 6280.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8c00  session: 0x10cbd2030  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,713 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [22-->] 21, order_amount: 6280.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8c00  session: 0x10cbd2030  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,713 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [22-->] 21, order_amount: 6280.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8c00  session: 0x10cbd2030  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,713 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd2030, at=09:23:33.713, user=admin, request=DELETE /api/Order/252)   										 - 2027-01-01 09:23:33,713 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd2030, at=09:23:33.714, user=admin, request=DELETE /api/Order/252)   										 - 2027-01-01 09:23:33,714 - logic_logger - INFO
..Order[252] {AfterFlush Event} id: 252, notes: test order 1798824213696, customer_id: 166, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0E-10, CreatedOnDay: 2027-01-01  row: 0x10cba7da0  session: 0x10cbd2030  ins_upd_dlt: dlt, initial: dlt - 2027-01-01 09:23:33,714 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an order to another day adjusts both days ✅ (0.03 s)
&emsp;  Scenario: Moving an order to another day adjusts both days  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an unshipped order with 2 Gadget  
&emsp;&emsp;    And today's totals are noted  
&emsp;&emsp;    When the order is moved to day 2001-01-01  
&emsp;&emsp;    Then today's order count rose by -1  
&emsp;&emsp;    And today's order amount rose by -300  
&emsp;&emsp;    And day 2001-01-01's order count rose by 1  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an order to another day adjusts both days
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an order to another day adjusts both days (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c8678a0, at=09:23:33.723, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,723 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824213722, customer_id: 167, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba7800  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,723 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba7800  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,723 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7800  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,723 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [21-->] 22, order_amount: 6280.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8940  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,724 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [21-->] 22, order_amount: 6280.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8940  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,724 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [21-->] 22, order_amount: 6280.00, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8940  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,724 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8678a0, at=09:23:33.724, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:33,724 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8678a0, at=09:23:33.724, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:33,724 - logic_logger - INFO
..Order[253] {AfterFlush Event} id: 253, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7800  session: 0x10c8678a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,724 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd1d00, at=09:23:33.727, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,727 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 253, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10d603050  session: 0x10cbd1d00  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,727 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 253, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10d603050  session: 0x10cbd1d00  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,728 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 253, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10d603050  session: 0x10cbd1d00  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,728 - logic_logger - INFO
....Order[253] {Update - Adjusting order: amount_total} id: 253, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6c30  session: 0x10cbd1d00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,728 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 22, order_amount:  [6280.00-->] 6580.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8ec0  session: 0x10cbd1d00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,728 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount:  [6280.00-->] 6580.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8ec0  session: 0x10cbd1d00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,728 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount:  [6280.00-->] 6580.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8ec0  session: 0x10cbd1d00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,728 - logic_logger - INFO
......Customer[167] {Update - Adjusting customer: balance} id: 167, name: Test Customer 1798824213719, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10d5e61d0  session: 0x10cbd1d00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,728 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1d00, at=09:23:33.728, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:33,728 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1d00, at=09:23:33.729, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:33,729 - logic_logger - INFO
....Order[253] {AfterFlush Event} id: 253, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6c30  session: 0x10cbd1d00  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,729 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd1ae0, at=09:23:33.735, user=admin, request=PATCH /api/Order/253) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,735 - logic_logger - INFO
..Order[253] {Update - client} id: 253, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay:  [2027-01-01-->] 2001-01-01  row: 0x10cba7530  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,735 - logic_logger - INFO
....DailyFlow[2001-01-01] {Update - Adjusting daily_flow: order_count, order_count, order_amount, order_amount} day: 2001-01-01, order_count:  [4-->] 5, order_amount:  [1200.00-->] 1500.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 0, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10d5b8f70  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,736 - logic_logger - INFO
....DailyFlow[2001-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2001-01-01, order_count:  [4-->] 5, order_amount:  [1200.00-->] 1500.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 0, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10d5b8f70  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,736 - logic_logger - INFO
....DailyFlow[2001-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2001-01-01, order_count:  [4-->] 5, order_amount:  [1200.00-->] 1500.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 0, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10d5b8f70  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,736 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting Old daily_flow} day: 2027-01-01, order_count:  [22-->] 21, order_amount:  [6580.00-->] 6280.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9020  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,736 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [22-->] 21, order_amount:  [6580.00-->] 6280.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9020  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,736 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [22-->] 21, order_amount:  [6580.00-->] 6280.0000000000, message_received_count: 2, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9020  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,736 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1ae0, at=09:23:33.736, user=admin, request=PATCH /api/Order/253)   										 - 2027-01-01 09:23:33,736 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1ae0, at=09:23:33.737, user=admin, request=PATCH /api/Order/253)   										 - 2027-01-01 09:23:33,737 - logic_logger - INFO
..Order[253] {AfterFlush Event} id: 253, notes: test order 1798824213722, customer_id: 167, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay:  [2027-01-01-->] 2001-01-01  row: 0x10cba7530  session: 0x10cbd1ae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,737 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A processed message is counted ✅ (0.85 s)
&emsp;  Scenario: A processed message is counted  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And today's totals are noted  
&emsp;&emsp;    When an order message for that customer with 1 Widget and 1 Gadget is delivered to topic order_b2b  
&emsp;&emsp;    Then the message is processed  
&emsp;&emsp;    And today's message counts rose by received 1, processed 1, rejected 0, pending 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A processed message is counted
```
  DailyFlow  
    1. Derive DailyFlow.message_received_count as Count(OrderB2bMessage Where  - None, insert_parent)  
    2. Derive DailyFlow.message_processed_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_processed_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    3. Derive DailyFlow.message_pending_count as Formula (1): Rule.formula(derive=models.DailyFlow.message_pend [...]  
    4. Derive DailyFlow.message_rejected_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_rejected_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    5. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    6. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  OrderB2bMessage  
    7. RowEvent OrderB2bMessage._publish_order_b2b() name: order_b2b_publish  
  Customer  
    8. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    11. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    12. Derive Order.amount_total as Sum(Item.amount Where  - None)  
```
**Logic Log** in Scenario: A processed message is counted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cbd0270, at=09:23:33.755) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,755 - logic_logger - INFO
..OrderB2bMessage[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1798824213746", "Notes": "message 1798824213752", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10c6cd8d0  session: 0x10cbd0270  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,756 - logic_logger - INFO
..OrderB2bMessage[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2027-01-01 09:23:33.756048, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824213746", "Notes": "message 1798824213752", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10c6cd8d0  session: 0x10cbd0270  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,756 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: message_received_count} day: 2027-01-01, order_count: 21, order_amount: 6280.00, message_received_count:  [2-->] 3, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10cbd0270  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,756 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula message_pending_count} day: 2027-01-01, order_count: 21, order_amount: 6280.00, message_received_count:  [2-->] 3, message_processed_count: 1, message_rejected_count: 1, message_pending_count:  [0-->] 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10cbd0270  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,756 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 21, order_amount: 6280.00, message_received_count:  [2-->] 3, message_processed_count: 1, message_rejected_count: 1, message_pending_count:  [0-->] 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10c872db0  session: 0x10cbd0270  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,756 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd0270, at=09:23:33.756)   										 - 2027-01-01 09:23:33,758 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd0270, at=09:23:33.760)   										 - 2027-01-01 09:23:33,760 - logic_logger - INFO
..OrderB2bMessage[78] {AfterFlush Event} id: 78, CreatedOn: 2027-01-01 09:23:33.756048, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824213746", "Notes": "message 1798824213752", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10c6cd8d0  session: 0x10cbd0270  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,760 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867460, at=09:23:33.770) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,770 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: message 1798824213752, customer_id: 168, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba7890  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,770 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: message 1798824213752, customer_id: 168, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba7890  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,770 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: message 1798824213752, customer_id: 168, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7890  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,770 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [21-->] 22, order_amount: 6280.00, message_received_count: 3, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8d60  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,770 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [21-->] 22, order_amount: 6280.00, message_received_count: 3, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8d60  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,770 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [21-->] 22, order_amount: 6280.00, message_received_count: 3, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8d60  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,770 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10cb3b4d0  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,770 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10cb3b4d0  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,771 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10cb3b4d0  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,771 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: message 1798824213752, customer_id: 168, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0-->] 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba7890  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,771 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 22, order_amount:  [6280.00-->] 6370.0000000000, message_received_count: 3, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8d60  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,771 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount:  [6280.00-->] 6370.0000000000, message_received_count: 3, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8d60  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,771 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount:  [6280.00-->] 6370.0000000000, message_received_count: 3, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8d60  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,771 - logic_logger - INFO
......Customer[168] {Update - Adjusting customer: balance} id: 168, name: Test Customer 1798824213746, balance:  [0E-10-->] 90.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10d5e7250  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,771 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 1, quantity: 1, amount: None, unit_price: None  row: 0x10ca3c0d0  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,771 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000  row: 0x10ca3c0d0  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,771 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000  row: 0x10ca3c0d0  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,771 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: message 1798824213752, customer_id: 168, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [90.0000000000-->] 240.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba7890  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,772 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 22, order_amount:  [6370.0000000000-->] 6520.0000000000, message_received_count: 3, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8d60  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,772 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount:  [6370.0000000000-->] 6520.0000000000, message_received_count: 3, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8d60  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,772 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount:  [6370.0000000000-->] 6520.0000000000, message_received_count: 3, message_processed_count: 1, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8d60  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,772 - logic_logger - INFO
......Customer[168] {Update - Adjusting customer: balance} id: 168, name: Test Customer 1798824213746, balance:  [90.0000000000-->] 240.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10d5e7250  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,772 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867460, at=09:23:33.772)   										 - 2027-01-01 09:23:33,772 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867460, at=09:23:33.773)   										 - 2027-01-01 09:23:33,773 - logic_logger - INFO
..Order[254] {AfterFlush Event} id: 254, notes: message 1798824213752, customer_id: 168, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 240.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba7890  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:33,773 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867460, at=09:23:33.773) (sqlalchemy before_flush)			 - 2027-01-01 09:23:33,773 - logic_logger - INFO
..OrderB2bMessage[78] {Update - client} id: 78, CreatedOn: 2027-01-01 09:23:33.756048, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824213746", "Notes": "message 1798824213752", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10cbbe050  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,773 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: message_processed_count} day: 2027-01-01, order_count: 22, order_amount: 6520.0000000000, message_received_count: 3, message_processed_count:  [1-->] 2, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8d60  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,773 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula message_pending_count} day: 2027-01-01, order_count: 22, order_amount: 6520.0000000000, message_received_count: 3, message_processed_count:  [1-->] 2, message_rejected_count: 1, message_pending_count:  [1-->] 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8d60  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,774 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount: 6520.0000000000, message_received_count: 3, message_processed_count:  [1-->] 2, message_rejected_count: 1, message_pending_count:  [1-->] 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8d60  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,774 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867460, at=09:23:33.774)   										 - 2027-01-01 09:23:33,774 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867460, at=09:23:33.774)   										 - 2027-01-01 09:23:33,774 - logic_logger - INFO
..OrderB2bMessage[78] {AfterFlush Event} id: 78, CreatedOn: 2027-01-01 09:23:33.756048, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824213746", "Notes": "message 1798824213752", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10cbbe050  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:33,774 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A message set back to not processed is pending ✅ (0.88 s)
&emsp;  Scenario: A message set back to not processed is pending  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And an order message for that customer with 1 Widget is delivered to topic order_b2b  
&emsp;&emsp;    And today's totals are noted  
&emsp;&emsp;    When the message is set back to not processed  
&emsp;&emsp;    Then today's message counts rose by received 0, processed -1, rejected 0, pending 1  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A message set back to not processed is pending
```
  DailyFlow  
    1. Derive DailyFlow.message_received_count as Count(OrderB2bMessage Where  - None, insert_parent)  
    2. Derive DailyFlow.message_processed_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_processed_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    3. Derive DailyFlow.message_pending_count as Formula (1): Rule.formula(derive=models.DailyFlow.message_pend [...]  
    4. Derive DailyFlow.message_rejected_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_rejected_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    5. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    6. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  OrderB2bMessage  
    7. RowEvent OrderB2bMessage._publish_order_b2b() name: order_b2b_publish  
  Customer  
    8. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    11. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    12. Derive Order.amount_total as Sum(Item.amount Where  - None)  
```
**Logic Log** in Scenario: A message set back to not processed is pending (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cbd1370, at=09:23:34.610) (sqlalchemy before_flush)			 - 2027-01-01 09:23:34,610 - logic_logger - INFO
..OrderB2bMessage[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1798824214599", "Notes": "message 1798824214605", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10ca00650  session: 0x10cbd1370  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:34,610 - logic_logger - INFO
..OrderB2bMessage[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2027-01-01 09:23:34.610785, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824214599", "Notes": "message 1798824214605", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10ca00650  session: 0x10cbd1370  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:34,610 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: message_received_count} day: 2027-01-01, order_count: 22, order_amount: 6520.00, message_received_count:  [3-->] 4, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9020  session: 0x10cbd1370  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,613 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula message_pending_count} day: 2027-01-01, order_count: 22, order_amount: 6520.00, message_received_count:  [3-->] 4, message_processed_count: 2, message_rejected_count: 1, message_pending_count:  [0-->] 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9020  session: 0x10cbd1370  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,614 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 22, order_amount: 6520.00, message_received_count:  [3-->] 4, message_processed_count: 2, message_rejected_count: 1, message_pending_count:  [0-->] 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9020  session: 0x10cbd1370  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,614 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1370, at=09:23:34.614)   										 - 2027-01-01 09:23:34,614 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1370, at=09:23:34.617)   										 - 2027-01-01 09:23:34,617 - logic_logger - INFO
..OrderB2bMessage[79] {AfterFlush Event} id: 79, CreatedOn: 2027-01-01 09:23:34.610785, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824214599", "Notes": "message 1798824214605", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10ca00650  session: 0x10cbd1370  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:34,617 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867570, at=09:23:34.622) (sqlalchemy before_flush)			 - 2027-01-01 09:23:34,622 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: message 1798824214605, customer_id: 169, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba7d10  session: 0x10c867570  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:34,622 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: message 1798824214605, customer_id: 169, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba7d10  session: 0x10c867570  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:34,622 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: message 1798824214605, customer_id: 169, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7d10  session: 0x10c867570  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:34,622 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [22-->] 23, order_amount: 6520.00, message_received_count: 4, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b87e0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,623 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [22-->] 23, order_amount: 6520.00, message_received_count: 4, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b87e0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,623 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [22-->] 23, order_amount: 6520.00, message_received_count: 4, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b87e0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,623 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10c6ae3d0  session: 0x10c867570  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:34,623 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10c6ae3d0  session: 0x10c867570  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:34,623 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10c6ae3d0  session: 0x10c867570  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:34,623 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: message 1798824214605, customer_id: 169, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0-->] 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba7d10  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,623 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 23, order_amount:  [6520.00-->] 6610.0000000000, message_received_count: 4, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b87e0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,623 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 23, order_amount:  [6520.00-->] 6610.0000000000, message_received_count: 4, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b87e0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,623 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 23, order_amount:  [6520.00-->] 6610.0000000000, message_received_count: 4, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b87e0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,623 - logic_logger - INFO
......Customer[169] {Update - Adjusting customer: balance} id: 169, name: Test Customer 1798824214599, balance:  [0E-10-->] 90.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10d5e6a50  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,624 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867570, at=09:23:34.624)   										 - 2027-01-01 09:23:34,624 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867570, at=09:23:34.625)   										 - 2027-01-01 09:23:34,625 - logic_logger - INFO
..Order[255] {AfterFlush Event} id: 255, notes: message 1798824214605, customer_id: 169, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba7d10  session: 0x10c867570  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:34,625 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867570, at=09:23:34.625) (sqlalchemy before_flush)			 - 2027-01-01 09:23:34,625 - logic_logger - INFO
..OrderB2bMessage[79] {Update - client} id: 79, CreatedOn: 2027-01-01 09:23:34.610785, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824214599", "Notes": "message 1798824214605", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10d5e6cd0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,626 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: message_processed_count} day: 2027-01-01, order_count: 23, order_amount: 6610.0000000000, message_received_count: 4, message_processed_count:  [2-->] 3, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b87e0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,626 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula message_pending_count} day: 2027-01-01, order_count: 23, order_amount: 6610.0000000000, message_received_count: 4, message_processed_count:  [2-->] 3, message_rejected_count: 1, message_pending_count:  [1-->] 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b87e0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,626 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 23, order_amount: 6610.0000000000, message_received_count: 4, message_processed_count:  [2-->] 3, message_rejected_count: 1, message_pending_count:  [1-->] 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b87e0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,626 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867570, at=09:23:34.626)   										 - 2027-01-01 09:23:34,626 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867570, at=09:23:34.626)   										 - 2027-01-01 09:23:34,626 - logic_logger - INFO
..OrderB2bMessage[79] {AfterFlush Event} id: 79, CreatedOn: 2027-01-01 09:23:34.610785, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824214599", "Notes": "message 1798824214605", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10d5e6cd0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:34,626 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c8678a0, at=09:23:35.144, user=admin, request=PATCH /api/OrderB2bMessage/79) (sqlalchemy before_flush)			 - 2027-01-01 09:23:35,144 - logic_logger - INFO
..OrderB2bMessage[79] {Update - client} id: 79, CreatedOn: 2027-01-01 09:23:34.610785, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824214599", "Notes": "message 1798824214605", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed:  [True-->] False, error_text: None  row: 0x10cb3b550  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:35,145 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: message_processed_count} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count: 4, message_processed_count:  [3-->] 2, message_rejected_count: 1, message_pending_count: 0, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8890  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:35,145 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula message_pending_count} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count: 4, message_processed_count:  [3-->] 2, message_rejected_count: 1, message_pending_count:  [0-->] 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8890  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:35,145 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count: 4, message_processed_count:  [3-->] 2, message_rejected_count: 1, message_pending_count:  [0-->] 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8890  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:35,145 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8678a0, at=09:23:35.146, user=admin, request=PATCH /api/OrderB2bMessage/79)   										 - 2027-01-01 09:23:35,146 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8678a0, at=09:23:35.146, user=admin, request=PATCH /api/OrderB2bMessage/79)   										 - 2027-01-01 09:23:35,146 - logic_logger - INFO
..OrderB2bMessage[79] {AfterFlush Event} id: 79, CreatedOn: 2027-01-01 09:23:34.610785, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824214599", "Notes": "message 1798824214605", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed:  [True-->] False, error_text: None  row: 0x10cb3b550  session: 0x10c8678a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:35,146 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A rejected message is counted, and clearing its error makes it pending (live Kafka only) ✅ (1.2 s)
&emsp;  Scenario: A rejected message is counted, and clearing its error makes it pending (live Kafka only)  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And today's totals are noted  
&emsp;&emsp;    When an order message for an unknown customer is delivered live to topic order_b2b  
&emsp;&emsp;    Then the message is kept unprocessed with an error  
&emsp;&emsp;    And today's message counts rose by received 1, processed 0, rejected 1, pending 0  
&emsp;&emsp;    When the message error is cleared  
&emsp;&emsp;    Then today's message counts rose by received 1, processed 0, rejected 0, pending 1  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A rejected message is counted, and clearing its error makes it pending (live Kafka only)
```
  DailyFlow  
    1. Derive DailyFlow.message_received_count as Count(OrderB2bMessage Where  - None, insert_parent)  
    2. Derive DailyFlow.message_processed_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_processed_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    3. Derive DailyFlow.message_pending_count as Formula (1): Rule.formula(derive=models.DailyFlow.message_pend [...]  
    4. Derive DailyFlow.message_rejected_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_rejected_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
  OrderB2bMessage  
    5. RowEvent OrderB2bMessage._publish_order_b2b() name: order_b2b_publish  
```
**Logic Log** in Scenario: A rejected message is counted, and clearing its error makes it pending (live Kafka only) (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cbd0e20, at=09:23:35.495) (sqlalchemy before_flush)			 - 2027-01-01 09:23:35,495 - logic_logger - INFO
..OrderB2bMessage[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Unknown Partner 1798824215491", "Notes": "message 1798824215491", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10cb4ef50  session: 0x10cbd0e20  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:35,495 - logic_logger - INFO
..OrderB2bMessage[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2027-01-01 09:23:35.495661, CreatedOnDay: 2027-01-01, payload: {"Account": "Unknown Partner 1798824215491", "Notes": "message 1798824215491", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10cb4ef50  session: 0x10cbd0e20  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:35,495 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: message_received_count} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count:  [4-->] 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8f70  session: 0x10cbd0e20  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:35,496 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula message_pending_count} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count:  [4-->] 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count:  [1-->] 2, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8f70  session: 0x10cbd0e20  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:35,496 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count:  [4-->] 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count:  [1-->] 2, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8f70  session: 0x10cbd0e20  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:35,496 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd0e20, at=09:23:35.496)   										 - 2027-01-01 09:23:35,497 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd0e20, at=09:23:35.501)   										 - 2027-01-01 09:23:35,501 - logic_logger - INFO
..OrderB2bMessage[80] {AfterFlush Event} id: 80, CreatedOn: 2027-01-01 09:23:35.495661, CreatedOnDay: 2027-01-01, payload: {"Account": "Unknown Partner 1798824215491", "Notes": "message 1798824215491", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10cb4ef50  session: 0x10cbd0e20  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:35,501 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867460, at=09:23:35.505) (sqlalchemy before_flush)			 - 2027-01-01 09:23:35,505 - logic_logger - INFO
..OrderB2bMessage[80] {Update - client} id: 80, CreatedOn: 2027-01-01 09:23:35.495661, CreatedOnDay: 2027-01-01, payload: {"Account": "Unknown Partner 1798824215491", "Notes": "message 1798824215491", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [None-->] resolve_lookups: no Customer found for fk_col='customer_id' from source fields  row: 0x10c7f4150  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:35,505 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: message_rejected_count} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count: 5, message_processed_count: 2, message_rejected_count:  [1-->] 2, message_pending_count: 2, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9700  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:35,506 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula message_pending_count} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count: 5, message_processed_count: 2, message_rejected_count:  [1-->] 2, message_pending_count:  [2-->] 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9700  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:35,506 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count: 5, message_processed_count: 2, message_rejected_count:  [1-->] 2, message_pending_count:  [2-->] 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9700  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:35,506 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867460, at=09:23:35.506)   										 - 2027-01-01 09:23:35,506 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867460, at=09:23:35.506)   										 - 2027-01-01 09:23:35,507 - logic_logger - INFO
..OrderB2bMessage[80] {AfterFlush Event} id: 80, CreatedOn: 2027-01-01 09:23:35.495661, CreatedOnDay: 2027-01-01, payload: {"Account": "Unknown Partner 1798824215491", "Notes": "message 1798824215491", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [None-->] resolve_lookups: no Customer found for fk_col='customer_id' from source fields  row: 0x10c7f4150  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:35,507 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867570, at=09:23:36.348, user=admin, request=PATCH /api/OrderB2bMessage/80) (sqlalchemy before_flush)			 - 2027-01-01 09:23:36,349 - logic_logger - INFO
..OrderB2bMessage[80] {Update - client} id: 80, CreatedOn: 2027-01-01 09:23:35.495661, CreatedOnDay: 2027-01-01, payload: {"Account": "Unknown Partner 1798824215491", "Notes": "message 1798824215491", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [resolve_lookups: no Customer found for fk_col='customer_id' from source fields-->] None  row: 0x10c851050  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,349 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: message_rejected_count} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count: 5, message_processed_count: 2, message_rejected_count:  [2-->] 1, message_pending_count: 1, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b87e0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,349 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula message_pending_count} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count: 5, message_processed_count: 2, message_rejected_count:  [2-->] 1, message_pending_count:  [1-->] 2, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b87e0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,350 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count: 5, message_processed_count: 2, message_rejected_count:  [2-->] 1, message_pending_count:  [1-->] 2, request_received_count: 2, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b87e0  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,350 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867570, at=09:23:36.350, user=admin, request=PATCH /api/OrderB2bMessage/80)   										 - 2027-01-01 09:23:36,350 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867570, at=09:23:36.351, user=admin, request=PATCH /api/OrderB2bMessage/80)   										 - 2027-01-01 09:23:36,351 - logic_logger - INFO
..OrderB2bMessage[80] {AfterFlush Event} id: 80, CreatedOn: 2027-01-01 09:23:35.495661, CreatedOnDay: 2027-01-01, payload: {"Account": "Unknown Partner 1798824215491", "Notes": "message 1798824215491", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [resolve_lookups: no Customer found for fk_col='customer_id' from source fields-->] None  row: 0x10c851050  session: 0x10c867570  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,351 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Accepted and rejected requests are counted ✅ (0.36 s)
&emsp;  Scenario: Accepted and rejected requests are counted  
&emsp;&emsp;    Given a new customer with credit limit 400  
&emsp;&emsp;    And today's totals are noted  
&emsp;&emsp;    When a partner posts an order with 2 Gadget  
&emsp;&emsp;    And a partner posts an order with 1 Thingamajig  
&emsp;&emsp;    Then today's request counts rose by received 2, processed 1, rejected 1, pending 0  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Accepted and rejected requests are counted
```
  DailyFlow  
    1. Derive DailyFlow.request_received_count as Count(OrderB2bRequest Where  - None, insert_parent)  
    2. Derive DailyFlow.request_processed_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_processed_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    3. Derive DailyFlow.request_pending_count as Formula (2): Rule.formula(derive=models.DailyFlow.request_pend [...]  
    4. Derive DailyFlow.request_rejected_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_rejected_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    5. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    6. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Customer  
    7. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
    8. Constraint Customer.credit_limit_check  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    11. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    12. Derive Order.amount_total as Sum(Item.amount Where  - None)  
```
**Logic Log** in Scenario: Accepted and rejected requests are counted (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cbd1bf0, at=09:23:36.692, request=POST /api/OrderB2B/OrderB2B) (sqlalchemy before_flush)			 - 2027-01-01 09:23:36,692 - logic_logger - INFO
..OrderB2bRequest[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1798824216680", "Notes": "partner order 1798824216691", "Items": [{"Name": "Gadget", "QuantityOrdered": 2}]}, is_processed: False, error_text: None  row: 0x10cb3b650  session: 0x10cbd1bf0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,692 - logic_logger - INFO
..OrderB2bRequest[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2027-01-01 09:23:36.692490, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824216680", "Notes": "partner order 1798824216691", "Items": [{"Name": "Gadget", "QuantityOrdered": 2}]}, is_processed: False, error_text: None  row: 0x10cb3b650  session: 0x10cbd1bf0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,692 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: request_received_count} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count:  [2-->] 3, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8730  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,693 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count:  [2-->] 3, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b8730  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,693 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula request_pending_count} day: 2027-01-01, order_count: 23, order_amount: 6610.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count:  [2-->] 3, request_processed_count: 1, request_rejected_count: 1, request_pending_count:  [0-->] 1  row: 0x10d5b8730  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,693 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1bf0, at=09:23:36.693, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:36,693 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1bf0, at=09:23:36.693, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:36,693 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd1bf0, at=09:23:36.697, request=POST /api/OrderB2B/OrderB2B) (sqlalchemy before_flush)			 - 2027-01-01 09:23:36,697 - logic_logger - INFO
..Product[1] {Update - client} id: 1, name: Gadget, count_suppliers: 0, unit_price: 150.0000000000  row: 0x10d592740  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,697 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: partner order 1798824216691, customer_id: 171, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10d624a70  session: 0x10cbd1bf0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,697 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: partner order 1798824216691, customer_id: 171, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10d624a70  session: 0x10cbd1bf0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,697 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: partner order 1798824216691, customer_id: 171, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10d624a70  session: 0x10cbd1bf0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,697 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [23-->] 24, order_amount: 6610.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 3, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b8730  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,698 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [23-->] 24, order_amount: 6610.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 3, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b8730  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,698 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [23-->] 24, order_amount: 6610.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 3, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b8730  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,698 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: None, quantity: 2, amount: None, unit_price: None  row: 0x10d5e5fd0  session: 0x10cbd1bf0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,698 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: None, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10d5e5fd0  session: 0x10cbd1bf0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,698 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: None, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10d5e5fd0  session: 0x10cbd1bf0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,698 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: partner order 1798824216691, customer_id: 171, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0-->] 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10d624a70  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,698 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 24, order_amount:  [6610.00-->] 6910.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 3, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b8730  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,698 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 24, order_amount:  [6610.00-->] 6910.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 3, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b8730  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,698 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 24, order_amount:  [6610.00-->] 6910.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 3, request_processed_count: 1, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b8730  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,698 - logic_logger - INFO
......Customer[171] {Update - Adjusting customer: balance} id: 171, name: Test Customer 1798824216680, balance:  [0E-10-->] 300.0000000000, credit_limit: 400.0000000000, email: None, email_opt_out: None  row: 0x10ca3cbd0  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,699 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1bf0, at=09:23:36.699, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:36,699 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1bf0, at=09:23:36.699, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:36,700 - logic_logger - INFO
..Order[256] {AfterFlush Event} id: 256, notes: partner order 1798824216691, customer_id: 171, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay: 2027-01-01  row: 0x10d624a70  session: 0x10cbd1bf0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,700 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd1bf0, at=09:23:36.700, request=POST /api/OrderB2B/OrderB2B) (sqlalchemy before_flush)			 - 2027-01-01 09:23:36,700 - logic_logger - INFO
..OrderB2bRequest[87] {Update - client} id: 87, CreatedOn: 2027-01-01 09:23:36.692490, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824216680", "Notes": "partner order 1798824216691", "Items": [{"Name": "Gadget", "QuantityOrdered": 2}]}, is_processed:  [False-->] True, error_text: None  row: 0x10cb3b650  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,700 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: request_processed_count} day: 2027-01-01, order_count: 24, order_amount: 6910.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 3, request_processed_count:  [1-->] 2, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b8730  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,701 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 24, order_amount: 6910.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 3, request_processed_count:  [1-->] 2, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b8730  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,701 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula request_pending_count} day: 2027-01-01, order_count: 24, order_amount: 6910.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 3, request_processed_count:  [1-->] 2, request_rejected_count: 1, request_pending_count:  [1-->] 0  row: 0x10d5b8730  session: 0x10cbd1bf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,701 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd1bf0, at=09:23:36.701, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:36,701 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd1bf0, at=09:23:36.701, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:36,701 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c866be0, at=09:23:36.707, request=POST /api/OrderB2B/OrderB2B) (sqlalchemy before_flush)			 - 2027-01-01 09:23:36,707 - logic_logger - INFO
..OrderB2bRequest[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1798824216680", "Notes": "partner order 1798824216706", "Items": [{"Name": "Thingamajig", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10cb3b4d0  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,707 - logic_logger - INFO
..OrderB2bRequest[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2027-01-01 09:23:36.707549, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824216680", "Notes": "partner order 1798824216706", "Items": [{"Name": "Thingamajig", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10cb3b4d0  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,707 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: request_received_count} day: 2027-01-01, order_count: 24, order_amount: 6910.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count:  [3-->] 4, request_processed_count: 2, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9700  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,707 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 24, order_amount: 6910.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count:  [3-->] 4, request_processed_count: 2, request_rejected_count: 1, request_pending_count: 0  row: 0x10d5b9700  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,708 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula request_pending_count} day: 2027-01-01, order_count: 24, order_amount: 6910.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count:  [3-->] 4, request_processed_count: 2, request_rejected_count: 1, request_pending_count:  [0-->] 1  row: 0x10d5b9700  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,708 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c866be0, at=09:23:36.708, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:36,708 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c866be0, at=09:23:36.708, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:36,708 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c866be0, at=09:23:36.711, request=POST /api/OrderB2B/OrderB2B) (sqlalchemy before_flush)			 - 2027-01-01 09:23:36,711 - logic_logger - INFO
..Product[3] {Update - client} id: 3, name: Thingamajig, count_suppliers: 0, unit_price: 5075.0000000000  row: 0x10d5938c0  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,711 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: partner order 1798824216706, customer_id: 171, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10d624320  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,711 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: partner order 1798824216706, customer_id: 171, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10d624320  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,711 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: partner order 1798824216706, customer_id: 171, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10d624320  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,711 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [24-->] 25, order_amount: 6910.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 4, request_processed_count: 2, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b9700  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,711 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [24-->] 25, order_amount: 6910.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 4, request_processed_count: 2, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b9700  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,711 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [24-->] 25, order_amount: 6910.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 4, request_processed_count: 2, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b9700  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,711 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: None  row: 0x10ca3cad0  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,711 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: 5075.0000000000  row: 0x10ca3cad0  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,712 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: None, quantity: 1, amount: 5075.0000000000, unit_price: 5075.0000000000  row: 0x10ca3cad0  session: 0x10c866be0  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:36,712 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: partner order 1798824216706, customer_id: 171, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0-->] 5075.0000000000, CreatedOnDay: 2027-01-01  row: 0x10d624320  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,712 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 25, order_amount:  [6910.00-->] 11985.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 4, request_processed_count: 2, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b9700  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,712 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 25, order_amount:  [6910.00-->] 11985.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 4, request_processed_count: 2, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b9700  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,712 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 25, order_amount:  [6910.00-->] 11985.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 4, request_processed_count: 2, request_rejected_count: 1, request_pending_count: 1  row: 0x10d5b9700  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,712 - logic_logger - INFO
......Customer[171] {Update - Adjusting customer: balance} id: 171, name: Test Customer 1798824216680, balance:  [300.0000000000-->] 5375.0000000000, credit_limit: 400.0000000000, email: None, email_opt_out: None  row: 0x10d562950  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,712 - logic_logger - INFO
......Customer[171] {Constraint Failure (Customer.credit_limit_check): balance (5375.0000000000) exceeds credit (400.0000000000)} id: 171, name: Test Customer 1798824216680, balance:  [300.0000000000-->] 5375.0000000000, credit_limit: 400.0000000000, email: None, email_opt_out: None  row: 0x10d562950  session: 0x10c866be0  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:36,712 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A request set back to not processed is pending ✅ (0.36 s)
&emsp;  Scenario: A request set back to not processed is pending  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    And a partner posts an order with 1 Widget  
&emsp;&emsp;    And today's totals are noted  
&emsp;&emsp;    When the partner request is set back to not processed  
&emsp;&emsp;    Then today's request counts rose by received 0, processed -1, rejected 0, pending 1  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A request set back to not processed is pending
```
  DailyFlow  
    1. Derive DailyFlow.request_received_count as Count(OrderB2bRequest Where  - None, insert_parent)  
    2. Derive DailyFlow.request_processed_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_processed_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    3. Derive DailyFlow.request_pending_count as Formula (2): Rule.formula(derive=models.DailyFlow.request_pend [...]  
    4. Derive DailyFlow.request_rejected_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_rejected_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    5. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    6. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Customer  
    7. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Item  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    9. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    10. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    11. Derive Order.amount_total as Sum(Item.amount Where  - None)  
```
**Logic Log** in Scenario: A request set back to not processed is pending (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10cbd2690, at=09:23:37.044, request=POST /api/OrderB2B/OrderB2B) (sqlalchemy before_flush)			 - 2027-01-01 09:23:37,044 - logic_logger - INFO
..OrderB2bRequest[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1798824217038", "Notes": "partner order 1798824217042", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10cb4f750  session: 0x10cbd2690  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,044 - logic_logger - INFO
..OrderB2bRequest[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2027-01-01 09:23:37.044284, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824217038", "Notes": "partner order 1798824217042", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10cb4f750  session: 0x10cbd2690  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,044 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: request_received_count} day: 2027-01-01, order_count: 24, order_amount: 6910.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count:  [4-->] 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 0  row: 0x10d5b9180  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,044 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 24, order_amount: 6910.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count:  [4-->] 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 0  row: 0x10d5b9180  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,044 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula request_pending_count} day: 2027-01-01, order_count: 24, order_amount: 6910.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count:  [4-->] 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count:  [0-->] 1  row: 0x10d5b9180  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,044 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd2690, at=09:23:37.045, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:37,045 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd2690, at=09:23:37.045, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:37,045 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd2690, at=09:23:37.049, request=POST /api/OrderB2B/OrderB2B) (sqlalchemy before_flush)			 - 2027-01-01 09:23:37,049 - logic_logger - INFO
..Product[2] {Update - client} id: 2, name: Widget, count_suppliers: 0, unit_price: 90.0000000000  row: 0x10c82ea50  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,049 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: partner order 1798824217042, customer_id: 172, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10d625010  session: 0x10cbd2690  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,049 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: partner order 1798824217042, customer_id: 172, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10d625010  session: 0x10cbd2690  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,050 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: partner order 1798824217042, customer_id: 172, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10d625010  session: 0x10cbd2690  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,050 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [24-->] 25, order_amount: 6910.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10c872db0  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,050 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [24-->] 25, order_amount: 6910.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10c872db0  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,050 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [24-->] 25, order_amount: 6910.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10c872db0  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,050 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: None  row: 0x10cb4f6d0  session: 0x10cbd2690  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,050 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10cb4f6d0  session: 0x10cbd2690  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,050 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: None, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10cb4f6d0  session: 0x10cbd2690  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,050 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: partner order 1798824217042, customer_id: 172, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0-->] 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10d625010  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,050 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 25, order_amount:  [6910.00-->] 7000.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10c872db0  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,051 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 25, order_amount:  [6910.00-->] 7000.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10c872db0  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,051 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 25, order_amount:  [6910.00-->] 7000.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10c872db0  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,051 - logic_logger - INFO
......Customer[172] {Update - Adjusting customer: balance} id: 172, name: Test Customer 1798824217038, balance:  [0E-10-->] 90.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10d563ed0  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,051 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd2690, at=09:23:37.051, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:37,051 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd2690, at=09:23:37.052, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:37,052 - logic_logger - INFO
..Order[257] {AfterFlush Event} id: 257, notes: partner order 1798824217042, customer_id: 172, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10d625010  session: 0x10cbd2690  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,052 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd2690, at=09:23:37.053, request=POST /api/OrderB2B/OrderB2B) (sqlalchemy before_flush)			 - 2027-01-01 09:23:37,053 - logic_logger - INFO
..OrderB2bRequest[89] {Update - client} id: 89, CreatedOn: 2027-01-01 09:23:37.044284, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824217038", "Notes": "partner order 1798824217042", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10cb4f750  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,053 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: request_processed_count} day: 2027-01-01, order_count: 25, order_amount: 7000.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count:  [2-->] 3, request_rejected_count: 2, request_pending_count: 1  row: 0x10c872db0  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,053 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 25, order_amount: 7000.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count:  [2-->] 3, request_rejected_count: 2, request_pending_count: 1  row: 0x10c872db0  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,053 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula request_pending_count} day: 2027-01-01, order_count: 25, order_amount: 7000.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count:  [2-->] 3, request_rejected_count: 2, request_pending_count:  [1-->] 0  row: 0x10c872db0  session: 0x10cbd2690  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,053 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd2690, at=09:23:37.053, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:37,053 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd2690, at=09:23:37.053, request=POST /api/OrderB2B/OrderB2B)   										 - 2027-01-01 09:23:37,053 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c867460, at=09:23:37.064, user=admin, request=PATCH /api/OrderB2bRequest/89) (sqlalchemy before_flush)			 - 2027-01-01 09:23:37,064 - logic_logger - INFO
..OrderB2bRequest[89] {Update - client} id: 89, CreatedOn: 2027-01-01 09:23:37.044284, CreatedOnDay: 2027-01-01, payload: {"Account": "Test Customer 1798824217038", "Notes": "partner order 1798824217042", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed:  [True-->] False, error_text: None  row: 0x10cbbc450  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,064 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: request_processed_count} day: 2027-01-01, order_count: 25, order_amount: 7000.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count:  [3-->] 2, request_rejected_count: 2, request_pending_count: 0  row: 0x10d5b85d0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,065 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 25, order_amount: 7000.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count:  [3-->] 2, request_rejected_count: 2, request_pending_count: 0  row: 0x10d5b85d0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,065 - logic_logger - INFO
....DailyFlow[2027-01-01] {Formula request_pending_count} day: 2027-01-01, order_count: 25, order_amount: 7000.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count:  [3-->] 2, request_rejected_count: 2, request_pending_count:  [0-->] 1  row: 0x10d5b85d0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,065 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867460, at=09:23:37.065, user=admin, request=PATCH /api/OrderB2bRequest/89)   										 - 2027-01-01 09:23:37,065 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867460, at=09:23:37.065, user=admin, request=PATCH /api/OrderB2bRequest/89)   										 - 2027-01-01 09:23:37,065 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: The dashboard charts the last 30 days ✅ (0.02 s)
&emsp;  Scenario: The dashboard charts the last 30 days  
&emsp;&emsp;    Given a new customer with credit limit 2000  
&emsp;&emsp;    Then the dashboard charts answer  

_No rules fired in this scenario's logic log._

&nbsp;
&nbsp;

### Feature: Row-Level Security  

&nbsp;
&nbsp;

#### Scenario: Sales sees customers with a high credit limit ✅ (0.04 s)
&emsp;  Scenario: Sales sees customers with a high credit limit  
&emsp;&emsp;    Given a new customer with credit limit 3000  
&emsp;&emsp;    Then a sales user can see the customer  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Sales sees customers with a high credit limit
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Sales sees customers with a high credit limit (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c867460, at=09:23:37.462, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:37,462 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824217461, customer_id: 175, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba7410  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,462 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824217461, customer_id: 175, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba7410  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,462 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824217461, customer_id: 175, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7410  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,462 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [25-->] 26, order_amount: 7000.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10d5b85d0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,463 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [25-->] 26, order_amount: 7000.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10d5b85d0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,463 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [25-->] 26, order_amount: 7000.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10d5b85d0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,463 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867460, at=09:23:37.463, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:37,463 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867460, at=09:23:37.464, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:37,464 - logic_logger - INFO
..Order[258] {AfterFlush Event} id: 258, notes: test order 1798824217461, customer_id: 175, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7410  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,464 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd2470, at=09:23:37.467, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:37,467 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 258, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10d561150  session: 0x10cbd2470  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,467 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 258, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10d561150  session: 0x10cbd2470  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,468 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 258, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10d561150  session: 0x10cbd2470  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,468 - logic_logger - INFO
....Order[258] {Update - Adjusting order: amount_total} id: 258, notes: test order 1798824217461, customer_id: 175, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6f00  session: 0x10cbd2470  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,468 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 26, order_amount:  [7000.00-->] 7090.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10d5b81b0  session: 0x10cbd2470  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,468 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 26, order_amount:  [7000.00-->] 7090.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10d5b81b0  session: 0x10cbd2470  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,468 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 26, order_amount:  [7000.00-->] 7090.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10d5b81b0  session: 0x10cbd2470  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,468 - logic_logger - INFO
......Customer[175] {Update - Adjusting customer: balance} id: 175, name: Test Customer 1798824217457, balance:  [0E-10-->] 90.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10d600b50  session: 0x10cbd2470  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,469 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd2470, at=09:23:37.469, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:37,469 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd2470, at=09:23:37.470, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:37,470 - logic_logger - INFO
....Order[258] {AfterFlush Event} id: 258, notes: test order 1798824217461, customer_id: 175, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6f00  session: 0x10cbd2470  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,470 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales sees customers with a balance ✅ (0.02 s)
&emsp;  Scenario: Sales sees customers with a balance  
&emsp;&emsp;    Given a new customer with credit limit 1000  
&emsp;&emsp;    And an unshipped order with 1 Widget  
&emsp;&emsp;    Then a sales user can see the customer  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Sales sees customers with a balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  DailyFlow  
    2. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Sales sees customers with a balance (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c867460, at=09:23:37.462, user=admin, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:37,462 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1798824217461, customer_id: 175, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10cba7410  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,462 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1798824217461, customer_id: 175, CreatedOn: 2027-01-01, date_shipped: None, amount_total: None, CreatedOnDay: 2027-01-01  row: 0x10cba7410  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,462 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1798824217461, customer_id: 175, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7410  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,462 - logic_logger - INFO
....DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_count} day: 2027-01-01, order_count:  [25-->] 26, order_amount: 7000.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10d5b85d0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,463 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count:  [25-->] 26, order_amount: 7000.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10d5b85d0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,463 - logic_logger - INFO
....DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count:  [25-->] 26, order_amount: 7000.00, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10d5b85d0  session: 0x10c867460  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,463 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c867460, at=09:23:37.463, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:37,463 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c867460, at=09:23:37.464, user=admin, request=POST /api/Order/)   										 - 2027-01-01 09:23:37,464 - logic_logger - INFO
..Order[258] {AfterFlush Event} id: 258, notes: test order 1798824217461, customer_id: 175, CreatedOn: 2027-01-01, date_shipped: None, amount_total: 0, CreatedOnDay: 2027-01-01  row: 0x10cba7410  session: 0x10c867460  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,464 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10cbd2470, at=09:23:37.467, user=admin, request=POST /api/Item/) (sqlalchemy before_flush)			 - 2027-01-01 09:23:37,467 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 258, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10d561150  session: 0x10cbd2470  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,467 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 258, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10d561150  session: 0x10cbd2470  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,468 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 258, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10d561150  session: 0x10cbd2470  ins_upd_dlt: ins, initial: ins - 2027-01-01 09:23:37,468 - logic_logger - INFO
....Order[258] {Update - Adjusting order: amount_total} id: 258, notes: test order 1798824217461, customer_id: 175, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6f00  session: 0x10cbd2470  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,468 - logic_logger - INFO
......DailyFlow[2027-01-01] {Update - Adjusting daily_flow: order_amount} day: 2027-01-01, order_count: 26, order_amount:  [7000.00-->] 7090.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10d5b81b0  session: 0x10cbd2470  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,468 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2027-01-01, order_count: 26, order_amount:  [7000.00-->] 7090.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10d5b81b0  session: 0x10cbd2470  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,468 - logic_logger - INFO
......DailyFlow[2027-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2027-01-01, order_count: 26, order_amount:  [7000.00-->] 7090.0000000000, message_received_count: 5, message_processed_count: 2, message_rejected_count: 1, message_pending_count: 2, request_received_count: 5, request_processed_count: 2, request_rejected_count: 2, request_pending_count: 1  row: 0x10d5b81b0  session: 0x10cbd2470  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,468 - logic_logger - INFO
......Customer[175] {Update - Adjusting customer: balance} id: 175, name: Test Customer 1798824217457, balance:  [0E-10-->] 90.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10d600b50  session: 0x10cbd2470  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,469 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10cbd2470, at=09:23:37.469, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:37,469 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10cbd2470, at=09:23:37.470, user=admin, request=POST /api/Item/)   										 - 2027-01-01 09:23:37,470 - logic_logger - INFO
....Order[258] {AfterFlush Event} id: 258, notes: test order 1798824217461, customer_id: 175, CreatedOn: 2027-01-01, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, CreatedOnDay: 2027-01-01  row: 0x10cba6f00  session: 0x10cbd2470  ins_upd_dlt: upd, initial: upd - 2027-01-01 09:23:37,470 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales does not see low-limit customers with no balance ✅ (0.01 s)
&emsp;  Scenario: Sales does not see low-limit customers with no balance  
&emsp;&emsp;    Given a new customer with credit limit 1000  
&emsp;&emsp;    Then a sales user cannot see the customer  

_No rules fired in this scenario's logic log._
&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/samples/basic_demo_eai/test/api_logic_server_behave/behave_run.py completed at January 01, 2027 09:23:37  
Behave run time: 7.161 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | January 01, 2027 09:24 |
| Generator | `requirements_traceability_report.py` 2.42 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 327c8cc6bec2) |
| Tests last ran | January 01, 2027 09:23 |
| Project | basic_demo_eai |
| Project created | December 20, 2026 16:32:26 |
| Requirement files read | `docs/requirements/check_credit/requirements.md` (sha256 e1bb6df8)<br>`docs/requirements/demo_eai/requirements.md` (sha256 b3365025)<br>`docs/requirements/order_b2b_consume/requirements.md` (sha256 c0df187d)<br>`docs/requirements/order_flow_dashboard/requirements.md` (sha256 84fa5a9b)<br>`docs/requirements/shipping_notification/requirements.md` (sha256 ac337b4b) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

