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


**Project:** basic_demo_eai &nbsp;|&nbsp; **Generated:** December 20, 2026 16:58 &nbsp;|&nbsp; **Rules:** 18 &nbsp;|&nbsp; **Test scenarios:** 33 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.42

**Last test run:** December 20, 2026 16:58, took 7.1 s (0m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 6 requirements implemented; all tested; all 33 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 33 passed, 0 failed (December 20, 2026 16:58, 0m ago); took 7.1 s |
| Rules | 18 (15 declarative, 3 Python events) |
| Rule coverage | 17 of 18 rules ran in tests; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **4 to review** 🔴, 14 FYI 🟡: the assumptions the AI made beyond the requirements ([demo_eai/ad-libs.md](demo_eai/ad-libs.md)) |
| Security | enabled (Keycloak provider); 11 roles, 1 row-level grant |
| Messages and APIs | 2 Kafka topics in, 2 out; 5 HTTP endpoints |
| Kafka | live (localhost:9092): subscribe tested through the broker; outbound messages checked in the log |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._



&nbsp;

### What flows in and out

```mermaid
flowchart LR
    sys[["basic_demo_eai<br/>18 rules, enforced at every commit"]]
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
| Test results (last run) | ✅ 33 passed, 0 failed; took 7.1 s |
| Scenarios with a logic log | 31 of 33 |
| Rules seen in at least one scenario's log | 17 of 18 (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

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
| §1 Business Logic — Check Credit | [logic/logic_discovery/check_credit.py](../../logic/logic_discovery/check_credit.py) | 5 | ✅ 13 scenarios: 13 passed |
| §2 B2B API — Accept orders from external partners | [api/api_discovery/order_b2b_service.py](../../api/api_discovery/order_b2b_service.py) | 0 | ✅ 2 scenarios: 2 passed |
| §3 Kafka Subscribe — Inbound orders from sales channel | [logic/logic_discovery/order_b2b_consume.py](../../logic/logic_discovery/order_b2b_consume.py)<br>[integration/kafka/kafka_subscribe_discovery/order_b2b.py](../../integration/kafka/kafka_subscribe_discovery/order_b2b.py)<br>[integration/OrderB2BMessageMapper.py](../../integration/OrderB2BMessageMapper.py)<br>[api/api_discovery/order_b2b_kafka_consume_debug.py](../../api/api_discovery/order_b2b_kafka_consume_debug.py) | 1 | ✅ 2 scenarios: 2 passed |
| §4 Kafka Publish — Notify shipping on dispatch | [logic/logic_discovery/shipping_notification.py](../../logic/logic_discovery/shipping_notification.py)<br>[integration/kafka/kafka_publish_discovery/order_shipping.py](../../integration/kafka/kafka_publish_discovery/order_shipping.py) | 1 | ✅ 3 scenarios: 3 passed |
| §5 Security | [security/declare_security.py](../../security/declare_security.py) | 0 | ✅ 3 scenarios: 3 passed |
| §6 Operations Dashboard — Order flow | [logic/logic_discovery/order_flow_dashboard.py](../../logic/logic_discovery/order_flow_dashboard.py)<br>[logic/logic_discovery/system/all_classes_stamping.py](../../logic/logic_discovery/system/all_classes_stamping.py)<br>[api/api_discovery/dashboard_services.py](../../api/api_discovery/dashboard_services.py) | 11 | ✅ 10 scenarios: 10 passed |

</details>



&nbsp;

### Rule coverage by tests

**17 of 18 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `Item.unit_price = copy of Product.unit_price` | §1 Business Logic — Check Credit | 27: Partner order is accepted and priced by the rules; Partner order over the credit limit is rejected; Order within the credit limit is accepted; +24 more |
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
| `DailyFlow.message_pending_count = (message_received_count or 0) - (message_processed_count or 0) - (message_rejected_count or 0)` | §6 Operations Dashboard — Order flow | 5: Order message for a known customer creates the order; Order message for an unknown customer is kept with its error (live Kafka only); A processed message is counted; +2 more |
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

**18 rules implement these requirements** (15 declarative, 3 Python events).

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

Tests: ✅ 13 scenarios: 13 passed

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
5. constraint: `Customer`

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

**✅ 33 scenarios: 33 passed, 0 failed; took 7.1 s** (from the last run, `logs/behave.log`).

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
- B2B Order Integration
- Kafka Subscribe Order Integration
- Kafka Publish Shipping Notification
- Row-Level Security
- Order Flow Dashboard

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
<summary>Show the 33 scenarios, each with the rules it ran and its logic log</summary>


&nbsp;
&nbsp;

### Feature: B2B Order Integration  

&nbsp;
&nbsp;

#### Scenario: Partner order is accepted and priced by the rules ✅ (0.06 s)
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
    1. Derive DailyFlow.request_rejected_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_rejected_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    2. Derive DailyFlow.request_received_count as Count(OrderB2bRequest Where  - None, insert_parent)  
    3. Derive DailyFlow.request_pending_count as Formula (2): Rule.formula(derive=models.DailyFlow.request_pend [...]  
    4. Derive DailyFlow.request_processed_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_processed_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    5. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    6. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Customer  
    7. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Item  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    9. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. RowEvent Order.send_row_to_kafka() name: shipping_publish  
```
**Logic Log** in Scenario: Partner order is accepted and priced by the rules (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3c8b90) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,773 - logic_logger - INFO
..OrderB2bRequest[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1797814722737", "Notes": "partner order 1797814722772", "Items": [{"Name": "Widget", "QuantityOrdered": 2}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a302250  session: 0x10a3c8b90  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,774 - logic_logger - INFO
..OrderB2bRequest[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2026-12-20 16:58:42.774075, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814722737", "Notes": "partner order 1797814722772", "Items": [{"Name": "Widget", "QuantityOrdered": 2}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a302250  session: 0x10a3c8b90  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,774 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: request_received_count} day: 2026-12-20, order_count: 78, order_amount: 21540.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count:  [18-->] 19, request_processed_count: 7, request_rejected_count: 8, request_pending_count: 3  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,774 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 78, order_amount: 21540.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count:  [18-->] 19, request_processed_count: 7, request_rejected_count: 8, request_pending_count: 3  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,774 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula request_pending_count} day: 2026-12-20, order_count: 78, order_amount: 21540.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count:  [18-->] 19, request_processed_count: 7, request_rejected_count: 8, request_pending_count:  [3-->] 4  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,774 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3c8b90)   										 - 2026-12-20 16:58:42,775 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3c8b90)   										 - 2026-12-20 16:58:42,776 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3c8b90) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,779 - logic_logger - INFO
..Product[1] {Update - client} id: 1, name: Gadget, count_suppliers: 0, unit_price: 150.0000000000  row: 0x10a3bfa10  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,779 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: partner order 1797814722772, customer_id: 108, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a193a40  session: 0x10a3c8b90  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,779 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: partner order 1797814722772, customer_id: 108, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a193a40  session: 0x10a3c8b90  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,780 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: partner order 1797814722772, customer_id: 108, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a193a40  session: 0x10a3c8b90  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,780 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [78-->] 79, order_amount: 21540.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 19, request_processed_count: 7, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,780 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [78-->] 79, order_amount: 21540.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 19, request_processed_count: 7, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,780 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [78-->] 79, order_amount: 21540.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 19, request_processed_count: 7, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,780 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x109fa2f50  session: 0x10a3c8b90  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,780 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x109fa2f50  session: 0x10a3c8b90  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,780 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x109fa2f50  session: 0x10a3c8b90  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,780 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: partner order 1797814722772, customer_id: 108, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0-->] 180.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a193a40  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,780 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 79, order_amount:  [21540.00-->] 21720.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 19, request_processed_count: 7, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,781 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 79, order_amount:  [21540.00-->] 21720.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 19, request_processed_count: 7, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,781 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 79, order_amount:  [21540.00-->] 21720.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 19, request_processed_count: 7, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,781 - logic_logger - INFO
......Customer[108] {Update - Adjusting customer: balance} id: 108, name: Test Customer 1797814722737, balance:  [0E-10-->] 180.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a29e250  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,781 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: None  row: 0x10a20ae50  session: 0x10a3c8b90  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,781 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: 150.0000000000  row: 0x10a20ae50  session: 0x10a3c8b90  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,781 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: None, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000  row: 0x10a20ae50  session: 0x10a3c8b90  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,781 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: partner order 1797814722772, customer_id: 108, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [180.0000000000-->] 330.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a193a40  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,781 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 79, order_amount:  [21720.0000000000-->] 21870.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 19, request_processed_count: 7, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,781 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 79, order_amount:  [21720.0000000000-->] 21870.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 19, request_processed_count: 7, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,781 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 79, order_amount:  [21720.0000000000-->] 21870.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 19, request_processed_count: 7, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,781 - logic_logger - INFO
......Customer[108] {Update - Adjusting customer: balance} id: 108, name: Test Customer 1797814722737, balance:  [180.0000000000-->] 330.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a29e250  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,781 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3c8b90)   										 - 2026-12-20 16:58:42,781 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3c8b90)   										 - 2026-12-20 16:58:42,782 - logic_logger - INFO
..Order[202] {AfterFlush Event} id: 202, notes: partner order 1797814722772, customer_id: 108, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 330.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a193a40  session: 0x10a3c8b90  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,782 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3c8b90) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,783 - logic_logger - INFO
..OrderB2bRequest[80] {Update - client} id: 80, CreatedOn: 2026-12-20 16:58:42.774075, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814722737", "Notes": "partner order 1797814722772", "Items": [{"Name": "Widget", "QuantityOrdered": 2}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10a302250  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,783 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: request_processed_count} day: 2026-12-20, order_count: 79, order_amount: 21870.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 19, request_processed_count:  [7-->] 8, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,783 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 79, order_amount: 21870.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 19, request_processed_count:  [7-->] 8, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,783 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula request_pending_count} day: 2026-12-20, order_count: 79, order_amount: 21870.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 19, request_processed_count:  [7-->] 8, request_rejected_count: 8, request_pending_count:  [4-->] 3  row: 0x10a38caa0  session: 0x10a3c8b90  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,783 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3c8b90)   										 - 2026-12-20 16:58:42,783 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3c8b90)   										 - 2026-12-20 16:58:42,784 - logic_logger - INFO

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
    1. Derive DailyFlow.request_rejected_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_rejected_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    2. Derive DailyFlow.request_received_count as Count(OrderB2bRequest Where  - None, insert_parent)  
    3. Derive DailyFlow.request_pending_count as Formula (2): Rule.formula(derive=models.DailyFlow.request_pend [...]  
    4. Derive DailyFlow.request_processed_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_processed_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    5. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    6. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Customer  
    7. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
    8. Constraint Customer.credit_limit_check  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    11. Derive Order.amount_total as Sum(Item.amount Where  - None)  
```
**Logic Log** in Scenario: Partner order over the credit limit is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a2f10) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,799 - logic_logger - INFO
..OrderB2bRequest[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1797814722795", "Notes": "partner order 1797814722798", "Items": [{"Name": "Thingamajig", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x109fa2f50  session: 0x10a3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,799 - logic_logger - INFO
..OrderB2bRequest[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2026-12-20 16:58:42.799194, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814722795", "Notes": "partner order 1797814722798", "Items": [{"Name": "Thingamajig", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x109fa2f50  session: 0x10a3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,799 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: request_received_count} day: 2026-12-20, order_count: 79, order_amount: 21870.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count:  [19-->] 20, request_processed_count: 8, request_rejected_count: 8, request_pending_count: 3  row: 0x10a38cc00  session: 0x10a3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,799 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 79, order_amount: 21870.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count:  [19-->] 20, request_processed_count: 8, request_rejected_count: 8, request_pending_count: 3  row: 0x10a38cc00  session: 0x10a3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,799 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula request_pending_count} day: 2026-12-20, order_count: 79, order_amount: 21870.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count:  [19-->] 20, request_processed_count: 8, request_rejected_count: 8, request_pending_count:  [3-->] 4  row: 0x10a38cc00  session: 0x10a3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,799 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2f10)   										 - 2026-12-20 16:58:42,799 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2f10)   										 - 2026-12-20 16:58:42,800 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2f10) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,801 - logic_logger - INFO
..Product[3] {Update - client} id: 3, name: Thingamajig, count_suppliers: 0, unit_price: 5075.0000000000  row: 0x10a550e50  session: 0x10a3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,801 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: partner order 1797814722798, customer_id: 109, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a3e1e20  session: 0x10a3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,801 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: partner order 1797814722798, customer_id: 109, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a3e1e20  session: 0x10a3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,802 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: partner order 1797814722798, customer_id: 109, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a3e1e20  session: 0x10a3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,802 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [79-->] 80, order_amount: 21870.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38cc00  session: 0x10a3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,802 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [79-->] 80, order_amount: 21870.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38cc00  session: 0x10a3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,802 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [79-->] 80, order_amount: 21870.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38cc00  session: 0x10a3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,802 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: None  row: 0x10a1c3950  session: 0x10a3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,802 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: 5075.0000000000  row: 0x10a1c3950  session: 0x10a3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,802 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: None, quantity: 1, amount: 5075.0000000000, unit_price: 5075.0000000000  row: 0x10a1c3950  session: 0x10a3a2f10  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,802 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: partner order 1797814722798, customer_id: 109, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0-->] 5075.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a3e1e20  session: 0x10a3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,802 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 80, order_amount:  [21870.00-->] 26945.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38cc00  session: 0x10a3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,802 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 80, order_amount:  [21870.00-->] 26945.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38cc00  session: 0x10a3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,802 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 80, order_amount:  [21870.00-->] 26945.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 8, request_pending_count: 4  row: 0x10a38cc00  session: 0x10a3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,802 - logic_logger - INFO
......Customer[109] {Update - Adjusting customer: balance} id: 109, name: Test Customer 1797814722795, balance:  [0E-10-->] 5075.0000000000, credit_limit: 100.0000000000, email: None, email_opt_out: None  row: 0x10a363850  session: 0x10a3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,802 - logic_logger - INFO
......Customer[109] {Constraint Failure (Customer.credit_limit_check): balance (5075.0000000000) exceeds credit (100.0000000000)} id: 109, name: Test Customer 1797814722795, balance:  [0E-10-->] 5075.0000000000, credit_limit: 100.0000000000, email: None, email_opt_out: None  row: 0x10a363850  session: 0x10a3a2f10  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,802 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order within the credit limit is accepted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a2be0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,821 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814722820, customer_id: 110, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a6643b0  session: 0x10a3a2be0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,821 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814722820, customer_id: 110, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a6643b0  session: 0x10a3a2be0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,821 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814722820, customer_id: 110, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a6643b0  session: 0x10a3a2be0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,821 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [79-->] 80, order_amount: 21870.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38ef10  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,822 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [79-->] 80, order_amount: 21870.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38ef10  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,822 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [79-->] 80, order_amount: 21870.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38ef10  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,822 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2be0)   										 - 2026-12-20 16:58:42,822 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2be0)   										 - 2026-12-20 16:58:42,822 - logic_logger - INFO
..Order[203] {AfterFlush Event} id: 203, notes: test order 1797814722820, customer_id: 110, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a6643b0  session: 0x10a3a2be0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,822 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2690) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,828 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 203, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10a363850  session: 0x10a3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,828 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 203, product_id: 2, quantity: 2, amount: None, unit_price: 90.0000000000  row: 0x10a363850  session: 0x10a3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,829 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 203, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10a363850  session: 0x10a3a2690  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,829 - logic_logger - INFO
....Order[203] {Update - Adjusting order: amount_total} id: 203, notes: test order 1797814722820, customer_id: 110, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664710  session: 0x10a3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,829 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 80, order_amount:  [21870.00-->] 22050.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f330  session: 0x10a3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,830 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 80, order_amount:  [21870.00-->] 22050.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f330  session: 0x10a3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,830 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 80, order_amount:  [21870.00-->] 22050.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f330  session: 0x10a3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,830 - logic_logger - INFO
......Customer[110] {Update - Adjusting customer: balance} id: 110, name: Test Customer 1797814722817, balance:  [0E-10-->] 180.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a4176d0  session: 0x10a3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,830 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2690)   										 - 2026-12-20 16:58:42,830 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2690)   										 - 2026-12-20 16:58:42,831 - logic_logger - INFO
....Order[203] {AfterFlush Event} id: 203, notes: test order 1797814722820, customer_id: 110, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664710  session: 0x10a3a2690  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,831 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2cf0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,834 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 203, product_id: 1, quantity: 1, amount: None, unit_price: None  row: 0x10a363cd0  session: 0x10a3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,834 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 203, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000  row: 0x10a363cd0  session: 0x10a3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,834 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 203, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000  row: 0x10a363cd0  session: 0x10a3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,834 - logic_logger - INFO
....Order[203] {Update - Adjusting order: amount_total} id: 203, notes: test order 1797814722820, customer_id: 110, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [180.0000000000-->] 330.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664950  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,834 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 80, order_amount:  [22050.00-->] 22200.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38c310  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,835 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 80, order_amount:  [22050.00-->] 22200.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38c310  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,835 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 80, order_amount:  [22050.00-->] 22200.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38c310  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,835 - logic_logger - INFO
......Customer[110] {Update - Adjusting customer: balance} id: 110, name: Test Customer 1797814722817, balance:  [180.0000000000-->] 330.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10a6890d0  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,835 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2cf0)   										 - 2026-12-20 16:58:42,835 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2cf0)   										 - 2026-12-20 16:58:42,836 - logic_logger - INFO
....Order[203] {AfterFlush Event} id: 203, notes: test order 1797814722820, customer_id: 110, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [180.0000000000-->] 330.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664950  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,836 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order exactly at the credit limit is accepted ✅ (0.01 s)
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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order exactly at the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a3130) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,852 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814722851, customer_id: 111, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a664b00  session: 0x10a3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,852 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814722851, customer_id: 111, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a664b00  session: 0x10a3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,852 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814722851, customer_id: 111, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a664b00  session: 0x10a3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,852 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [80-->] 81, order_amount: 22200.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38ef10  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,853 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [80-->] 81, order_amount: 22200.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38ef10  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,853 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [80-->] 81, order_amount: 22200.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38ef10  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,853 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3130)   										 - 2026-12-20 16:58:42,853 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3130)   										 - 2026-12-20 16:58:42,853 - logic_logger - INFO
..Order[204] {AfterFlush Event} id: 204, notes: test order 1797814722851, customer_id: 111, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a664b00  session: 0x10a3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,853 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3350) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,856 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 204, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a29e250  session: 0x10a3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,856 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 204, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a29e250  session: 0x10a3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,857 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 204, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a29e250  session: 0x10a3a3350  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,857 - logic_logger - INFO
....Order[204] {Update - Adjusting order: amount_total} id: 204, notes: test order 1797814722851, customer_id: 111, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664cb0  session: 0x10a3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,857 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 81, order_amount:  [22200.00-->] 22500.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38ef10  session: 0x10a3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,857 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 81, order_amount:  [22200.00-->] 22500.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38ef10  session: 0x10a3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,857 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 81, order_amount:  [22200.00-->] 22500.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38ef10  session: 0x10a3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,857 - logic_logger - INFO
......Customer[111] {Update - Adjusting customer: balance} id: 111, name: Test Customer 1797814722848, balance:  [0E-10-->] 300.0000000000, credit_limit: 300.0000000000, email: None, email_opt_out: None  row: 0x10a68b250  session: 0x10a3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,857 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3350)   										 - 2026-12-20 16:58:42,857 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3350)   										 - 2026-12-20 16:58:42,858 - logic_logger - INFO
....Order[204] {AfterFlush Event} id: 204, notes: test order 1797814722851, customer_id: 111, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664cb0  session: 0x10a3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,858 - logic_logger - INFO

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
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    4. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Order over the credit limit is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a3020) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,867 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814722866, customer_id: 112, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a664c20  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,867 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814722866, customer_id: 112, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a664c20  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,867 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814722866, customer_id: 112, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a664c20  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,867 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [81-->] 82, order_amount: 22500.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38efc0  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,868 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [81-->] 82, order_amount: 22500.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38efc0  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,868 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [81-->] 82, order_amount: 22500.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38efc0  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,868 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3020)   										 - 2026-12-20 16:58:42,868 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3020)   										 - 2026-12-20 16:58:42,868 - logic_logger - INFO
..Order[205] {AfterFlush Event} id: 205, notes: test order 1797814722866, customer_id: 112, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a664c20  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,868 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2be0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,871 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 205, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a68a850  session: 0x10a3a2be0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,871 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 205, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a68a850  session: 0x10a3a2be0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,871 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 205, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a68a850  session: 0x10a3a2be0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,871 - logic_logger - INFO
....Order[205] {Update - Adjusting order: amount_total} id: 205, notes: test order 1797814722866, customer_id: 112, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664a70  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,871 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 82, order_amount:  [22500.00-->] 22800.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f280  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,871 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 82, order_amount:  [22500.00-->] 22800.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f280  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,872 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 82, order_amount:  [22500.00-->] 22800.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f280  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,872 - logic_logger - INFO
......Customer[112] {Update - Adjusting customer: balance} id: 112, name: Test Customer 1797814722863, balance:  [0E-10-->] 300.0000000000, credit_limit: 100.0000000000, email: None, email_opt_out: None  row: 0x10a4177d0  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,872 - logic_logger - INFO
......Customer[112] {Constraint Failure (Customer.credit_limit_check): balance (300.0000000000) exceeds credit (100.0000000000)} id: 112, name: Test Customer 1797814722863, balance:  [0E-10-->] 300.0000000000, credit_limit: 100.0000000000, email: None, email_opt_out: None  row: 0x10a4177d0  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,872 - logic_logger - INFO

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
    3. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    4. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    5. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    6. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    7. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    8. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Raising an item quantity over the credit limit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a3df0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,881 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814722880, customer_id: 113, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a666b10  session: 0x10a3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,881 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814722880, customer_id: 113, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a666b10  session: 0x10a3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,881 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814722880, customer_id: 113, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a666b10  session: 0x10a3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,881 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [82-->] 83, order_amount: 22500.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38c310  session: 0x10a3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,882 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [82-->] 83, order_amount: 22500.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38c310  session: 0x10a3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,882 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [82-->] 83, order_amount: 22500.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38c310  session: 0x10a3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,882 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3df0)   										 - 2026-12-20 16:58:42,882 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3df0)   										 - 2026-12-20 16:58:42,882 - logic_logger - INFO
..Order[206] {AfterFlush Event} id: 206, notes: test order 1797814722880, customer_id: 113, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a666b10  session: 0x10a3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,882 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3f00) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,885 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 206, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a6bfdd0  session: 0x10a3a3f00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,885 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 206, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a6bfdd0  session: 0x10a3a3f00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,885 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 206, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a6bfdd0  session: 0x10a3a3f00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,885 - logic_logger - INFO
....Order[206] {Update - Adjusting order: amount_total} id: 206, notes: test order 1797814722880, customer_id: 113, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666e70  session: 0x10a3a3f00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,885 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 83, order_amount:  [22500.00-->] 22800.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fcd0  session: 0x10a3a3f00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,885 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 83, order_amount:  [22500.00-->] 22800.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fcd0  session: 0x10a3a3f00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,885 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 83, order_amount:  [22500.00-->] 22800.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fcd0  session: 0x10a3a3f00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,886 - logic_logger - INFO
......Customer[113] {Update - Adjusting customer: balance} id: 113, name: Test Customer 1797814722877, balance:  [0E-10-->] 300.0000000000, credit_limit: 500.0000000000, email: None, email_opt_out: None  row: 0x10a6e9c50  session: 0x10a3a3f00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,886 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3f00)   										 - 2026-12-20 16:58:42,886 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3f00)   										 - 2026-12-20 16:58:42,886 - logic_logger - INFO
....Order[206] {AfterFlush Event} id: 206, notes: test order 1797814722880, customer_id: 113, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666e70  session: 0x10a3a3f00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,886 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f0050) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,889 - logic_logger - INFO
..Item[282] {Update - client} id: 282, order_id: 206, product_id: 1, quantity:  [2-->] 10, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a689c50  session: 0x10a6f0050  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,889 - logic_logger - INFO
..Item[282] {Formula amount} id: 282, order_id: 206, product_id: 1, quantity:  [2-->] 10, amount:  [300.0000000000-->] 1500.0000000000, unit_price: 150.0000000000  row: 0x10a689c50  session: 0x10a6f0050  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,889 - logic_logger - INFO
....Order[206] {Update - Adjusting order: amount_total} id: 206, notes: test order 1797814722880, customer_id: 113, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [300.0000000000-->] 1500.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666ba0  session: 0x10a6f0050  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,890 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 83, order_amount:  [22800.00-->] 24000.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fc20  session: 0x10a6f0050  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,890 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 83, order_amount:  [22800.00-->] 24000.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fc20  session: 0x10a6f0050  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,890 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 83, order_amount:  [22800.00-->] 24000.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fc20  session: 0x10a6f0050  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,890 - logic_logger - INFO
......Customer[113] {Update - Adjusting customer: balance} id: 113, name: Test Customer 1797814722877, balance:  [300.0000000000-->] 1500.0000000000, credit_limit: 500.0000000000, email: None, email_opt_out: None  row: 0x10a6eb850  session: 0x10a6f0050  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,890 - logic_logger - INFO
......Customer[113] {Constraint Failure (Customer.credit_limit_check): balance (1500.0000000000) exceeds credit (500.0000000000)} id: 113, name: Test Customer 1797814722877, balance:  [300.0000000000-->] 1500.0000000000, credit_limit: 500.0000000000, email: None, email_opt_out: None  row: 0x10a6eb850  session: 0x10a6f0050  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,890 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Changing an item quantity adjusts the totals (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a38a0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,899 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814722898, customer_id: 114, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a6671d0  session: 0x10a3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,899 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814722898, customer_id: 114, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a6671d0  session: 0x10a3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,899 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814722898, customer_id: 114, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a6671d0  session: 0x10a3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,899 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [83-->] 84, order_amount: 22800.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fee0  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,899 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [83-->] 84, order_amount: 22800.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fee0  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,899 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [83-->] 84, order_amount: 22800.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fee0  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,900 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a38a0)   										 - 2026-12-20 16:58:42,900 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a38a0)   										 - 2026-12-20 16:58:42,900 - logic_logger - INFO
..Order[207] {AfterFlush Event} id: 207, notes: test order 1797814722898, customer_id: 114, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a6671d0  session: 0x10a3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,900 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3df0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,902 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 207, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a6ea8d0  session: 0x10a3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,902 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 207, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a6ea8d0  session: 0x10a3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,903 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 207, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a6ea8d0  session: 0x10a3a3df0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,903 - logic_logger - INFO
....Order[207] {Update - Adjusting order: amount_total} id: 207, notes: test order 1797814722898, customer_id: 114, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a6670b0  session: 0x10a3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,903 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 84, order_amount:  [22800.00-->] 23100.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fd80  session: 0x10a3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,903 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 84, order_amount:  [22800.00-->] 23100.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fd80  session: 0x10a3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,903 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 84, order_amount:  [22800.00-->] 23100.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fd80  session: 0x10a3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,903 - logic_logger - INFO
......Customer[114] {Update - Adjusting customer: balance} id: 114, name: Test Customer 1797814722895, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a6bfbd0  session: 0x10a3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,903 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3df0)   										 - 2026-12-20 16:58:42,904 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3df0)   										 - 2026-12-20 16:58:42,904 - logic_logger - INFO
....Order[207] {AfterFlush Event} id: 207, notes: test order 1797814722898, customer_id: 114, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a6670b0  session: 0x10a3a3df0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,904 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a39b0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,907 - logic_logger - INFO
..Item[283] {Update - client} id: 283, order_id: 207, product_id: 1, quantity:  [2-->] 5, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a6ea050  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,907 - logic_logger - INFO
..Item[283] {Formula amount} id: 283, order_id: 207, product_id: 1, quantity:  [2-->] 5, amount:  [300.0000000000-->] 750.0000000000, unit_price: 150.0000000000  row: 0x10a6ea050  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,907 - logic_logger - INFO
....Order[207] {Update - Adjusting order: amount_total} id: 207, notes: test order 1797814722898, customer_id: 114, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [300.0000000000-->] 750.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666e70  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,907 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 84, order_amount:  [23100.00-->] 23550.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fb70  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,908 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 84, order_amount:  [23100.00-->] 23550.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fb70  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,908 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 84, order_amount:  [23100.00-->] 23550.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fb70  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,908 - logic_logger - INFO
......Customer[114] {Update - Adjusting customer: balance} id: 114, name: Test Customer 1797814722895, balance:  [300.0000000000-->] 750.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a65f450  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,908 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a39b0)   										 - 2026-12-20 16:58:42,908 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a39b0)   										 - 2026-12-20 16:58:42,908 - logic_logger - INFO
....Order[207] {AfterFlush Event} id: 207, notes: test order 1797814722898, customer_id: 114, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [300.0000000000-->] 750.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666e70  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,909 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Adding an item adjusts the totals (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a3020) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,943 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814722942, customer_id: 116, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a666cc0  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,943 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814722942, customer_id: 116, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a666cc0  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,943 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814722942, customer_id: 116, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a666cc0  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,943 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [85-->] 86, order_amount: 23730.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fcd0  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,944 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [85-->] 86, order_amount: 23730.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fcd0  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,944 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [85-->] 86, order_amount: 23730.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fcd0  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,944 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3020)   										 - 2026-12-20 16:58:42,944 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3020)   										 - 2026-12-20 16:58:42,944 - logic_logger - INFO
..Order[209] {AfterFlush Event} id: 209, notes: test order 1797814722942, customer_id: 116, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a666cc0  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,944 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2cf0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,947 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 209, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a68a8d0  session: 0x10a3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,947 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 209, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a68a8d0  session: 0x10a3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,947 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 209, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a68a8d0  session: 0x10a3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,947 - logic_logger - INFO
....Order[209] {Update - Adjusting order: amount_total} id: 209, notes: test order 1797814722942, customer_id: 116, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667020  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,947 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 86, order_amount:  [23730.00-->] 24030.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fe30  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,947 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 86, order_amount:  [23730.00-->] 24030.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fe30  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,947 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 86, order_amount:  [23730.00-->] 24030.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fe30  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,947 - logic_logger - INFO
......Customer[116] {Update - Adjusting customer: balance} id: 116, name: Test Customer 1797814722939, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a6bfa50  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,948 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2cf0)   										 - 2026-12-20 16:58:42,948 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2cf0)   										 - 2026-12-20 16:58:42,948 - logic_logger - INFO
....Order[209] {AfterFlush Event} id: 209, notes: test order 1797814722942, customer_id: 116, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667020  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,948 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3460) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,951 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 209, product_id: 4, quantity: 1, amount: None, unit_price: None  row: 0x10a4169d0  session: 0x10a3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,951 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 209, product_id: 4, quantity: 1, amount: None, unit_price: 110.0000000000  row: 0x10a4169d0  session: 0x10a3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,951 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 209, product_id: 4, quantity: 1, amount: 110.0000000000, unit_price: 110.0000000000  row: 0x10a4169d0  session: 0x10a3a3460  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,951 - logic_logger - INFO
....Order[209] {Update - Adjusting order: amount_total} id: 209, notes: test order 1797814722942, customer_id: 116, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [300.0000000000-->] 410.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664c20  session: 0x10a3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,951 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 86, order_amount:  [24030.00-->] 24140.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fb70  session: 0x10a3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,952 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 86, order_amount:  [24030.00-->] 24140.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fb70  session: 0x10a3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,952 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 86, order_amount:  [24030.00-->] 24140.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fb70  session: 0x10a3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,952 - logic_logger - INFO
......Customer[116] {Update - Adjusting customer: balance} id: 116, name: Test Customer 1797814722939, balance:  [300.0000000000-->] 410.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a6bfc50  session: 0x10a3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,952 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3460)   										 - 2026-12-20 16:58:42,952 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3460)   										 - 2026-12-20 16:58:42,953 - logic_logger - INFO
....Order[209] {AfterFlush Event} id: 209, notes: test order 1797814722942, customer_id: 116, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [300.0000000000-->] 410.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664c20  session: 0x10a3a3460  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,953 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Deleting an item adjusts the totals (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a3bd0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,962 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814722961, customer_id: 117, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a666b10  session: 0x10a3a3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,962 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814722961, customer_id: 117, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a666b10  session: 0x10a3a3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,962 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814722961, customer_id: 117, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a666b10  session: 0x10a3a3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,962 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [86-->] 87, order_amount: 24140.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f490  session: 0x10a3a3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,963 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [86-->] 87, order_amount: 24140.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f490  session: 0x10a3a3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,963 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [86-->] 87, order_amount: 24140.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f490  session: 0x10a3a3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,963 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3bd0)   										 - 2026-12-20 16:58:42,963 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3bd0)   										 - 2026-12-20 16:58:42,963 - logic_logger - INFO
..Order[210] {AfterFlush Event} id: 210, notes: test order 1797814722961, customer_id: 117, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a666b10  session: 0x10a3a3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,963 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a39b0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,966 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 210, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a6bfcd0  session: 0x10a3a39b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,966 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 210, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a6bfcd0  session: 0x10a3a39b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,966 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 210, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a6bfcd0  session: 0x10a3a39b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,966 - logic_logger - INFO
....Order[210] {Update - Adjusting order: amount_total} id: 210, notes: test order 1797814722961, customer_id: 117, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a6671d0  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,966 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 87, order_amount:  [24140.00-->] 24440.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fee0  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,967 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 87, order_amount:  [24140.00-->] 24440.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fee0  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,967 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 87, order_amount:  [24140.00-->] 24440.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fee0  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,967 - logic_logger - INFO
......Customer[117] {Update - Adjusting customer: balance} id: 117, name: Test Customer 1797814722959, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a6eaad0  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,967 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a39b0)   										 - 2026-12-20 16:58:42,967 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a39b0)   										 - 2026-12-20 16:58:42,967 - logic_logger - INFO
....Order[210] {AfterFlush Event} id: 210, notes: test order 1797814722961, customer_id: 117, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a6671d0  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,968 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a38a0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,970 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 210, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10a65f650  session: 0x10a3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,970 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 210, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10a65f650  session: 0x10a3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,970 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 210, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10a65f650  session: 0x10a3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,970 - logic_logger - INFO
....Order[210] {Update - Adjusting order: amount_total} id: 210, notes: test order 1797814722961, customer_id: 117, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666de0  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,971 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 87, order_amount:  [24440.00-->] 24530.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fc20  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,971 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 87, order_amount:  [24440.00-->] 24530.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fc20  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,971 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 87, order_amount:  [24440.00-->] 24530.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fc20  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,971 - logic_logger - INFO
......Customer[117] {Update - Adjusting customer: balance} id: 117, name: Test Customer 1797814722959, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a6e9350  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,971 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a38a0)   										 - 2026-12-20 16:58:42,971 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a38a0)   										 - 2026-12-20 16:58:42,972 - logic_logger - INFO
....Order[210] {AfterFlush Event} id: 210, notes: test order 1797814722961, customer_id: 117, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666de0  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,972 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3f00) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,974 - logic_logger - INFO
..Item[287] {Delete - client} id: 287, order_id: 210, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a68ad50  session: 0x10a3a3f00  ins_upd_dlt: dlt, initial: dlt - 2026-12-20 16:58:42,974 - logic_logger - INFO
....Order[210] {Update - Adjusting order: amount_total} id: 210, notes: test order 1797814722961, customer_id: 117, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [390.0000000000-->] 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664b90  session: 0x10a3a3f00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,975 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 87, order_amount:  [24530.00-->] 24230.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38c310  session: 0x10a3a3f00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,975 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 87, order_amount:  [24530.00-->] 24230.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38c310  session: 0x10a3a3f00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,975 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 87, order_amount:  [24530.00-->] 24230.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38c310  session: 0x10a3a3f00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,975 - logic_logger - INFO
......Customer[117] {Update - Adjusting customer: balance} id: 117, name: Test Customer 1797814722959, balance:  [390.0000000000-->] 90.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a7058d0  session: 0x10a3a3f00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,975 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3f00)   										 - 2026-12-20 16:58:42,975 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3f00)   										 - 2026-12-20 16:58:42,976 - logic_logger - INFO
....Order[210] {AfterFlush Event} id: 210, notes: test order 1797814722961, customer_id: 117, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [390.0000000000-->] 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664b90  session: 0x10a3a3f00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,976 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an item to another order adjusts both orders (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a6f0380) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,985 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814722984, customer_id: 118, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a666f90  session: 0x10a6f0380  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,985 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814722984, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a666f90  session: 0x10a6f0380  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,985 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814722984, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a666f90  session: 0x10a6f0380  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,985 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [87-->] 88, order_amount: 24230.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fd80  session: 0x10a6f0380  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,985 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [87-->] 88, order_amount: 24230.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fd80  session: 0x10a6f0380  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,986 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [87-->] 88, order_amount: 24230.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fd80  session: 0x10a6f0380  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,986 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f0380)   										 - 2026-12-20 16:58:42,986 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f0380)   										 - 2026-12-20 16:58:42,986 - logic_logger - INFO
..Order[211] {AfterFlush Event} id: 211, notes: test order 1797814722984, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a666f90  session: 0x10a6f0380  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,986 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f0270) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,989 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 211, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a361350  session: 0x10a6f0270  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,989 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 211, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a361350  session: 0x10a6f0270  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,989 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 211, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a361350  session: 0x10a6f0270  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,989 - logic_logger - INFO
....Order[211] {Update - Adjusting order: amount_total} id: 211, notes: test order 1797814722984, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666f00  session: 0x10a6f0270  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,989 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 88, order_amount:  [24230.00-->] 24530.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f1d0  session: 0x10a6f0270  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,989 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 88, order_amount:  [24230.00-->] 24530.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f1d0  session: 0x10a6f0270  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,989 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 88, order_amount:  [24230.00-->] 24530.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f1d0  session: 0x10a6f0270  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,989 - logic_logger - INFO
......Customer[118] {Update - Adjusting customer: balance} id: 118, name: Test Customer 1797814722981, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a705950  session: 0x10a6f0270  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,990 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f0270)   										 - 2026-12-20 16:58:42,990 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f0270)   										 - 2026-12-20 16:58:42,990 - logic_logger - INFO
....Order[211] {AfterFlush Event} id: 211, notes: test order 1797814722984, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666f00  session: 0x10a6f0270  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,990 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a38a0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,993 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 211, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10a6e83d0  session: 0x10a3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,993 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 211, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10a6e83d0  session: 0x10a3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,993 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 211, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10a6e83d0  session: 0x10a3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,993 - logic_logger - INFO
....Order[211] {Update - Adjusting order: amount_total} id: 211, notes: test order 1797814722984, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666f90  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,993 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 88, order_amount:  [24530.00-->] 24620.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fd80  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,994 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 88, order_amount:  [24530.00-->] 24620.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fd80  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,994 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 88, order_amount:  [24530.00-->] 24620.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fd80  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,994 - logic_logger - INFO
......Customer[118] {Update - Adjusting customer: balance} id: 118, name: Test Customer 1797814722981, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a6eab50  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,994 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a38a0)   										 - 2026-12-20 16:58:42,994 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a38a0)   										 - 2026-12-20 16:58:42,995 - logic_logger - INFO
....Order[211] {AfterFlush Event} id: 211, notes: test order 1797814722984, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [300.0000000000-->] 390.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666f90  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,995 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a39b0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:42,997 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814722996, customer_id: 118, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a667140  session: 0x10a3a39b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,997 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814722996, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a667140  session: 0x10a3a39b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,997 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814722996, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a667140  session: 0x10a3a39b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,997 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [88-->] 89, order_amount: 24620.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38c310  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,998 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [88-->] 89, order_amount: 24620.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38c310  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,998 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [88-->] 89, order_amount: 24620.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38c310  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:42,998 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a39b0)   										 - 2026-12-20 16:58:42,998 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a39b0)   										 - 2026-12-20 16:58:42,998 - logic_logger - INFO
..Order[212] {AfterFlush Event} id: 212, notes: test order 1797814722996, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a667140  session: 0x10a3a39b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:42,998 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3bd0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,001 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 212, product_id: 4, quantity: 1, amount: None, unit_price: None  row: 0x10a6eb4d0  session: 0x10a3a3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,001 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 212, product_id: 4, quantity: 1, amount: None, unit_price: 110.0000000000  row: 0x10a6eb4d0  session: 0x10a3a3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,001 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 212, product_id: 4, quantity: 1, amount: 110.0000000000, unit_price: 110.0000000000  row: 0x10a6eb4d0  session: 0x10a3a3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,001 - logic_logger - INFO
....Order[212] {Update - Adjusting order: amount_total} id: 212, notes: test order 1797814722996, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664b00  session: 0x10a3a3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,001 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 89, order_amount:  [24620.00-->] 24730.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fc20  session: 0x10a3a3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,001 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 89, order_amount:  [24620.00-->] 24730.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fc20  session: 0x10a3a3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,002 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 89, order_amount:  [24620.00-->] 24730.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fc20  session: 0x10a3a3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,002 - logic_logger - INFO
......Customer[118] {Update - Adjusting customer: balance} id: 118, name: Test Customer 1797814722981, balance:  [390.0000000000-->] 500.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a6bfb50  session: 0x10a3a3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,002 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3bd0)   										 - 2026-12-20 16:58:43,002 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3bd0)   										 - 2026-12-20 16:58:43,002 - logic_logger - INFO
....Order[212] {AfterFlush Event} id: 212, notes: test order 1797814722996, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 110.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664b00  session: 0x10a3a3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,002 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2be0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,006 - logic_logger - INFO
..Item[289] {Update - client} id: 289, order_id:  [211-->] 212, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a6eabd0  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,006 - logic_logger - INFO
..Item[289] {Prune Formula: amount [['quantity', 'unit_price']]} id: 289, order_id:  [211-->] 212, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a6eabd0  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,006 - logic_logger - INFO
....Order[212] {Update - Adjusting order: amount_total, amount_total} id: 212, notes: test order 1797814722996, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [110.0000000000-->] 410.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664b90  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,006 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 89, order_amount:  [24730.00-->] 25030.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fee0  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,006 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 89, order_amount:  [24730.00-->] 25030.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fee0  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,006 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 89, order_amount:  [24730.00-->] 25030.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fee0  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,006 - logic_logger - INFO
......Customer[118] {Update - Adjusting customer: balance} id: 118, name: Test Customer 1797814722981, balance:  [500.0000000000-->] 800.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a68a250  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,006 - logic_logger - INFO
....Order[211] {Update - Adjusting Old order} id: 211, notes: test order 1797814722984, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [390.0000000000-->] 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666de0  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,007 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 89, order_amount:  [25030.0000000000-->] 24730.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fee0  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,007 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 89, order_amount:  [25030.0000000000-->] 24730.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fee0  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,007 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 89, order_amount:  [25030.0000000000-->] 24730.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fee0  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,007 - logic_logger - INFO
......Customer[118] {Update - Adjusting customer: balance} id: 118, name: Test Customer 1797814722981, balance:  [800.0000000000-->] 500.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a68a250  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,007 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2be0)   										 - 2026-12-20 16:58:43,007 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2be0)   										 - 2026-12-20 16:58:43,008 - logic_logger - INFO
....Order[212] {AfterFlush Event} id: 212, notes: test order 1797814722996, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [110.0000000000-->] 410.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664b90  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,008 - logic_logger - INFO
....Order[211] {AfterFlush Event} id: 211, notes: test order 1797814722984, customer_id: 118, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [390.0000000000-->] 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666de0  session: 0x10a3a2be0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,008 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Deleting an order reduces the balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a2cf0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,020 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814723019, customer_id: 119, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a664c20  session: 0x10a3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,020 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814723019, customer_id: 119, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a664c20  session: 0x10a3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,020 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814723019, customer_id: 119, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a664c20  session: 0x10a3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,020 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [89-->] 90, order_amount: 24730.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fb70  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,020 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [89-->] 90, order_amount: 24730.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fb70  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,020 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [89-->] 90, order_amount: 24730.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fb70  session: 0x10a3a2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,020 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2cf0)   										 - 2026-12-20 16:58:43,021 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2cf0)   										 - 2026-12-20 16:58:43,021 - logic_logger - INFO
..Order[213] {AfterFlush Event} id: 213, notes: test order 1797814723019, customer_id: 119, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a664c20  session: 0x10a3a2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,021 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3020) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,023 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 213, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a6bf5d0  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,024 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 213, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a6bf5d0  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,024 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 213, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a6bf5d0  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,024 - logic_logger - INFO
....Order[213] {Update - Adjusting order: amount_total} id: 213, notes: test order 1797814723019, customer_id: 119, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666e70  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,024 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 90, order_amount:  [24730.00-->] 25030.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fe30  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,024 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 90, order_amount:  [24730.00-->] 25030.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fe30  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,024 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 90, order_amount:  [24730.00-->] 25030.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fe30  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,024 - logic_logger - INFO
......Customer[119] {Update - Adjusting customer: balance} id: 119, name: Test Customer 1797814723016, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a705ad0  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,025 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3020)   										 - 2026-12-20 16:58:43,025 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3020)   										 - 2026-12-20 16:58:43,025 - logic_logger - INFO
....Order[213] {AfterFlush Event} id: 213, notes: test order 1797814723019, customer_id: 119, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666e70  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,025 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2470) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,028 - logic_logger - INFO
..Item[292] {Delete - client} id: 292, order_id: 213, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a6ebad0  session: 0x10a3a2470  ins_upd_dlt: dlt, initial: dlt - 2026-12-20 16:58:43,028 - logic_logger - INFO
....Order[213] {Update - Adjusting order: amount_total} id: 213, notes: test order 1797814723019, customer_id: 119, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, CreatedOnDay: 2026-12-20  row: 0x10a666b10  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,028 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 90, order_amount:  [25030.00-->] 24730.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fcd0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,028 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 90, order_amount:  [25030.00-->] 24730.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fcd0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,029 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 90, order_amount:  [25030.00-->] 24730.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fcd0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,029 - logic_logger - INFO
......Customer[119] {Update - Adjusting customer: balance} id: 119, name: Test Customer 1797814723016, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a7069d0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,029 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2470)   										 - 2026-12-20 16:58:43,029 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2470)   										 - 2026-12-20 16:58:43,029 - logic_logger - INFO
....Order[213] {AfterFlush Event} id: 213, notes: test order 1797814723019, customer_id: 119, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, CreatedOnDay: 2026-12-20  row: 0x10a666b10  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,029 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f0380) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,031 - logic_logger - INFO
..Order[213] {Delete - client} id: 213, notes: test order 1797814723019, customer_id: 119, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0E-10, CreatedOnDay: 2026-12-20  row: 0x10a667020  session: 0x10a6f0380  ins_upd_dlt: dlt, initial: dlt - 2026-12-20 16:58:43,031 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [90-->] 89, order_amount: 24730.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f3e0  session: 0x10a6f0380  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,032 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [90-->] 89, order_amount: 24730.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f3e0  session: 0x10a6f0380  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,032 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [90-->] 89, order_amount: 24730.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38f3e0  session: 0x10a6f0380  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,032 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f0380)   										 - 2026-12-20 16:58:43,032 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f0380)   										 - 2026-12-20 16:58:43,034 - logic_logger - INFO
..Order[213] {AfterFlush Event} id: 213, notes: test order 1797814723019, customer_id: 119, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0E-10, CreatedOnDay: 2026-12-20  row: 0x10a667020  session: 0x10a6f0380  ins_upd_dlt: dlt, initial: dlt - 2026-12-20 16:58:43,034 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an order to another customer adjusts both balances (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a6f0f30) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,924 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814725923, customer_id: 132, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10b0e9880  session: 0x10a6f0f30  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,924 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10b0e9880  session: 0x10a6f0f30  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,924 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0e9880  session: 0x10a6f0f30  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,924 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [98-->] 99, order_amount: 27520.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d020  session: 0x10a6f0f30  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,924 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [98-->] 99, order_amount: 27520.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d020  session: 0x10a6f0f30  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,924 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [98-->] 99, order_amount: 27520.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d020  session: 0x10a6f0f30  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,924 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f0f30)   										 - 2026-12-20 16:58:45,924 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f0f30)   										 - 2026-12-20 16:58:45,925 - logic_logger - INFO
..Order[224] {AfterFlush Event} id: 224, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0e9880  session: 0x10a6f0f30  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,925 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f1150) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,927 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 224, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a4177d0  session: 0x10a6f1150  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,927 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 224, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a4177d0  session: 0x10a6f1150  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,928 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 224, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a4177d0  session: 0x10a6f1150  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,928 - logic_logger - INFO
....Order[224] {Update - Adjusting order: amount_total} id: 224, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0e97f0  session: 0x10a6f1150  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,928 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 99, order_amount:  [27520.00-->] 27820.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a6f1150  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,928 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount:  [27520.00-->] 27820.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a6f1150  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,928 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount:  [27520.00-->] 27820.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a6f1150  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,928 - logic_logger - INFO
......Customer[132] {Update - Adjusting customer: balance} id: 132, name: Test Customer 1797814725920, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a688c50  session: 0x10a6f1150  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,928 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f1150)   										 - 2026-12-20 16:58:45,928 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f1150)   										 - 2026-12-20 16:58:45,929 - logic_logger - INFO
....Order[224] {AfterFlush Event} id: 224, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0e97f0  session: 0x10a6f1150  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,929 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f0490) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,935 - logic_logger - INFO
..Order[224] {Update - client} id: 224, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay:  [2026-12-20-->] 2001-01-01  row: 0x10b0e9520  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,935 - logic_logger - INFO
....DailyFlow[2001-01-01] {Update - Adjusting daily_flow: order_count, order_count, order_amount, order_amount} day: 2001-01-01, order_count:  [3-->] 4, order_amount:  [900.00-->] 1200.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 0, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10a73cec0  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,936 - logic_logger - INFO
....DailyFlow[2001-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2001-01-01, order_count:  [3-->] 4, order_amount:  [900.00-->] 1200.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 0, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10a73cec0  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,936 - logic_logger - INFO
....DailyFlow[2001-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2001-01-01, order_count:  [3-->] 4, order_amount:  [900.00-->] 1200.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 0, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10a73cec0  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,936 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting Old daily_flow} day: 2026-12-20, order_count:  [99-->] 98, order_amount:  [27820.00-->] 27520.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,936 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [99-->] 98, order_amount:  [27820.00-->] 27520.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,936 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [99-->] 98, order_amount:  [27820.00-->] 27520.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,936 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f0490)   										 - 2026-12-20 16:58:45,936 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f0490)   										 - 2026-12-20 16:58:45,937 - logic_logger - INFO
..Order[224] {AfterFlush Event} id: 224, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay:  [2026-12-20-->] 2001-01-01  row: 0x10b0e9520  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,937 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Shipping an order removes it from the balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a39b0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,063 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814723062, customer_id: 122, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a666e70  session: 0x10a3a39b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,063 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814723062, customer_id: 122, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a666e70  session: 0x10a3a39b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,063 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814723062, customer_id: 122, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a666e70  session: 0x10a3a39b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,063 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [90-->] 91, order_amount: 25030.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fb70  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,064 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [90-->] 91, order_amount: 25030.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fb70  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,064 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [90-->] 91, order_amount: 25030.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fb70  session: 0x10a3a39b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,064 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a39b0)   										 - 2026-12-20 16:58:43,064 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a39b0)   										 - 2026-12-20 16:58:43,064 - logic_logger - INFO
..Order[215] {AfterFlush Event} id: 215, notes: test order 1797814723062, customer_id: 122, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a666e70  session: 0x10a3a39b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,064 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a38a0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,067 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 215, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a6bf1d0  session: 0x10a3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,067 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 215, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a6bf1d0  session: 0x10a3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,067 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 215, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a6bf1d0  session: 0x10a3a38a0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,067 - logic_logger - INFO
....Order[215] {Update - Adjusting order: amount_total} id: 215, notes: test order 1797814723062, customer_id: 122, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a6670b0  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,067 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 91, order_amount:  [25030.00-->] 25330.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fcd0  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,068 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 91, order_amount:  [25030.00-->] 25330.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fcd0  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,068 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 91, order_amount:  [25030.00-->] 25330.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a38fcd0  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,068 - logic_logger - INFO
......Customer[122] {Update - Adjusting customer: balance} id: 122, name: Test Customer 1797814723060, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a3600d0  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,068 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a38a0)   										 - 2026-12-20 16:58:43,068 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a38a0)   										 - 2026-12-20 16:58:43,068 - logic_logger - INFO
....Order[215] {AfterFlush Event} id: 215, notes: test order 1797814723062, customer_id: 122, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a6670b0  session: 0x10a3a38a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,069 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3350) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,072 - logic_logger - INFO
..Order[215] {Update - client} id: 215, notes: test order 1797814723062, customer_id: 122, CreatedOn: 2026-12-20, date_shipped:  [None-->] 2026-12-20 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666b10  session: 0x10a3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,072 - logic_logger - INFO
....Customer[122] {Update - Adjusting customer: balance} id: 122, name: Test Customer 1797814723060, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a707450  session: 0x10a3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,073 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3350)   										 - 2026-12-20 16:58:43,073 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3350)   										 - 2026-12-20 16:58:43,073 - logic_logger - INFO
..Order[215] {AfterFlush Event} id: 215, notes: test order 1797814723062, customer_id: 122, CreatedOn: 2026-12-20, date_shipped:  [None-->] 2026-12-20 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666b10  session: 0x10a3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,073 - logic_logger - INFO
..Order[215] {publish_kafka_message: topic='order_shipping', key={'id': 215}} id: 215, notes: test order 1797814723062, customer_id: 122, CreatedOn: 2026-12-20, date_shipped:  [None-->] 2026-12-20 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a666b10  session: 0x10a3a3350  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,082 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Unshipping an order adds it back to the balance ✅ (0.03 s)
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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Unshipping an order adds it back to the balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a3020) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,090 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814723089, customer_id: 123, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a664c20  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,090 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814723089, customer_id: 123, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a664c20  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,090 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814723089, customer_id: 123, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a664c20  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,090 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [91-->] 92, order_amount: 25330.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,091 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [91-->] 92, order_amount: 25330.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,091 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [91-->] 92, order_amount: 25330.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,091 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3020)   										 - 2026-12-20 16:58:43,091 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3020)   										 - 2026-12-20 16:58:43,091 - logic_logger - INFO
..Order[216] {AfterFlush Event} id: 216, notes: test order 1797814723089, customer_id: 123, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a664c20  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,091 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2470) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,094 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 216, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a6bf5d0  session: 0x10a3a2470  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,094 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 216, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a6bf5d0  session: 0x10a3a2470  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,094 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 216, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a6bf5d0  session: 0x10a3a2470  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,095 - logic_logger - INFO
....Order[216] {Update - Adjusting order: amount_total} id: 216, notes: test order 1797814723089, customer_id: 123, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667890  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,095 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 92, order_amount:  [25330.00-->] 25630.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c3c0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,095 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 92, order_amount:  [25330.00-->] 25630.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c3c0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,095 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 92, order_amount:  [25330.00-->] 25630.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c3c0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,095 - logic_logger - INFO
......Customer[123] {Update - Adjusting customer: balance} id: 123, name: Test Customer 1797814723087, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a706f50  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,095 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2470)   										 - 2026-12-20 16:58:43,095 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2470)   										 - 2026-12-20 16:58:43,096 - logic_logger - INFO
....Order[216] {AfterFlush Event} id: 216, notes: test order 1797814723089, customer_id: 123, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667890  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,096 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f08d0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,099 - logic_logger - INFO
..Order[216] {Update - client} id: 216, notes: test order 1797814723089, customer_id: 123, CreatedOn: 2026-12-20, date_shipped:  [None-->] 2026-12-20 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667650  session: 0x10a6f08d0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,099 - logic_logger - INFO
....Customer[123] {Update - Adjusting customer: balance} id: 123, name: Test Customer 1797814723087, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a705750  session: 0x10a6f08d0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,099 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f08d0)   										 - 2026-12-20 16:58:43,099 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f08d0)   										 - 2026-12-20 16:58:43,099 - logic_logger - INFO
..Order[216] {AfterFlush Event} id: 216, notes: test order 1797814723089, customer_id: 123, CreatedOn: 2026-12-20, date_shipped:  [None-->] 2026-12-20 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667650  session: 0x10a6f08d0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,099 - logic_logger - INFO
..Order[216] {publish_kafka_message: topic='order_shipping', key={'id': 216}} id: 216, notes: test order 1797814723089, customer_id: 123, CreatedOn: 2026-12-20, date_shipped:  [None-->] 2026-12-20 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667650  session: 0x10a6f08d0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,106 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f06b0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,109 - logic_logger - INFO
..Order[216] {Update - client} id: 216, notes: test order 1797814723089, customer_id: 123, CreatedOn: 2026-12-20, date_shipped:  [2026-12-20-->] None, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667920  session: 0x10a6f06b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,109 - logic_logger - INFO
....Customer[123] {Update - Adjusting customer: balance} id: 123, name: Test Customer 1797814723087, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10b0c4a50  session: 0x10a6f06b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,109 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f06b0)   										 - 2026-12-20 16:58:43,109 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f06b0)   										 - 2026-12-20 16:58:43,109 - logic_logger - INFO
..Order[216] {AfterFlush Event} id: 216, notes: test order 1797814723089, customer_id: 123, CreatedOn: 2026-12-20, date_shipped:  [2026-12-20-->] None, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667920  session: 0x10a6f06b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,109 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Shipping an order publishes it to order_shipping (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a6f0af0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,117 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814723116, customer_id: 124, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a667ad0  session: 0x10a6f0af0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,117 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814723116, customer_id: 124, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a667ad0  session: 0x10a6f0af0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,118 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814723116, customer_id: 124, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a667ad0  session: 0x10a6f0af0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,118 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [92-->] 93, order_amount: 25630.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c310  session: 0x10a6f0af0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,118 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [92-->] 93, order_amount: 25630.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c310  session: 0x10a6f0af0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,118 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [92-->] 93, order_amount: 25630.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c310  session: 0x10a6f0af0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,118 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f0af0)   										 - 2026-12-20 16:58:43,118 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f0af0)   										 - 2026-12-20 16:58:43,119 - logic_logger - INFO
..Order[217] {AfterFlush Event} id: 217, notes: test order 1797814723116, customer_id: 124, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a667ad0  session: 0x10a6f0af0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,119 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3020) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,121 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 217, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a7078d0  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,121 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 217, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a7078d0  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,122 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 217, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a7078d0  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,122 - logic_logger - INFO
....Order[217] {Update - Adjusting order: amount_total} id: 217, notes: test order 1797814723116, customer_id: 124, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a3e2180  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,122 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 93, order_amount:  [25630.00-->] 25930.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,122 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 93, order_amount:  [25630.00-->] 25930.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,122 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 93, order_amount:  [25630.00-->] 25930.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,122 - logic_logger - INFO
......Customer[124] {Update - Adjusting customer: balance} id: 124, name: Test Customer 1797814723114, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a6e8850  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,122 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3020)   										 - 2026-12-20 16:58:43,123 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3020)   										 - 2026-12-20 16:58:43,123 - logic_logger - INFO
....Order[217] {AfterFlush Event} id: 217, notes: test order 1797814723116, customer_id: 124, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a3e2180  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,123 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2e00) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,126 - logic_logger - INFO
..Order[217] {Update - client} id: 217, notes: test order 1797814723116, customer_id: 124, CreatedOn: 2026-12-20, date_shipped:  [None-->] 2026-12-20 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667c80  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,126 - logic_logger - INFO
....Customer[124] {Update - Adjusting customer: balance} id: 124, name: Test Customer 1797814723114, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a6eba50  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,126 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2e00)   										 - 2026-12-20 16:58:43,126 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2e00)   										 - 2026-12-20 16:58:43,127 - logic_logger - INFO
..Order[217] {AfterFlush Event} id: 217, notes: test order 1797814723116, customer_id: 124, CreatedOn: 2026-12-20, date_shipped:  [None-->] 2026-12-20 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667c80  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,127 - logic_logger - INFO
..Order[217] {publish_kafka_message: topic='order_shipping', key={'id': 217}} id: 217, notes: test order 1797814723116, customer_id: 124, CreatedOn: 2026-12-20, date_shipped:  [None-->] 2026-12-20 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667c80  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,128 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: An unshipped order is not published (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a6f06b0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,654 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814723652, customer_id: 125, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a667920  session: 0x10a6f06b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,654 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814723652, customer_id: 125, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a667920  session: 0x10a6f06b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,655 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814723652, customer_id: 125, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a667920  session: 0x10a6f06b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,655 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [93-->] 94, order_amount: 25930.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c3c0  session: 0x10a6f06b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,656 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [93-->] 94, order_amount: 25930.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c3c0  session: 0x10a6f06b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,656 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [93-->] 94, order_amount: 25930.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c3c0  session: 0x10a6f06b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,656 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f06b0)   										 - 2026-12-20 16:58:43,656 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f06b0)   										 - 2026-12-20 16:58:43,657 - logic_logger - INFO
..Order[218] {AfterFlush Event} id: 218, notes: test order 1797814723652, customer_id: 125, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a667920  session: 0x10a6f06b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,657 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f08d0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,662 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 218, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a414ed0  session: 0x10a6f08d0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,662 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 218, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a414ed0  session: 0x10a6f08d0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,663 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 218, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a414ed0  session: 0x10a6f08d0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:43,663 - logic_logger - INFO
....Order[218] {Update - Adjusting order: amount_total} id: 218, notes: test order 1797814723652, customer_id: 125, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a6679b0  session: 0x10a6f08d0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,663 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 94, order_amount:  [25930.00-->] 26230.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c470  session: 0x10a6f08d0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,663 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 94, order_amount:  [25930.00-->] 26230.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c470  session: 0x10a6f08d0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,664 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 94, order_amount:  [25930.00-->] 26230.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c470  session: 0x10a6f08d0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,664 - logic_logger - INFO
......Customer[125] {Update - Adjusting customer: balance} id: 125, name: Test Customer 1797814723642, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a68b650  session: 0x10a6f08d0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,664 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f08d0)   										 - 2026-12-20 16:58:43,664 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f08d0)   										 - 2026-12-20 16:58:43,665 - logic_logger - INFO
....Order[218] {AfterFlush Event} id: 218, notes: test order 1797814723652, customer_id: 125, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a6679b0  session: 0x10a6f08d0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,665 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f0270) (sqlalchemy before_flush)			 - 2026-12-20 16:58:43,670 - logic_logger - INFO
..Order[218] {Update - client} id: 218, notes:  [test order 1797814723652-->] changed notes 1797814723668, customer_id: 125, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667a40  session: 0x10a6f0270  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,670 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f0270)   										 - 2026-12-20 16:58:43,670 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f0270)   										 - 2026-12-20 16:58:43,671 - logic_logger - INFO
..Order[218] {AfterFlush Event} id: 218, notes:  [test order 1797814723652-->] changed notes 1797814723668, customer_id: 125, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667a40  session: 0x10a6f0270  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:43,671 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Changing a shipped order does not publish it again (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a6f1040) (sqlalchemy before_flush)			 - 2026-12-20 16:58:44,197 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814724194, customer_id: 126, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a667890  session: 0x10a6f1040  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,197 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814724194, customer_id: 126, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a667890  session: 0x10a6f1040  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,197 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814724194, customer_id: 126, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a667890  session: 0x10a6f1040  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,197 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [94-->] 95, order_amount: 26230.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c520  session: 0x10a6f1040  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,198 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [94-->] 95, order_amount: 26230.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c520  session: 0x10a6f1040  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,198 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [94-->] 95, order_amount: 26230.00, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c520  session: 0x10a6f1040  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,198 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f1040)   										 - 2026-12-20 16:58:44,198 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f1040)   										 - 2026-12-20 16:58:44,199 - logic_logger - INFO
..Order[219] {AfterFlush Event} id: 219, notes: test order 1797814724194, customer_id: 126, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a667890  session: 0x10a6f1040  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,199 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f1260) (sqlalchemy before_flush)			 - 2026-12-20 16:58:44,204 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 219, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a6bf3d0  session: 0x10a6f1260  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,204 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 219, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a6bf3d0  session: 0x10a6f1260  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,205 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 219, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a6bf3d0  session: 0x10a6f1260  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,205 - logic_logger - INFO
....Order[219] {Update - Adjusting order: amount_total} id: 219, notes: test order 1797814724194, customer_id: 126, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664c20  session: 0x10a6f1260  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,205 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 95, order_amount:  [26230.00-->] 26530.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c5d0  session: 0x10a6f1260  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,206 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 95, order_amount:  [26230.00-->] 26530.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c5d0  session: 0x10a6f1260  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,206 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 95, order_amount:  [26230.00-->] 26530.0000000000, message_received_count: 17, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c5d0  session: 0x10a6f1260  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,206 - logic_logger - INFO
......Customer[126] {Update - Adjusting customer: balance} id: 126, name: Test Customer 1797814724186, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10b0c6a50  session: 0x10a6f1260  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,206 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f1260)   										 - 2026-12-20 16:58:44,207 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f1260)   										 - 2026-12-20 16:58:44,207 - logic_logger - INFO
....Order[219] {AfterFlush Event} id: 219, notes: test order 1797814724194, customer_id: 126, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a664c20  session: 0x10a6f1260  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,208 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f1480) (sqlalchemy before_flush)			 - 2026-12-20 16:58:44,213 - logic_logger - INFO
..Order[219] {Update - client} id: 219, notes: test order 1797814724194, customer_id: 126, CreatedOn: 2026-12-20, date_shipped:  [None-->] 2026-12-20 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667650  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,213 - logic_logger - INFO
....Customer[126] {Update - Adjusting customer: balance} id: 126, name: Test Customer 1797814724186, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10b0c7b50  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,213 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f1480)   										 - 2026-12-20 16:58:44,213 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f1480)   										 - 2026-12-20 16:58:44,214 - logic_logger - INFO
..Order[219] {AfterFlush Event} id: 219, notes: test order 1797814724194, customer_id: 126, CreatedOn: 2026-12-20, date_shipped:  [None-->] 2026-12-20 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667650  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,214 - logic_logger - INFO
..Order[219] {publish_kafka_message: topic='order_shipping', key={'id': 219}} id: 219, notes: test order 1797814724194, customer_id: 126, CreatedOn: 2026-12-20, date_shipped:  [None-->] 2026-12-20 00:00:00, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667650  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,217 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f16a0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:44,222 - logic_logger - INFO
..Order[219] {Update - client} id: 219, notes:  [test order 1797814724194-->] changed notes 1797814724220, customer_id: 126, CreatedOn: 2026-12-20, date_shipped: 2026-12-20, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667bf0  session: 0x10a6f16a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,222 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f16a0)   										 - 2026-12-20 16:58:44,222 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f16a0)   										 - 2026-12-20 16:58:44,222 - logic_logger - INFO
..Order[219] {AfterFlush Event} id: 219, notes:  [test order 1797814724194-->] changed notes 1797814724220, customer_id: 126, CreatedOn: 2026-12-20, date_shipped: 2026-12-20, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667bf0  session: 0x10a6f16a0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,222 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Kafka Subscribe Order Integration  

&nbsp;
&nbsp;

#### Scenario: Order message for a known customer creates the order ✅ (0.56 s)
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
    1. Derive DailyFlow.message_processed_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_processed_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    2. Derive DailyFlow.message_pending_count as Formula (1): Rule.formula(derive=models.DailyFlow.message_pend [...]  
    3. Derive DailyFlow.message_received_count as Count(OrderB2bMessage Where  - None, insert_parent)  
    4. Derive DailyFlow.message_rejected_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_rejected_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    5. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    6. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  OrderB2bMessage  
    7. RowEvent OrderB2bMessage._publish_order_b2b() name: order_b2b_publish  
  Customer  
    8. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    11. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    12. RowEvent Order.send_row_to_kafka() name: shipping_publish  
```
**Logic Log** in Scenario: Order message for a known customer creates the order (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a3020) (sqlalchemy before_flush)			 - 2026-12-20 16:58:44,754 - logic_logger - INFO
..OrderB2bMessage[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1797814724738", "Notes": "message 1797814724747", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a29e250  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,754 - logic_logger - INFO
..OrderB2bMessage[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2026-12-20 16:58:44.754359, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814724738", "Notes": "message 1797814724747", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a29e250  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,754 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: message_received_count} day: 2026-12-20, order_count: 95, order_amount: 26530.00, message_received_count:  [17-->] 18, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c520  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,758 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula message_pending_count} day: 2026-12-20, order_count: 95, order_amount: 26530.00, message_received_count:  [17-->] 18, message_processed_count: 8, message_rejected_count: 3, message_pending_count:  [6-->] 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c520  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,758 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 95, order_amount: 26530.00, message_received_count:  [17-->] 18, message_processed_count: 8, message_rejected_count: 3, message_pending_count:  [6-->] 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c520  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,758 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3020)   										 - 2026-12-20 16:58:44,758 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3020)   										 - 2026-12-20 16:58:44,761 - logic_logger - INFO
..OrderB2bMessage[71] {AfterFlush Event} id: 71, CreatedOn: 2026-12-20 16:58:44.754359, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814724738", "Notes": "message 1797814724747", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a29e250  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,761 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2470) (sqlalchemy before_flush)			 - 2026-12-20 16:58:44,771 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: message 1797814724747, customer_id: 127, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a667d10  session: 0x10a3a2470  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,771 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: message 1797814724747, customer_id: 127, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a667d10  session: 0x10a3a2470  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,771 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: message 1797814724747, customer_id: 127, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a667d10  session: 0x10a3a2470  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,771 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [95-->] 96, order_amount: 26530.00, message_received_count: 18, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,772 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [95-->] 96, order_amount: 26530.00, message_received_count: 18, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,772 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [95-->] 96, order_amount: 26530.00, message_received_count: 18, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,772 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10a2345d0  session: 0x10a3a2470  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,772 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10a2345d0  session: 0x10a3a2470  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,773 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10a2345d0  session: 0x10a3a2470  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,773 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: message 1797814724747, customer_id: 127, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0-->] 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667d10  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,773 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 96, order_amount:  [26530.00-->] 26620.0000000000, message_received_count: 18, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,773 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 96, order_amount:  [26530.00-->] 26620.0000000000, message_received_count: 18, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,773 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 96, order_amount:  [26530.00-->] 26620.0000000000, message_received_count: 18, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,773 - logic_logger - INFO
......Customer[127] {Update - Adjusting customer: balance} id: 127, name: Test Customer 1797814724738, balance:  [0E-10-->] 90.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10b0c5cd0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,773 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 1, quantity: 1, amount: None, unit_price: None  row: 0x10a6bf8d0  session: 0x10a3a2470  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,773 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000  row: 0x10a6bf8d0  session: 0x10a3a2470  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,774 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000  row: 0x10a6bf8d0  session: 0x10a3a2470  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,774 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: message 1797814724747, customer_id: 127, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [90.0000000000-->] 240.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667d10  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,774 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 96, order_amount:  [26620.0000000000-->] 26770.0000000000, message_received_count: 18, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,774 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 96, order_amount:  [26620.0000000000-->] 26770.0000000000, message_received_count: 18, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,774 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 96, order_amount:  [26620.0000000000-->] 26770.0000000000, message_received_count: 18, message_processed_count: 8, message_rejected_count: 3, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,774 - logic_logger - INFO
......Customer[127] {Update - Adjusting customer: balance} id: 127, name: Test Customer 1797814724738, balance:  [90.0000000000-->] 240.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10b0c5cd0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,774 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2470)   										 - 2026-12-20 16:58:44,774 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2470)   										 - 2026-12-20 16:58:44,776 - logic_logger - INFO
..Order[220] {AfterFlush Event} id: 220, notes: message 1797814724747, customer_id: 127, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 240.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667d10  session: 0x10a3a2470  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:44,776 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2470) (sqlalchemy before_flush)			 - 2026-12-20 16:58:44,777 - logic_logger - INFO
..OrderB2bMessage[71] {Update - client} id: 71, CreatedOn: 2026-12-20 16:58:44.754359, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814724738", "Notes": "message 1797814724747", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10a6e8650  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,777 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: message_processed_count} day: 2026-12-20, order_count: 96, order_amount: 26770.0000000000, message_received_count: 18, message_processed_count:  [8-->] 9, message_rejected_count: 3, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,777 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula message_pending_count} day: 2026-12-20, order_count: 96, order_amount: 26770.0000000000, message_received_count: 18, message_processed_count:  [8-->] 9, message_rejected_count: 3, message_pending_count:  [7-->] 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,777 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 96, order_amount: 26770.0000000000, message_received_count: 18, message_processed_count:  [8-->] 9, message_rejected_count: 3, message_pending_count:  [7-->] 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,777 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2470)   										 - 2026-12-20 16:58:44,777 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2470)   										 - 2026-12-20 16:58:44,778 - logic_logger - INFO
..OrderB2bMessage[71] {AfterFlush Event} id: 71, CreatedOn: 2026-12-20 16:58:44.754359, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814724738", "Notes": "message 1797814724747", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10a6e8650  session: 0x10a3a2470  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:44,778 - logic_logger - INFO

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
    1. Derive DailyFlow.message_processed_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_processed_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    2. Derive DailyFlow.message_pending_count as Formula (1): Rule.formula(derive=models.DailyFlow.message_pend [...]  
    3. Derive DailyFlow.message_received_count as Count(OrderB2bMessage Where  - None, insert_parent)  
    4. Derive DailyFlow.message_rejected_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_rejected_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
  OrderB2bMessage  
    5. RowEvent OrderB2bMessage._publish_order_b2b() name: order_b2b_publish  
```
**Logic Log** in Scenario: Order message for an unknown customer is kept with its error (live Kafka only) (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a3130) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,301 - logic_logger - INFO
..OrderB2bMessage[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Unknown Partner 1797814725296", "Notes": "message 1797814725296", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a65fbd0  session: 0x10a3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,301 - logic_logger - INFO
..OrderB2bMessage[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2026-12-20 16:58:45.301858, CreatedOnDay: 2026-12-20, payload: {"Account": "Unknown Partner 1797814725296", "Notes": "message 1797814725296", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a65fbd0  session: 0x10a3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,301 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: message_received_count} day: 2026-12-20, order_count: 96, order_amount: 26770.00, message_received_count:  [18-->] 19, message_processed_count: 9, message_rejected_count: 3, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,302 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula message_pending_count} day: 2026-12-20, order_count: 96, order_amount: 26770.00, message_received_count:  [18-->] 19, message_processed_count: 9, message_rejected_count: 3, message_pending_count:  [6-->] 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,302 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 96, order_amount: 26770.00, message_received_count:  [18-->] 19, message_processed_count: 9, message_rejected_count: 3, message_pending_count:  [6-->] 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,302 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3130)   										 - 2026-12-20 16:58:45,303 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3130)   										 - 2026-12-20 16:58:45,306 - logic_logger - INFO
..OrderB2bMessage[72] {AfterFlush Event} id: 72, CreatedOn: 2026-12-20 16:58:45.301858, CreatedOnDay: 2026-12-20, payload: {"Account": "Unknown Partner 1797814725296", "Notes": "message 1797814725296", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a65fbd0  session: 0x10a3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,308 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f1260) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,314 - logic_logger - INFO
..OrderB2bMessage[72] {Update - client} id: 72, CreatedOn: 2026-12-20 16:58:45.301858, CreatedOnDay: 2026-12-20, payload: {"Account": "Unknown Partner 1797814725296", "Notes": "message 1797814725296", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [None-->] resolve_lookups: no Customer found for fk_col='customer_id' from source fields  row: 0x10a6e97d0  session: 0x10a6f1260  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,314 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: message_rejected_count} day: 2026-12-20, order_count: 96, order_amount: 26770.00, message_received_count: 19, message_processed_count: 9, message_rejected_count:  [3-->] 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c940  session: 0x10a6f1260  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,315 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula message_pending_count} day: 2026-12-20, order_count: 96, order_amount: 26770.00, message_received_count: 19, message_processed_count: 9, message_rejected_count:  [3-->] 4, message_pending_count:  [7-->] 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c940  session: 0x10a6f1260  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,315 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 96, order_amount: 26770.00, message_received_count: 19, message_processed_count: 9, message_rejected_count:  [3-->] 4, message_pending_count:  [7-->] 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c940  session: 0x10a6f1260  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,315 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f1260)   										 - 2026-12-20 16:58:45,315 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f1260)   										 - 2026-12-20 16:58:45,316 - logic_logger - INFO
..OrderB2bMessage[72] {AfterFlush Event} id: 72, CreatedOn: 2026-12-20 16:58:45.301858, CreatedOnDay: 2026-12-20, payload: {"Account": "Unknown Partner 1797814725296", "Notes": "message 1797814725296", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [None-->] resolve_lookups: no Customer found for fk_col='customer_id' from source fields  row: 0x10a6e97d0  session: 0x10a6f1260  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,316 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: A new order is counted in today's totals (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a3130) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,849 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814725848, customer_id: 129, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a667ec0  session: 0x10a3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,849 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814725848, customer_id: 129, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a667ec0  session: 0x10a3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,849 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814725848, customer_id: 129, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a667ec0  session: 0x10a3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,849 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [96-->] 97, order_amount: 26770.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,850 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [96-->] 97, order_amount: 26770.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,850 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [96-->] 97, order_amount: 26770.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,850 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3130)   										 - 2026-12-20 16:58:45,850 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3130)   										 - 2026-12-20 16:58:45,851 - logic_logger - INFO
..Order[221] {AfterFlush Event} id: 221, notes: test order 1797814725848, customer_id: 129, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a667ec0  session: 0x10a3a3130  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,851 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2e00) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,855 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 221, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a707dd0  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,855 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 221, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a707dd0  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,856 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 221, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a707dd0  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,856 - logic_logger - INFO
....Order[221] {Update - Adjusting order: amount_total} id: 221, notes: test order 1797814725848, customer_id: 129, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a6679b0  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,856 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 97, order_amount:  [26770.00-->] 27070.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c5d0  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,856 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 97, order_amount:  [26770.00-->] 27070.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c5d0  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,856 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 97, order_amount:  [26770.00-->] 27070.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c5d0  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,856 - logic_logger - INFO
......Customer[129] {Update - Adjusting customer: balance} id: 129, name: Test Customer 1797814725834, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10b0c4c50  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,857 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2e00)   										 - 2026-12-20 16:58:45,857 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2e00)   										 - 2026-12-20 16:58:45,857 - logic_logger - INFO
....Order[221] {AfterFlush Event} id: 221, notes: test order 1797814725848, customer_id: 129, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a6679b0  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,858 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Deleting an order removes it from today's totals (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a6f06b0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,898 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814725897, customer_id: 131, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10b0e9400  session: 0x10a6f06b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,898 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814725897, customer_id: 131, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10b0e9400  session: 0x10a6f06b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,898 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814725897, customer_id: 131, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0e9400  session: 0x10a6f06b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,898 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [98-->] 99, order_amount: 27520.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d180  session: 0x10a6f06b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,898 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [98-->] 99, order_amount: 27520.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d180  session: 0x10a6f06b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,898 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [98-->] 99, order_amount: 27520.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d180  session: 0x10a6f06b0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,898 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f06b0)   										 - 2026-12-20 16:58:45,899 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f06b0)   										 - 2026-12-20 16:58:45,899 - logic_logger - INFO
..Order[223] {AfterFlush Event} id: 223, notes: test order 1797814725897, customer_id: 131, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0e9400  session: 0x10a6f06b0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,899 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3570) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,902 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 223, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10b0decd0  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,902 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 223, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10b0decd0  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,902 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 223, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10b0decd0  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,902 - logic_logger - INFO
....Order[223] {Update - Adjusting order: amount_total} id: 223, notes: test order 1797814725897, customer_id: 131, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a6679b0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,902 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 99, order_amount:  [27520.00-->] 27820.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d0d0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,903 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount:  [27520.00-->] 27820.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d0d0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,903 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount:  [27520.00-->] 27820.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d0d0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,903 - logic_logger - INFO
......Customer[131] {Update - Adjusting customer: balance} id: 131, name: Test Customer 1797814725894, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10b0dc450  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,903 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3570)   										 - 2026-12-20 16:58:45,903 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3570)   										 - 2026-12-20 16:58:45,904 - logic_logger - INFO
....Order[223] {AfterFlush Event} id: 223, notes: test order 1797814725897, customer_id: 131, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a6679b0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,904 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3020) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,910 - logic_logger - INFO
..Item[303] {Delete - client} id: 303, order_id: 223, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10b0dedd0  session: 0x10a3a3020  ins_upd_dlt: dlt, initial: dlt - 2026-12-20 16:58:45,910 - logic_logger - INFO
....Order[223] {Update - Adjusting order: amount_total} id: 223, notes: test order 1797814725897, customer_id: 131, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, CreatedOnDay: 2026-12-20  row: 0x10a667ec0  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,910 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 99, order_amount:  [27820.00-->] 27520.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c940  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,911 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount:  [27820.00-->] 27520.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c940  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,911 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount:  [27820.00-->] 27520.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c940  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,911 - logic_logger - INFO
......Customer[131] {Update - Adjusting customer: balance} id: 131, name: Test Customer 1797814725894, balance:  [300.0000000000-->] 0E-10, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10b0c54d0  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,911 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3020)   										 - 2026-12-20 16:58:45,911 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3020)   										 - 2026-12-20 16:58:45,911 - logic_logger - INFO
....Order[223] {AfterFlush Event} id: 223, notes: test order 1797814725897, customer_id: 131, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10, CreatedOnDay: 2026-12-20  row: 0x10a667ec0  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,912 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f1480) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,913 - logic_logger - INFO
..Order[223] {Delete - client} id: 223, notes: test order 1797814725897, customer_id: 131, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0E-10, CreatedOnDay: 2026-12-20  row: 0x10a667c80  session: 0x10a6f1480  ins_upd_dlt: dlt, initial: dlt - 2026-12-20 16:58:45,914 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [99-->] 98, order_amount: 27520.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d230  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,914 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [99-->] 98, order_amount: 27520.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d230  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,914 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [99-->] 98, order_amount: 27520.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d230  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,914 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f1480)   										 - 2026-12-20 16:58:45,914 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f1480)   										 - 2026-12-20 16:58:45,914 - logic_logger - INFO
..Order[223] {AfterFlush Event} id: 223, notes: test order 1797814725897, customer_id: 131, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0E-10, CreatedOnDay: 2026-12-20  row: 0x10a667c80  session: 0x10a6f1480  ins_upd_dlt: dlt, initial: dlt - 2026-12-20 16:58:45,914 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Moving an order to another day adjusts both days (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a6f0f30) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,924 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814725923, customer_id: 132, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10b0e9880  session: 0x10a6f0f30  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,924 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10b0e9880  session: 0x10a6f0f30  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,924 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0e9880  session: 0x10a6f0f30  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,924 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [98-->] 99, order_amount: 27520.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d020  session: 0x10a6f0f30  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,924 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [98-->] 99, order_amount: 27520.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d020  session: 0x10a6f0f30  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,924 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [98-->] 99, order_amount: 27520.00, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d020  session: 0x10a6f0f30  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,924 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f0f30)   										 - 2026-12-20 16:58:45,924 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f0f30)   										 - 2026-12-20 16:58:45,925 - logic_logger - INFO
..Order[224] {AfterFlush Event} id: 224, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0e9880  session: 0x10a6f0f30  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,925 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f1150) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,927 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 224, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10a4177d0  session: 0x10a6f1150  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,927 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 224, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10a4177d0  session: 0x10a6f1150  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,928 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 224, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10a4177d0  session: 0x10a6f1150  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,928 - logic_logger - INFO
....Order[224] {Update - Adjusting order: amount_total} id: 224, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0e97f0  session: 0x10a6f1150  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,928 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 99, order_amount:  [27520.00-->] 27820.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a6f1150  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,928 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount:  [27520.00-->] 27820.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a6f1150  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,928 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount:  [27520.00-->] 27820.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a6f1150  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,928 - logic_logger - INFO
......Customer[132] {Update - Adjusting customer: balance} id: 132, name: Test Customer 1797814725920, balance:  [0E-10-->] 300.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10a688c50  session: 0x10a6f1150  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,928 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f1150)   										 - 2026-12-20 16:58:45,928 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f1150)   										 - 2026-12-20 16:58:45,929 - logic_logger - INFO
....Order[224] {AfterFlush Event} id: 224, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0e97f0  session: 0x10a6f1150  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,929 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f0490) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,935 - logic_logger - INFO
..Order[224] {Update - client} id: 224, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay:  [2026-12-20-->] 2001-01-01  row: 0x10b0e9520  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,935 - logic_logger - INFO
....DailyFlow[2001-01-01] {Update - Adjusting daily_flow: order_count, order_count, order_amount, order_amount} day: 2001-01-01, order_count:  [3-->] 4, order_amount:  [900.00-->] 1200.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 0, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10a73cec0  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,936 - logic_logger - INFO
....DailyFlow[2001-01-01] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2001-01-01, order_count:  [3-->] 4, order_amount:  [900.00-->] 1200.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 0, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10a73cec0  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,936 - logic_logger - INFO
....DailyFlow[2001-01-01] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2001-01-01, order_count:  [3-->] 4, order_amount:  [900.00-->] 1200.0000000000, message_received_count: 0, message_processed_count: 0, message_rejected_count: 0, message_pending_count: 0, request_received_count: 0, request_processed_count: 0, request_rejected_count: 0, request_pending_count: 0  row: 0x10a73cec0  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,936 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting Old daily_flow} day: 2026-12-20, order_count:  [99-->] 98, order_amount:  [27820.00-->] 27520.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,936 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [99-->] 98, order_amount:  [27820.00-->] 27520.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,936 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [99-->] 98, order_amount:  [27820.00-->] 27520.0000000000, message_received_count: 19, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,936 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f0490)   										 - 2026-12-20 16:58:45,936 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f0490)   										 - 2026-12-20 16:58:45,937 - logic_logger - INFO
..Order[224] {AfterFlush Event} id: 224, notes: test order 1797814725923, customer_id: 132, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay:  [2026-12-20-->] 2001-01-01  row: 0x10b0e9520  session: 0x10a6f0490  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,937 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A processed message is counted ✅ (0.86 s)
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
    1. Derive DailyFlow.message_processed_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_processed_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    2. Derive DailyFlow.message_pending_count as Formula (1): Rule.formula(derive=models.DailyFlow.message_pend [...]  
    3. Derive DailyFlow.message_received_count as Count(OrderB2bMessage Where  - None, insert_parent)  
    4. Derive DailyFlow.message_rejected_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_rejected_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    5. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    6. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  OrderB2bMessage  
    7. RowEvent OrderB2bMessage._publish_order_b2b() name: order_b2b_publish  
  Customer  
    8. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    11. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    12. RowEvent Order.send_row_to_kafka() name: shipping_publish  
```
**Logic Log** in Scenario: A processed message is counted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a3020) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,955 - logic_logger - INFO
..OrderB2bMessage[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1797814725945", "Notes": "message 1797814725952", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a273dd0  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,955 - logic_logger - INFO
..OrderB2bMessage[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2026-12-20 16:58:45.955556, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814725945", "Notes": "message 1797814725952", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a273dd0  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,955 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: message_received_count} day: 2026-12-20, order_count: 98, order_amount: 27520.00, message_received_count:  [19-->] 20, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,955 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula message_pending_count} day: 2026-12-20, order_count: 98, order_amount: 27520.00, message_received_count:  [19-->] 20, message_processed_count: 9, message_rejected_count: 4, message_pending_count:  [6-->] 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,956 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 98, order_amount: 27520.00, message_received_count:  [19-->] 20, message_processed_count: 9, message_rejected_count: 4, message_pending_count:  [6-->] 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42fc0  session: 0x10a3a3020  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,956 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3020)   										 - 2026-12-20 16:58:45,956 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3020)   										 - 2026-12-20 16:58:45,957 - logic_logger - INFO
..OrderB2bMessage[73] {AfterFlush Event} id: 73, CreatedOn: 2026-12-20 16:58:45.955556, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814725945", "Notes": "message 1797814725952", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a273dd0  session: 0x10a3a3020  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,957 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3570) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,962 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: message 1797814725952, customer_id: 133, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10a667ec0  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,962 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: message 1797814725952, customer_id: 133, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10a667ec0  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,962 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: message 1797814725952, customer_id: 133, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10a667ec0  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,962 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [98-->] 99, order_amount: 27520.00, message_received_count: 20, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,962 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [98-->] 99, order_amount: 27520.00, message_received_count: 20, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,962 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [98-->] 99, order_amount: 27520.00, message_received_count: 20, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,962 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10a20a050  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,962 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10a20a050  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,962 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10a20a050  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,963 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: message 1797814725952, customer_id: 133, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0-->] 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667ec0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,963 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 99, order_amount:  [27520.00-->] 27610.0000000000, message_received_count: 20, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,963 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount:  [27520.00-->] 27610.0000000000, message_received_count: 20, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,963 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount:  [27520.00-->] 27610.0000000000, message_received_count: 20, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,963 - logic_logger - INFO
......Customer[133] {Update - Adjusting customer: balance} id: 133, name: Test Customer 1797814725945, balance:  [0E-10-->] 90.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10b0c48d0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,963 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 1, quantity: 1, amount: None, unit_price: None  row: 0x10a6bfe50  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,963 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 1, quantity: 1, amount: None, unit_price: 150.0000000000  row: 0x10a6bfe50  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,963 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 1, quantity: 1, amount: 150.0000000000, unit_price: 150.0000000000  row: 0x10a6bfe50  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,963 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: message 1797814725952, customer_id: 133, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [90.0000000000-->] 240.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667ec0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,963 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 99, order_amount:  [27610.0000000000-->] 27760.0000000000, message_received_count: 20, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,963 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount:  [27610.0000000000-->] 27760.0000000000, message_received_count: 20, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,963 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount:  [27610.0000000000-->] 27760.0000000000, message_received_count: 20, message_processed_count: 9, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,963 - logic_logger - INFO
......Customer[133] {Update - Adjusting customer: balance} id: 133, name: Test Customer 1797814725945, balance:  [90.0000000000-->] 240.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10b0c48d0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,963 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3570)   										 - 2026-12-20 16:58:45,964 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3570)   										 - 2026-12-20 16:58:45,964 - logic_logger - INFO
..Order[225] {AfterFlush Event} id: 225, notes: message 1797814725952, customer_id: 133, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 240.0000000000, CreatedOnDay: 2026-12-20  row: 0x10a667ec0  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:45,964 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3570) (sqlalchemy before_flush)			 - 2026-12-20 16:58:45,965 - logic_logger - INFO
..OrderB2bMessage[73] {Update - client} id: 73, CreatedOn: 2026-12-20 16:58:45.955556, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814725945", "Notes": "message 1797814725952", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10a705950  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,965 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: message_processed_count} day: 2026-12-20, order_count: 99, order_amount: 27760.0000000000, message_received_count: 20, message_processed_count:  [9-->] 10, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,965 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula message_pending_count} day: 2026-12-20, order_count: 99, order_amount: 27760.0000000000, message_received_count: 20, message_processed_count:  [9-->] 10, message_rejected_count: 4, message_pending_count:  [7-->] 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,965 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount: 27760.0000000000, message_received_count: 20, message_processed_count:  [9-->] 10, message_rejected_count: 4, message_pending_count:  [7-->] 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73ce10  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,965 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3570)   										 - 2026-12-20 16:58:45,965 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3570)   										 - 2026-12-20 16:58:45,965 - logic_logger - INFO
..OrderB2bMessage[73] {AfterFlush Event} id: 73, CreatedOn: 2026-12-20 16:58:45.955556, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814725945", "Notes": "message 1797814725952", "Items": [{"Name": "Widget", "QuantityOrdered": 1}, {"Name": "Gadget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10a705950  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:45,965 - logic_logger - INFO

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
    1. Derive DailyFlow.message_processed_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_processed_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    2. Derive DailyFlow.message_pending_count as Formula (1): Rule.formula(derive=models.DailyFlow.message_pend [...]  
    3. Derive DailyFlow.message_received_count as Count(OrderB2bMessage Where  - None, insert_parent)  
    4. Derive DailyFlow.message_rejected_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_rejected_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    5. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    6. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  OrderB2bMessage  
    7. RowEvent OrderB2bMessage._publish_order_b2b() name: order_b2b_publish  
  Customer  
    8. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    11. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    12. RowEvent Order.send_row_to_kafka() name: shipping_publish  
```
**Logic Log** in Scenario: A message set back to not processed is pending (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a6f0f30) (sqlalchemy before_flush)			 - 2026-12-20 16:58:46,816 - logic_logger - INFO
..OrderB2bMessage[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1797814726805", "Notes": "message 1797814726811", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a300350  session: 0x10a6f0f30  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:46,816 - logic_logger - INFO
..OrderB2bMessage[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2026-12-20 16:58:46.816876, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814726805", "Notes": "message 1797814726811", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a300350  session: 0x10a6f0f30  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:46,816 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: message_received_count} day: 2026-12-20, order_count: 99, order_amount: 27760.00, message_received_count:  [20-->] 21, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a6f0f30  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,817 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula message_pending_count} day: 2026-12-20, order_count: 99, order_amount: 27760.00, message_received_count:  [20-->] 21, message_processed_count: 10, message_rejected_count: 4, message_pending_count:  [6-->] 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a6f0f30  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,820 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 99, order_amount: 27760.00, message_received_count:  [20-->] 21, message_processed_count: 10, message_rejected_count: 4, message_pending_count:  [6-->] 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c260  session: 0x10a6f0f30  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,820 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f0f30)   										 - 2026-12-20 16:58:46,821 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f0f30)   										 - 2026-12-20 16:58:46,823 - logic_logger - INFO
..OrderB2bMessage[74] {AfterFlush Event} id: 74, CreatedOn: 2026-12-20 16:58:46.816876, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814726805", "Notes": "message 1797814726811", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a300350  session: 0x10a6f0f30  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:46,824 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2e00) (sqlalchemy before_flush)			 - 2026-12-20 16:58:46,830 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: message 1797814726811, customer_id: 134, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10b0e9a30  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:46,830 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: message 1797814726811, customer_id: 134, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10b0e9a30  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:46,830 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: message 1797814726811, customer_id: 134, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0e9a30  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:46,830 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [99-->] 100, order_amount: 27760.00, message_received_count: 21, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d230  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,831 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [99-->] 100, order_amount: 27760.00, message_received_count: 21, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d230  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,831 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [99-->] 100, order_amount: 27760.00, message_received_count: 21, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d230  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,831 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10a6bf1d0  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:46,831 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10a6bf1d0  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:46,832 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10a6bf1d0  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:46,832 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: message 1797814726811, customer_id: 134, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0-->] 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0e9a30  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,832 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 100, order_amount:  [27760.00-->] 27850.0000000000, message_received_count: 21, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d230  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,832 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 100, order_amount:  [27760.00-->] 27850.0000000000, message_received_count: 21, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d230  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,832 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 100, order_amount:  [27760.00-->] 27850.0000000000, message_received_count: 21, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d230  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,832 - logic_logger - INFO
......Customer[134] {Update - Adjusting customer: balance} id: 134, name: Test Customer 1797814726805, balance:  [0E-10-->] 90.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10b0c4850  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,832 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2e00)   										 - 2026-12-20 16:58:46,833 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2e00)   										 - 2026-12-20 16:58:46,833 - logic_logger - INFO
..Order[226] {AfterFlush Event} id: 226, notes: message 1797814726811, customer_id: 134, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0e9a30  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:46,834 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2e00) (sqlalchemy before_flush)			 - 2026-12-20 16:58:46,834 - logic_logger - INFO
..OrderB2bMessage[74] {Update - client} id: 74, CreatedOn: 2026-12-20 16:58:46.816876, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814726805", "Notes": "message 1797814726811", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10a6e8bd0  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,834 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: message_processed_count} day: 2026-12-20, order_count: 100, order_amount: 27850.0000000000, message_received_count: 21, message_processed_count:  [10-->] 11, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d230  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,834 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula message_pending_count} day: 2026-12-20, order_count: 100, order_amount: 27850.0000000000, message_received_count: 21, message_processed_count:  [10-->] 11, message_rejected_count: 4, message_pending_count:  [7-->] 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d230  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,834 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 100, order_amount: 27850.0000000000, message_received_count: 21, message_processed_count:  [10-->] 11, message_rejected_count: 4, message_pending_count:  [7-->] 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d230  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,834 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2e00)   										 - 2026-12-20 16:58:46,835 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2e00)   										 - 2026-12-20 16:58:46,835 - logic_logger - INFO
..OrderB2bMessage[74] {AfterFlush Event} id: 74, CreatedOn: 2026-12-20 16:58:46.816876, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814726805", "Notes": "message 1797814726811", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10a6e8bd0  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:46,835 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3130) (sqlalchemy before_flush)			 - 2026-12-20 16:58:47,353 - logic_logger - INFO
..OrderB2bMessage[74] {Update - client} id: 74, CreatedOn: 2026-12-20 16:58:46.816876, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814726805", "Notes": "message 1797814726811", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed:  [True-->] False, error_text: None  row: 0x10a688ad0  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:47,353 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: message_processed_count} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count: 21, message_processed_count:  [11-->] 10, message_rejected_count: 4, message_pending_count: 6, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73cec0  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:47,354 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula message_pending_count} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count: 21, message_processed_count:  [11-->] 10, message_rejected_count: 4, message_pending_count:  [6-->] 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73cec0  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:47,354 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count: 21, message_processed_count:  [11-->] 10, message_rejected_count: 4, message_pending_count:  [6-->] 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73cec0  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:47,354 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3130)   										 - 2026-12-20 16:58:47,354 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3130)   										 - 2026-12-20 16:58:47,355 - logic_logger - INFO
..OrderB2bMessage[74] {AfterFlush Event} id: 74, CreatedOn: 2026-12-20 16:58:46.816876, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814726805", "Notes": "message 1797814726811", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed:  [True-->] False, error_text: None  row: 0x10a688ad0  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:47,355 - logic_logger - INFO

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
    1. Derive DailyFlow.message_processed_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_processed_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    2. Derive DailyFlow.message_pending_count as Formula (1): Rule.formula(derive=models.DailyFlow.message_pend [...]  
    3. Derive DailyFlow.message_received_count as Count(OrderB2bMessage Where  - None, insert_parent)  
    4. Derive DailyFlow.message_rejected_count as Count(OrderB2bMessage Where Rule.count(derive=models.DailyFlow.message_rejected_count, as_count_of=models.OrderB2bMessage, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
  OrderB2bMessage  
    5. RowEvent OrderB2bMessage._publish_order_b2b() name: order_b2b_publish  
```
**Logic Log** in Scenario: A rejected message is counted, and clearing its error makes it pending (live Kafka only) (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a6f1040) (sqlalchemy before_flush)			 - 2026-12-20 16:58:47,702 - logic_logger - INFO
..OrderB2bMessage[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Unknown Partner 1797814727698", "Notes": "message 1797814727698", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a273dd0  session: 0x10a6f1040  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:47,702 - logic_logger - INFO
..OrderB2bMessage[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2026-12-20 16:58:47.702277, CreatedOnDay: 2026-12-20, payload: {"Account": "Unknown Partner 1797814727698", "Notes": "message 1797814727698", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a273dd0  session: 0x10a6f1040  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:47,702 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: message_received_count} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count:  [21-->] 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42780  session: 0x10a6f1040  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:47,702 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula message_pending_count} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count:  [21-->] 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count:  [7-->] 8, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42780  session: 0x10a6f1040  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:47,702 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count:  [21-->] 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count:  [7-->] 8, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x109e42780  session: 0x10a6f1040  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:47,703 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f1040)   										 - 2026-12-20 16:58:47,703 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f1040)   										 - 2026-12-20 16:58:47,706 - logic_logger - INFO
..OrderB2bMessage[75] {AfterFlush Event} id: 75, CreatedOn: 2026-12-20 16:58:47.702277, CreatedOnDay: 2026-12-20, payload: {"Account": "Unknown Partner 1797814727698", "Notes": "message 1797814727698", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a273dd0  session: 0x10a6f1040  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:47,706 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a2e00) (sqlalchemy before_flush)			 - 2026-12-20 16:58:47,711 - logic_logger - INFO
..OrderB2bMessage[75] {Update - client} id: 75, CreatedOn: 2026-12-20 16:58:47.702277, CreatedOnDay: 2026-12-20, payload: {"Account": "Unknown Partner 1797814727698", "Notes": "message 1797814727698", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [None-->] resolve_lookups: no Customer found for fk_col='customer_id' from source fields  row: 0x10b1264d0  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:47,711 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: message_rejected_count} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count: 22, message_processed_count: 10, message_rejected_count:  [4-->] 5, message_pending_count: 8, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c940  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:47,712 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula message_pending_count} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count: 22, message_processed_count: 10, message_rejected_count:  [4-->] 5, message_pending_count:  [8-->] 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c940  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:47,712 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count: 22, message_processed_count: 10, message_rejected_count:  [4-->] 5, message_pending_count:  [8-->] 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73c940  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:47,712 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2e00)   										 - 2026-12-20 16:58:47,712 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2e00)   										 - 2026-12-20 16:58:47,712 - logic_logger - INFO
..OrderB2bMessage[75] {AfterFlush Event} id: 75, CreatedOn: 2026-12-20 16:58:47.702277, CreatedOnDay: 2026-12-20, payload: {"Account": "Unknown Partner 1797814727698", "Notes": "message 1797814727698", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [None-->] resolve_lookups: no Customer found for fk_col='customer_id' from source fields  row: 0x10b1264d0  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:47,712 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3130) (sqlalchemy before_flush)			 - 2026-12-20 16:58:48,550 - logic_logger - INFO
..OrderB2bMessage[75] {Update - client} id: 75, CreatedOn: 2026-12-20 16:58:47.702277, CreatedOnDay: 2026-12-20, payload: {"Account": "Unknown Partner 1797814727698", "Notes": "message 1797814727698", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [resolve_lookups: no Customer found for fk_col='customer_id' from source fields-->] None  row: 0x10b127650  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,550 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: message_rejected_count} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count: 22, message_processed_count: 10, message_rejected_count:  [5-->] 4, message_pending_count: 7, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d2e0  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,551 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula message_pending_count} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count: 22, message_processed_count: 10, message_rejected_count:  [5-->] 4, message_pending_count:  [7-->] 8, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d2e0  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,551 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count: 22, message_processed_count: 10, message_rejected_count:  [5-->] 4, message_pending_count:  [7-->] 8, request_received_count: 20, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d2e0  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,551 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3130)   										 - 2026-12-20 16:58:48,551 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3130)   										 - 2026-12-20 16:58:48,552 - logic_logger - INFO
..OrderB2bMessage[75] {AfterFlush Event} id: 75, CreatedOn: 2026-12-20 16:58:47.702277, CreatedOnDay: 2026-12-20, payload: {"Account": "Unknown Partner 1797814727698", "Notes": "message 1797814727698", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text:  [resolve_lookups: no Customer found for fk_col='customer_id' from source fields-->] None  row: 0x10b127650  session: 0x10a3a3130  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,552 - logic_logger - INFO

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
    1. Derive DailyFlow.request_rejected_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_rejected_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    2. Derive DailyFlow.request_received_count as Count(OrderB2bRequest Where  - None, insert_parent)  
    3. Derive DailyFlow.request_pending_count as Formula (2): Rule.formula(derive=models.DailyFlow.request_pend [...]  
    4. Derive DailyFlow.request_processed_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_processed_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    5. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    6. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Customer  
    7. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
    8. Constraint Customer.credit_limit_check  
  Item  
    9. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    10. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    11. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    12. RowEvent Order.send_row_to_kafka() name: shipping_publish  
```
**Logic Log** in Scenario: Accepted and rejected requests are counted (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a6f1480) (sqlalchemy before_flush)			 - 2026-12-20 16:58:48,891 - logic_logger - INFO
..OrderB2bRequest[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1797814728880", "Notes": "partner order 1797814728890", "Items": [{"Name": "Gadget", "QuantityOrdered": 2}]}, is_processed: False, error_text: None  row: 0x10a65fbd0  session: 0x10a6f1480  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,891 - logic_logger - INFO
..OrderB2bRequest[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2026-12-20 16:58:48.892004, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814728880", "Notes": "partner order 1797814728890", "Items": [{"Name": "Gadget", "QuantityOrdered": 2}]}, is_processed: False, error_text: None  row: 0x10a65fbd0  session: 0x10a6f1480  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,892 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: request_received_count} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count:  [20-->] 21, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73cf70  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,892 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count:  [20-->] 21, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73cf70  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,892 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula request_pending_count} day: 2026-12-20, order_count: 100, order_amount: 27850.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count:  [20-->] 21, request_processed_count: 8, request_rejected_count: 9, request_pending_count:  [3-->] 4  row: 0x10a73cf70  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,892 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f1480)   										 - 2026-12-20 16:58:48,892 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f1480)   										 - 2026-12-20 16:58:48,893 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f1480) (sqlalchemy before_flush)			 - 2026-12-20 16:58:48,896 - logic_logger - INFO
..Product[1] {Update - client} id: 1, name: Gadget, count_suppliers: 0, unit_price: 150.0000000000  row: 0x10a6d7c40  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,896 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: partner order 1797814728890, customer_id: 136, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10b0ea060  session: 0x10a6f1480  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,896 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: partner order 1797814728890, customer_id: 136, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10b0ea060  session: 0x10a6f1480  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,896 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: partner order 1797814728890, customer_id: 136, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0ea060  session: 0x10a6f1480  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,896 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [100-->] 101, order_amount: 27850.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 21, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73cf70  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,897 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [100-->] 101, order_amount: 27850.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 21, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73cf70  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,897 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [100-->] 101, order_amount: 27850.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 21, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73cf70  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,897 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: None, quantity: 2, amount: None, unit_price: None  row: 0x10b1274d0  session: 0x10a6f1480  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,897 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: None, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10b1274d0  session: 0x10a6f1480  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,897 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: None, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10b1274d0  session: 0x10a6f1480  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,897 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: partner order 1797814728890, customer_id: 136, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0-->] 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0ea060  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,897 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 101, order_amount:  [27850.00-->] 28150.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 21, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73cf70  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,897 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 101, order_amount:  [27850.00-->] 28150.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 21, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73cf70  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,898 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 101, order_amount:  [27850.00-->] 28150.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 21, request_processed_count: 8, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73cf70  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,898 - logic_logger - INFO
......Customer[136] {Update - Adjusting customer: balance} id: 136, name: Test Customer 1797814728880, balance:  [0E-10-->] 300.0000000000, credit_limit: 400.0000000000, email: None, email_opt_out: None  row: 0x10b0c4950  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,898 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f1480)   										 - 2026-12-20 16:58:48,898 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f1480)   										 - 2026-12-20 16:58:48,899 - logic_logger - INFO
..Order[227] {AfterFlush Event} id: 227, notes: partner order 1797814728890, customer_id: 136, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 300.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0ea060  session: 0x10a6f1480  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,899 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f1480) (sqlalchemy before_flush)			 - 2026-12-20 16:58:48,899 - logic_logger - INFO
..OrderB2bRequest[82] {Update - client} id: 82, CreatedOn: 2026-12-20 16:58:48.892004, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814728880", "Notes": "partner order 1797814728890", "Items": [{"Name": "Gadget", "QuantityOrdered": 2}]}, is_processed:  [False-->] True, error_text: None  row: 0x10a65fbd0  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,899 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: request_processed_count} day: 2026-12-20, order_count: 101, order_amount: 28150.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 21, request_processed_count:  [8-->] 9, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73cf70  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,900 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 101, order_amount: 28150.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 21, request_processed_count:  [8-->] 9, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73cf70  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,900 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula request_pending_count} day: 2026-12-20, order_count: 101, order_amount: 28150.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 21, request_processed_count:  [8-->] 9, request_rejected_count: 9, request_pending_count:  [4-->] 3  row: 0x10a73cf70  session: 0x10a6f1480  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,900 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f1480)   										 - 2026-12-20 16:58:48,900 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f1480)   										 - 2026-12-20 16:58:48,900 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3570) (sqlalchemy before_flush)			 - 2026-12-20 16:58:48,906 - logic_logger - INFO
..OrderB2bRequest[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1797814728880", "Notes": "partner order 1797814728905", "Items": [{"Name": "Thingamajig", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a68ad50  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,906 - logic_logger - INFO
..OrderB2bRequest[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2026-12-20 16:58:48.906769, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814728880", "Notes": "partner order 1797814728905", "Items": [{"Name": "Thingamajig", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a68ad50  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,906 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: request_received_count} day: 2026-12-20, order_count: 101, order_amount: 28150.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count:  [21-->] 22, request_processed_count: 9, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d2e0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,907 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 101, order_amount: 28150.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count:  [21-->] 22, request_processed_count: 9, request_rejected_count: 9, request_pending_count: 3  row: 0x10a73d2e0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,907 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula request_pending_count} day: 2026-12-20, order_count: 101, order_amount: 28150.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count:  [21-->] 22, request_processed_count: 9, request_rejected_count: 9, request_pending_count:  [3-->] 4  row: 0x10a73d2e0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,907 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3570)   										 - 2026-12-20 16:58:48,907 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3570)   										 - 2026-12-20 16:58:48,907 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3570) (sqlalchemy before_flush)			 - 2026-12-20 16:58:48,910 - logic_logger - INFO
..Product[3] {Update - client} id: 3, name: Thingamajig, count_suppliers: 0, unit_price: 5075.0000000000  row: 0x10b0d31c0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,910 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: partner order 1797814728905, customer_id: 136, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10b0e8830  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,910 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: partner order 1797814728905, customer_id: 136, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10b0e8830  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,910 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: partner order 1797814728905, customer_id: 136, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0e8830  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,910 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [101-->] 102, order_amount: 28150.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 22, request_processed_count: 9, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73d2e0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,910 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [101-->] 102, order_amount: 28150.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 22, request_processed_count: 9, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73d2e0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,910 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [101-->] 102, order_amount: 28150.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 22, request_processed_count: 9, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73d2e0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,910 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: None  row: 0x10a1e4050  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,911 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: 5075.0000000000  row: 0x10a1e4050  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,911 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: None, quantity: 1, amount: 5075.0000000000, unit_price: 5075.0000000000  row: 0x10a1e4050  session: 0x10a3a3570  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:48,911 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: partner order 1797814728905, customer_id: 136, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0-->] 5075.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0e8830  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,911 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 102, order_amount:  [28150.00-->] 33225.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 22, request_processed_count: 9, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73d2e0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,911 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 102, order_amount:  [28150.00-->] 33225.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 22, request_processed_count: 9, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73d2e0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,911 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 102, order_amount:  [28150.00-->] 33225.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 22, request_processed_count: 9, request_rejected_count: 9, request_pending_count: 4  row: 0x10a73d2e0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,911 - logic_logger - INFO
......Customer[136] {Update - Adjusting customer: balance} id: 136, name: Test Customer 1797814728880, balance:  [300.0000000000-->] 5375.0000000000, credit_limit: 400.0000000000, email: None, email_opt_out: None  row: 0x10a6bf7d0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,911 - logic_logger - INFO
......Customer[136] {Constraint Failure (Customer.credit_limit_check): balance (5375.0000000000) exceeds credit (400.0000000000)} id: 136, name: Test Customer 1797814728880, balance:  [300.0000000000-->] 5375.0000000000, credit_limit: 400.0000000000, email: None, email_opt_out: None  row: 0x10a6bf7d0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:48,911 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A request set back to not processed is pending ✅ (0.35 s)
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
    1. Derive DailyFlow.request_rejected_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_rejected_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.error_text is not None, insert_parent=True), insert_parent)  
    2. Derive DailyFlow.request_received_count as Count(OrderB2bRequest Where  - None, insert_parent)  
    3. Derive DailyFlow.request_pending_count as Formula (2): Rule.formula(derive=models.DailyFlow.request_pend [...]  
    4. Derive DailyFlow.request_processed_count as Count(OrderB2bRequest Where Rule.count(derive=models.DailyFlow.request_processed_count, as_count_of=models.OrderB2bRequest, where=lambda row: row.is_processed == True, insert_parent=True), insert_parent)  
    5. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    6. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Customer  
    7. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Item  
    8. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    9. Derive Item.unit_price as Copy(product.unit_price)  
  Order  
    10. Derive Order.amount_total as Sum(Item.amount Where  - None)  
    11. RowEvent Order.send_row_to_kafka() name: shipping_publish  
```
**Logic Log** in Scenario: A request set back to not processed is pending (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a6f0160) (sqlalchemy before_flush)			 - 2026-12-20 16:58:49,243 - logic_logger - INFO
..OrderB2bRequest[None] {Insert - client} id: None, CreatedOn: None, CreatedOnDay: None, payload: {"Account": "Test Customer 1797814729238", "Notes": "partner order 1797814729242", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a689b50  session: 0x10a6f0160  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,243 - logic_logger - INFO
..OrderB2bRequest[None] {early_row_event_all_classes - handle_all did stamping} id: None, CreatedOn: 2026-12-20 16:58:49.243945, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814729238", "Notes": "partner order 1797814729242", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed: False, error_text: None  row: 0x10a689b50  session: 0x10a6f0160  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,243 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: request_received_count} day: 2026-12-20, order_count: 101, order_amount: 28150.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count:  [22-->] 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 3  row: 0x10a73c890  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,244 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 101, order_amount: 28150.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count:  [22-->] 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 3  row: 0x10a73c890  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,244 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula request_pending_count} day: 2026-12-20, order_count: 101, order_amount: 28150.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count:  [22-->] 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count:  [3-->] 4  row: 0x10a73c890  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,244 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f0160)   										 - 2026-12-20 16:58:49,244 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f0160)   										 - 2026-12-20 16:58:49,245 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f0160) (sqlalchemy before_flush)			 - 2026-12-20 16:58:49,247 - logic_logger - INFO
..Product[2] {Update - client} id: 2, name: Widget, count_suppliers: 0, unit_price: 90.0000000000  row: 0x10b0d1550  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,247 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: partner order 1797814729242, customer_id: 137, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10b0ea330  session: 0x10a6f0160  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,247 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: partner order 1797814729242, customer_id: 137, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10b0ea330  session: 0x10a6f0160  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,247 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: partner order 1797814729242, customer_id: 137, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0ea330  session: 0x10a6f0160  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,248 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [101-->] 102, order_amount: 28150.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73c890  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,248 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [101-->] 102, order_amount: 28150.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73c890  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,248 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [101-->] 102, order_amount: 28150.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73c890  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,248 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: None  row: 0x10a68a7d0  session: 0x10a6f0160  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,249 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: None, product_id: None, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10a68a7d0  session: 0x10a6f0160  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,249 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: None, product_id: None, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10a68a7d0  session: 0x10a6f0160  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,249 - logic_logger - INFO
....Order[None] {Update - Adjusting order: amount_total} id: None, notes: partner order 1797814729242, customer_id: 137, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0-->] 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0ea330  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,249 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 102, order_amount:  [28150.00-->] 28240.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73c890  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,249 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 102, order_amount:  [28150.00-->] 28240.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73c890  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,249 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 102, order_amount:  [28150.00-->] 28240.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73c890  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,249 - logic_logger - INFO
......Customer[137] {Update - Adjusting customer: balance} id: 137, name: Test Customer 1797814729238, balance:  [0E-10-->] 90.0000000000, credit_limit: 2000.0000000000, email: None, email_opt_out: None  row: 0x10b0c6750  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,249 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f0160)   										 - 2026-12-20 16:58:49,249 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f0160)   										 - 2026-12-20 16:58:49,250 - logic_logger - INFO
..Order[228] {AfterFlush Event} id: 228, notes: partner order 1797814729242, customer_id: 137, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0ea330  session: 0x10a6f0160  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,250 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f0160) (sqlalchemy before_flush)			 - 2026-12-20 16:58:49,251 - logic_logger - INFO
..OrderB2bRequest[84] {Update - client} id: 84, CreatedOn: 2026-12-20 16:58:49.243945, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814729238", "Notes": "partner order 1797814729242", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed:  [False-->] True, error_text: None  row: 0x10a689b50  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,251 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: request_processed_count} day: 2026-12-20, order_count: 102, order_amount: 28240.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count:  [9-->] 10, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73c890  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,251 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 102, order_amount: 28240.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count:  [9-->] 10, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73c890  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,251 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula request_pending_count} day: 2026-12-20, order_count: 102, order_amount: 28240.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count:  [9-->] 10, request_rejected_count: 10, request_pending_count:  [4-->] 3  row: 0x10a73c890  session: 0x10a6f0160  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,251 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f0160)   										 - 2026-12-20 16:58:49,251 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f0160)   										 - 2026-12-20 16:58:49,251 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a3a3570) (sqlalchemy before_flush)			 - 2026-12-20 16:58:49,262 - logic_logger - INFO
..OrderB2bRequest[84] {Update - client} id: 84, CreatedOn: 2026-12-20 16:58:49.243945, CreatedOnDay: 2026-12-20, payload: {"Account": "Test Customer 1797814729238", "Notes": "partner order 1797814729242", "Items": [{"Name": "Widget", "QuantityOrdered": 1}]}, is_processed:  [True-->] False, error_text: None  row: 0x10b0c41d0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,262 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: request_processed_count} day: 2026-12-20, order_count: 102, order_amount: 28240.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count:  [10-->] 9, request_rejected_count: 10, request_pending_count: 3  row: 0x10a73d2e0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,262 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 102, order_amount: 28240.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count:  [10-->] 9, request_rejected_count: 10, request_pending_count: 3  row: 0x10a73d2e0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,263 - logic_logger - INFO
....DailyFlow[2026-12-20] {Formula request_pending_count} day: 2026-12-20, order_count: 102, order_amount: 28240.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count:  [10-->] 9, request_rejected_count: 10, request_pending_count:  [3-->] 4  row: 0x10a73d2e0  session: 0x10a3a3570  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,263 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a3570)   										 - 2026-12-20 16:58:49,263 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a3570)   										 - 2026-12-20 16:58:49,263 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Sales sees customers with a high credit limit (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a2e00) (sqlalchemy before_flush)			 - 2026-12-20 16:58:49,665 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814729663, customer_id: 140, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10b0ea210  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,665 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814729663, customer_id: 140, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10b0ea210  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,665 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814729663, customer_id: 140, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0ea210  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,665 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [102-->] 103, order_amount: 28240.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73d910  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,666 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [102-->] 103, order_amount: 28240.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73d910  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,666 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [102-->] 103, order_amount: 28240.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73d910  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,666 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2e00)   										 - 2026-12-20 16:58:49,666 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2e00)   										 - 2026-12-20 16:58:49,666 - logic_logger - INFO
..Order[229] {AfterFlush Event} id: 229, notes: test order 1797814729663, customer_id: 140, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0ea210  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,666 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f07c0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:49,670 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 229, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10b124550  session: 0x10a6f07c0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,670 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 229, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10b124550  session: 0x10a6f07c0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,670 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 229, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10b124550  session: 0x10a6f07c0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,670 - logic_logger - INFO
....Order[229] {Update - Adjusting order: amount_total} id: 229, notes: test order 1797814729663, customer_id: 140, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0e9880  session: 0x10a6f07c0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,671 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 103, order_amount:  [28240.00-->] 28330.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73d9c0  session: 0x10a6f07c0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,671 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 103, order_amount:  [28240.00-->] 28330.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73d9c0  session: 0x10a6f07c0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,671 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 103, order_amount:  [28240.00-->] 28330.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73d9c0  session: 0x10a6f07c0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,671 - logic_logger - INFO
......Customer[140] {Update - Adjusting customer: balance} id: 140, name: Test Customer 1797814729659, balance:  [0E-10-->] 90.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10b0c5ad0  session: 0x10a6f07c0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,671 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f07c0)   										 - 2026-12-20 16:58:49,671 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f07c0)   										 - 2026-12-20 16:58:49,672 - logic_logger - INFO
....Order[229] {AfterFlush Event} id: 229, notes: test order 1797814729663, customer_id: 140, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0e9880  session: 0x10a6f07c0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,672 - logic_logger - INFO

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
    2. Derive DailyFlow.order_amount as Sum(Order.amount_total Where  - None, insert_parent)  
    3. Derive DailyFlow.order_count as Count(Order Where  - None, insert_parent)  
  Order  
    4. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    5. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    7. Derive Item.unit_price as Copy(product.unit_price)  
```
**Logic Log** in Scenario: Sales sees customers with a balance (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a3a2e00) (sqlalchemy before_flush)			 - 2026-12-20 16:58:49,665 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test order 1797814729663, customer_id: 140, CreatedOn: None, date_shipped: None, amount_total: None, CreatedOnDay: None  row: 0x10b0ea210  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,665 - logic_logger - INFO
..Order[None] {early_row_event_all_classes - handle_all did stamping} id: None, notes: test order 1797814729663, customer_id: 140, CreatedOn: 2026-12-20, date_shipped: None, amount_total: None, CreatedOnDay: 2026-12-20  row: 0x10b0ea210  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,665 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test order 1797814729663, customer_id: 140, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0ea210  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,665 - logic_logger - INFO
....DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_count} day: 2026-12-20, order_count:  [102-->] 103, order_amount: 28240.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73d910  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,666 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count:  [102-->] 103, order_amount: 28240.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73d910  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,666 - logic_logger - INFO
....DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count:  [102-->] 103, order_amount: 28240.00, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73d910  session: 0x10a3a2e00  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,666 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a3a2e00)   										 - 2026-12-20 16:58:49,666 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a3a2e00)   										 - 2026-12-20 16:58:49,666 - logic_logger - INFO
..Order[229] {AfterFlush Event} id: 229, notes: test order 1797814729663, customer_id: 140, CreatedOn: 2026-12-20, date_shipped: None, amount_total: 0, CreatedOnDay: 2026-12-20  row: 0x10b0ea210  session: 0x10a3a2e00  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,666 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a6f07c0) (sqlalchemy before_flush)			 - 2026-12-20 16:58:49,670 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 229, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10b124550  session: 0x10a6f07c0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,670 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 229, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10b124550  session: 0x10a6f07c0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,670 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 229, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10b124550  session: 0x10a6f07c0  ins_upd_dlt: ins, initial: ins - 2026-12-20 16:58:49,670 - logic_logger - INFO
....Order[229] {Update - Adjusting order: amount_total} id: 229, notes: test order 1797814729663, customer_id: 140, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0e9880  session: 0x10a6f07c0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,671 - logic_logger - INFO
......DailyFlow[2026-12-20] {Update - Adjusting daily_flow: order_amount} day: 2026-12-20, order_count: 103, order_amount:  [28240.00-->] 28330.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73d9c0  session: 0x10a6f07c0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,671 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: message_pending_count [['message_received_count', 'message_processed_count', 'message_rejected_count']]} day: 2026-12-20, order_count: 103, order_amount:  [28240.00-->] 28330.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73d9c0  session: 0x10a6f07c0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,671 - logic_logger - INFO
......DailyFlow[2026-12-20] {Prune Formula: request_pending_count [['request_received_count', 'request_processed_count', 'request_rejected_count']]} day: 2026-12-20, order_count: 103, order_amount:  [28240.00-->] 28330.0000000000, message_received_count: 22, message_processed_count: 10, message_rejected_count: 4, message_pending_count: 8, request_received_count: 23, request_processed_count: 9, request_rejected_count: 10, request_pending_count: 4  row: 0x10a73d9c0  session: 0x10a6f07c0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,671 - logic_logger - INFO
......Customer[140] {Update - Adjusting customer: balance} id: 140, name: Test Customer 1797814729659, balance:  [0E-10-->] 90.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10b0c5ad0  session: 0x10a6f07c0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,671 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a6f07c0)   										 - 2026-12-20 16:58:49,671 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a6f07c0)   										 - 2026-12-20 16:58:49,672 - logic_logger - INFO
....Order[229] {AfterFlush Event} id: 229, notes: test order 1797814729663, customer_id: 140, CreatedOn: 2026-12-20, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000, CreatedOnDay: 2026-12-20  row: 0x10b0e9880  session: 0x10a6f07c0  ins_upd_dlt: upd, initial: upd - 2026-12-20 16:58:49,672 - logic_logger - INFO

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
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/basic_demo_eai/test/api_logic_server_behave/behave_run.py completed at December 20, 2026 16:58:49  
Behave run time: 7.130 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | December 20, 2026 16:58 |
| Generator | `requirements_traceability_report.py` 2.42 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 9cb7ea3d8f0e) |
| Tests last ran | December 20, 2026 16:58 |
| Project | basic_demo_eai |
| Project created | December 20, 2026 16:32:26 |
| Requirement files read | `docs/requirements/check_credit/requirements.md` (sha256 e1bb6df8)<br>`docs/requirements/demo_eai/requirements.md` (sha256 b3365025)<br>`docs/requirements/order_b2b_consume/requirements.md` (sha256 c0df187d)<br>`docs/requirements/order_flow_dashboard/requirements.md` (sha256 84fa5a9b)<br>`docs/requirements/shipping_notification/requirements.md` (sha256 ac337b4b) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

