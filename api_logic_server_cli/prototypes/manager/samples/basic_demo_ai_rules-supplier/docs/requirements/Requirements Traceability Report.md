# Requirements Traceability Report (RTR)

*Unlike most requirements documents, this one is derived from the running system, so it cannot drift from what the system does. That is possible because the logic is rules, not code: declarations you can read, enforced on every update. Each requirement is shown with the rules that implement it and the tests that prove it.*


**Project:** basic_demo_ai_rules-supplier &nbsp;|&nbsp; **Generated:** December 15, 2026 09:44 &nbsp;|&nbsp; **Rules:** 9 &nbsp;|&nbsp; **Test scenarios:** 12 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.41

**Last test run:** December 15, 2026 07:27, took 0.32 s (2h 16m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 2 requirements implemented; all tested; all 12 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 12 passed, 0 failed (December 15, 2026 07:27, 2h 16m ago); took 0.32 s |
| Rules | 9 (5 declarative, 4 Python events) |
| Rule coverage | 8 of 9 rules ran in tests; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **2 to review** 🔴, 5 FYI 🟡: the assumptions the AI made beyond the requirements ([demo_ai_rules_supplier/ad-libs.md](demo_ai_rules_supplier/ad-libs.md)) |
| Security | not enabled; 10 roles, 0 row-level grants |
| Messages and APIs | 0 Kafka topics in, 1 out; 0 HTTP endpoints |
| Kafka | simulated, no broker: messages are tested through /consume_debug; live delivery not verified |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._



&nbsp;

### What flows in and out

```mermaid
flowchart LR
    sys[["basic_demo_ai_rules-supplier<br/>9 rules, enforced at every commit"]]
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
| Requirements | 2 |
| Implemented (at least one file) | 2 of 2 |
| Tested (at least one scenario) | 2 of 2 |
| Use cases | 1: Place Order |
| Implementation not traced to a requirement | `security/declare_security.py` |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 12 passed, 0 failed; took 0.32 s |
| Scenarios with a logic log | 12 of 12 |
| Rules seen in at least one scenario's log | 8 of 9 (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

_Test results are as current as the last run (see the header). A gap is any requirement with no implementation or no test._

<details markdown>
<summary>How to read this table</summary>

Test results are read from `logs/behave.log`, so they are only as current as that run. Not recorded here: which version of a requirement the code was built against, and which clause of a requirement a given rule serves.

</details>



&nbsp;

### Traceability matrix

This is the requirements traceability matrix (RTM) that auditors expect: each requirement, what implements it, and the tests that cover it. The sections that follow go further, with the logs that show the rules ran.


<details markdown>
<summary>Show the matrix: 2 requirements, the files that implement them, and their tests</summary>

| Use case | Requirement | Implemented by | Rules | Tests |
|---|---|---|---|---|
| Place Order | Check Credit | [logic/logic_discovery/place_order/check_credit.py](../../logic/logic_discovery/place_order/check_credit.py)<br>[logic/logic_discovery/place_order/ai_requests/supplier_selection.py](../../logic/logic_discovery/place_order/ai_requests/supplier_selection.py) | 7 | ✅ 10 scenarios: 10 passed |
| Place Order | App Integration | [logic/logic_discovery/place_order/app_integration.py](../../logic/logic_discovery/place_order/app_integration.py) | 1 | ✅ 2 scenarios: 2 passed |

</details>



&nbsp;

### Rule coverage by tests

**8 of 9 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `SysSupplierReq.early_row_event → select_supplier_via_ai()` | Check Credit | 10: Shipping an Order Publishes to Kafka; Unshipped Order Does Not Publish; Good Order with AI supplier selection; +7 more |
| `Order.after_flush_row_event → send_order_to_kafka()` | App Integration | 11: Shipping an Order Publishes to Kafka; Unshipped Order Does Not Publish; Good Order with AI supplier selection; +8 more |
| `Customer: balance <= credit_limit` | Check Credit | 1: Exceed Credit Rejected |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None` | Check Credit | 11: Shipping an Order Publishes to Kafka; Unshipped Order Does Not Publish; Good Order with AI supplier selection; +8 more |
| `Order.amount_total = sum(Item.amount)` | Check Credit | 11: Shipping an Order Publishes to Kafka; Unshipped Order Does Not Publish; Good Order with AI supplier selection; +8 more |
| `Item.amount = quantity * unit_price` | Check Credit | 11: Shipping an Order Publishes to Kafka; Unshipped Order Does Not Publish; Good Order with AI supplier selection; +8 more |
| `Product.count_suppliers = count(ProductSupplier)` | Check Credit | 1: Supplier Count Adjusts |
| `Item.early_row_event → set_item_unit_price_from_supplier()` | Check Credit | 11: Shipping an Order Publishes to Kafka; Unshipped Order Does Not Publish; Good Order with AI supplier selection; +8 more |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |

</details>


_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**9 rules implement these requirements** (5 declarative, 4 Python events).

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
python system/ApiLogicServer-Internal-Dev/logic_diagram_gv.py samples/basic_demo_ai_rules-supplier --each
```

Each diagram is saved under `docs/requirements/<name>/logic_diagrams/`. Then regenerate this report (`python requirements_traceability_report.py run`, from `test/api_logic_server_behave`).

</details>

&nbsp;


#### Check Credit

Use case: Place Order

Tests: ✅ 10 scenarios: 10 passed

```
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the Order amount_total where date_shipped is null
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price
    5. The Product count suppliers is the sum of the Product Suppliers
    6. Use AI to Set Item field unit_price by finding the optimal Product Supplier based on cost, lead time, and world conditions
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Customer: balance <= credit_limit` | constraint | declarative | Error: balance ({row.balance}) exceeds credit limit ({row.credit_limit}) | [check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) |
| `Order.amount_total = sum(Item.amount)` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) |
| `Item.amount = quantity * unit_price` | formula | declarative |  | [check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) |
| `Product.count_suppliers = count(ProductSupplier)` | count | declarative |  | [check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) |
| `Item.early_row_event → set_item_unit_price_from_supplier()` | early_row_event | event (Python) | Item event: sets unit_price by asking the AI (Request Pattern, audited in SysSupplierReq) to pick the optimal Product Supplier; products with no suppliers get Product.unit_price. Early, so Item.amount sees it. | [check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) |
| `SysSupplierReq.early_row_event → select_supplier_via_ai()` | early_row_event | event (Python) | SysSupplierReq event: picks the optimal supplier via the LLM (world conditions from the test context), else the minimum-cost supplier; records request, reason, fallback_used and the chosen supplier and price. | [supplier_selection.py](../../logic/logic_discovery/place_order/ai_requests/supplier_selection.py) |

<details markdown>
<summary>Logic diagram: check_credit</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: check_credit](check_credit/logic_diagrams/logic_diagram_check_credit.svg)

</td>
<td width="35%">

**Rules**

1. `amount = quantity * unit_price`<br>
2. `amount_total = sum(amount)`<br>
3. `balance = sum(amount_total where date_shipped)`<br>
4. `count_suppliers = count(ProductSupplier)`<br>
5. constraint: `Customer`<br>
6. `Item` → `set_item_unit_price_from_supplier` (early) — Item event: sets unit_price by asking the AI (Request Pattern, audited in SysSupplierReq) to pick the<br>
1. The Customer's balance is less than the credit limit<br>
2. The Customer's balance is the sum of the Order amount_total where date_shipped is null<br>
3. The Order's amount_total is the sum of the Item amount<br>
4. The Item amount is the quantity * unit_price<br>
5. The Product count suppliers is the sum of the Product Suppliers<br>
6. Use AI to Set Item field unit_price by finding the optimal Product Supplier based on cost, lead time, and world conditions

</td>
</tr></table>

</details>

<details markdown>
<summary>Logic diagram: supplier_selection</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: supplier_selection](supplier_selection/logic_diagrams/logic_diagram_supplier_selection.svg)

</td>
<td width="35%">

**Rules**

1. `SysSupplierReq` → `select_supplier_via_ai` (early) — SysSupplierReq event: picks the optimal supplier via the LLM (world conditions from the test context),

</td>
</tr></table>

</details>

#### App Integration

Use case: Place Order

Tests: ✅ 2 scenarios: 2 passed

```
    1. Publish the Order to Kafka topic 'order_shipping' if the date_shipped is not None
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Order.after_flush_row_event → send_order_to_kafka()` | after_flush_row_event | event (Python) | Order publish: sends the Order to Kafka topic order_shipping when date_shipped is set and differs from its prior value (old_row is None on insert). | [app_integration.py](../../logic/logic_discovery/place_order/app_integration.py) |

<details markdown>
<summary>Logic diagram: app_integration</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: app_integration](app_integration/logic_diagrams/logic_diagram_app_integration.svg)

</td>
<td width="35%">

**Rules**

1. `Order` → `send_order_to_kafka` (after_flush) — Order publish: sends the Order to Kafka topic order_shipping when date_shipped is set<br>
1. Publish the Order to Kafka topic 'order_shipping' if the date_shipped is not None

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
<summary>Show the 4 derived columns and their rules</summary>

| Table | Column | Rule | Definition |
|---|---|---|---|
| Customer | balance | sum | `Customer.balance = sum(Order.amount_total) where date_shipped is None` |
| Order | amount_total | sum | `Order.amount_total = sum(Item.amount)` |
| Item | amount | formula | `Item.amount = quantity * unit_price` |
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

**Security enabled: no** (`SECURITY_ENABLED` in `config/default.env`). The declarations below are not enforced until `genai-logic add-auth` is run.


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
| ⬅ out | Kafka | `order_shipping` | ⚠ message checked in the log, not on the topic | Order.after_flush_row_event → send_order_to_kafka() - Order publish: sends the Order to Kafka topic order_shipping when date_shipped is set and differs from its prior value (old_row is None on insert). |  |  | App Integration |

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

**✅ 12 scenarios: 12 passed, 0 failed; took 0.32 s** (from the last run, `logs/behave.log`).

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
<summary>Show the 12 scenarios, each with the rules it ran and its logic log</summary>


&nbsp;
&nbsp;

### Feature: App Integration  

&nbsp;
&nbsp;

#### Scenario: Shipping an Order Publishes to Kafka ✅ (0.04 s)
&emsp;  Scenario: Shipping an Order Publishes to Kafka  
&emsp;&emsp;    Given a customer with credit limit 5000  
&emsp;&emsp;    And an order is placed with 2 Egyptian Cotton Sheets  
&emsp;&emsp;    When the order is shipped  
&emsp;&emsp;    Then the logic log shows a publish to topic order_shipping  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping an Order Publishes to Kafka
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_order_to_kafka()  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    5. RowEvent Item.set_item_unit_price_from_supplier()  
  SysSupplierReq  
    6. RowEvent SysSupplierReq.select_supplier_via_ai()  
```
**Logic Log** in Scenario: Shipping an Order Publishes to Kafka (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a7bf890) (sqlalchemy before_flush)			 - 2026-12-15 07:27:31,990 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10aa0a050  session: 0x10a7bf890  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:31,990 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: behave, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa0a050  session: 0x10a7bf890  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:31,990 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a7bf890)   										 - 2026-12-15 07:27:31,990 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a7bf890)   										 - 2026-12-15 07:27:31,991 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: behave, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa0a050  session: 0x10a7bf890  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:31,991 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a852ea0) (sqlalchemy before_flush)			 - 2026-12-15 07:27:31,997 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 18, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa0a6d0  session: 0x10a852ea0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:31,997 - logic_logger - INFO
..Item[None] {Product Egyptian Cotton Sheets has 2 suppliers, requesting AI selection} id: None, order_id: 18, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa0a6d0  session: 0x10a852ea0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:31,999 - logic_logger - INFO
....SysSupplierReq[None] {Insert - AI supplier selection request} id: None, request: None, reason: None, created_on: None, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10aa57b10  session: 0x10a852ea0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:31,999 - logic_logger - INFO
....SysSupplierReq[None] {Calling LLM (no LLM configured) with 2 candidates, world conditions: Suez Canal blocked - use alternate shipping routes} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:31, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10aa57b10  session: 0x10a852ea0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,010 - logic_logger - INFO
....SysSupplierReq[None] {Using fallback (minimum cost): no LLM configured} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:31, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10aa57b10  session: 0x10a852ea0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,010 - logic_logger - INFO
..Item[None] {AI Request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes} id: None, order_id: 18, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa0a6d0  session: 0x10a852ea0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,011 - logic_logger - INFO
..Item[None] {AI Results: supplier_id=1, price=105.0000000000, reason=Fallback: Genuine Sheets of Cairo ($105.0000000000) - minimum cost (no LLM configured)} id: None, order_id: 18, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa0a6d0  session: 0x10a852ea0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,011 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 18, product_id: 6, quantity: 2, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10aa0a6d0  session: 0x10a852ea0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,011 - logic_logger - INFO
....Order[18] {Update - Adjusting order: amount_total} id: 18, notes: behave, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10aa3dc50  session: 0x10a852ea0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,011 - logic_logger - INFO
......Customer[18] {Update - Adjusting customer: balance} id: 18, name: Test Cust 1797348451984, balance:  [0E-10-->] 210.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aa3ff50  session: 0x10a852ea0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,011 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a852ea0)   										 - 2026-12-15 07:27:32,011 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a852ea0)   										 - 2026-12-15 07:27:32,013 - logic_logger - INFO
....Order[18] {AfterFlush Event} id: 18, notes: behave, customer_id: 18, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10aa3dc50  session: 0x10a852ea0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,013 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4bbf0) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,017 - logic_logger - INFO
..Order[18] {Update - client} id: 18, notes: behave, customer_id: 18, CreatedOn: None, date_shipped:  [None-->] 2026-11-10 00:00:00, amount_total: 210.0000000000  row: 0x10aaad450  session: 0x10aa4bbf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,017 - logic_logger - INFO
....Customer[18] {Update - Adjusting customer: balance} id: 18, name: Test Cust 1797348451984, balance:  [210.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aaae250  session: 0x10aa4bbf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,017 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4bbf0)   										 - 2026-12-15 07:27:32,018 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4bbf0)   										 - 2026-12-15 07:27:32,018 - logic_logger - INFO
..Order[18] {AfterFlush Event} id: 18, notes: behave, customer_id: 18, CreatedOn: None, date_shipped:  [None-->] 2026-11-10 00:00:00, amount_total: 210.0000000000  row: 0x10aaad450  session: 0x10aa4bbf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,018 - logic_logger - INFO
..Order[18] {publish_kafka_message: topic='order_shipping', key={'id': 18} [Note: **Kafka not enabled**]} id: 18, notes: behave, customer_id: 18, CreatedOn: None, date_shipped:  [None-->] 2026-11-10 00:00:00, amount_total: 210.0000000000  row: 0x10aaad450  session: 0x10aa4bbf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,018 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Unshipped Order Does Not Publish ✅ (0.01 s)
&emsp;  Scenario: Unshipped Order Does Not Publish  
&emsp;&emsp;    Given a customer with credit limit 5000  
&emsp;&emsp;    When an order is placed with 2 Egyptian Cotton Sheets  
&emsp;&emsp;    Then the logic log shows no publish to topic order_shipping  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Unshipped Order Does Not Publish
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_order_to_kafka()  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    5. RowEvent Item.set_item_unit_price_from_supplier()  
  SysSupplierReq  
    6. RowEvent SysSupplierReq.select_supplier_via_ai()  
```
**Logic Log** in Scenario: Unshipped Order Does Not Publish (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa07240) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,024 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10aa3e2d0  session: 0x10aa07240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,024 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: behave, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa3e2d0  session: 0x10aa07240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,025 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07240)   										 - 2026-12-15 07:27:32,025 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07240)   										 - 2026-12-15 07:27:32,025 - logic_logger - INFO
..Order[19] {AfterFlush Event} id: 19, notes: behave, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa3e2d0  session: 0x10aa07240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,025 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa06e00) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,029 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 19, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa0bad0  session: 0x10aa06e00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,029 - logic_logger - INFO
..Item[None] {Product Egyptian Cotton Sheets has 2 suppliers, requesting AI selection} id: None, order_id: 19, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa0bad0  session: 0x10aa06e00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,030 - logic_logger - INFO
....SysSupplierReq[None] {Insert - AI supplier selection request} id: None, request: None, reason: None, created_on: None, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10aad5e50  session: 0x10aa06e00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,030 - logic_logger - INFO
....SysSupplierReq[None] {Calling LLM (no LLM configured) with 2 candidates, world conditions: Suez Canal blocked - use alternate shipping routes} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10aad5e50  session: 0x10aa06e00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,031 - logic_logger - INFO
....SysSupplierReq[None] {Using fallback (minimum cost): no LLM configured} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10aad5e50  session: 0x10aa06e00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,031 - logic_logger - INFO
..Item[None] {AI Request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes} id: None, order_id: 19, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa0bad0  session: 0x10aa06e00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,031 - logic_logger - INFO
..Item[None] {AI Results: supplier_id=1, price=105.0000000000, reason=Fallback: Genuine Sheets of Cairo ($105.0000000000) - minimum cost (no LLM configured)} id: None, order_id: 19, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa0bad0  session: 0x10aa06e00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,031 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 19, product_id: 6, quantity: 2, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10aa0bad0  session: 0x10aa06e00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,031 - logic_logger - INFO
....Order[19] {Update - Adjusting order: amount_total} id: 19, notes: behave, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10aaadf50  session: 0x10aa06e00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,031 - logic_logger - INFO
......Customer[19] {Update - Adjusting customer: balance} id: 19, name: Test Cust 1797348452021, balance:  [0E-10-->] 210.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aaae8d0  session: 0x10aa06e00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,031 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa06e00)   										 - 2026-12-15 07:27:32,031 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa06e00)   										 - 2026-12-15 07:27:32,032 - logic_logger - INFO
....Order[19] {AfterFlush Event} id: 19, notes: behave, customer_id: 19, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10aaadf50  session: 0x10aa06e00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,032 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Check Credit  

&nbsp;
&nbsp;

#### Scenario: Good Order with AI supplier selection ✅ (0.03 s)
&emsp;  Scenario: Good Order with AI supplier selection  
&emsp;&emsp;    Given a customer with credit limit 5000  
&emsp;&emsp;    When an order is placed with 2 Egyptian Cotton Sheets  
&emsp;&emsp;    Then the item unit_price is one of the product's supplier costs  
&emsp;&emsp;    And an audit row exists linked to the item with a chosen supplier of that product  
&emsp;&emsp;    And the order amount_total is quantity times unit_price  
&emsp;&emsp;    And the customer balance equals the order amount_total  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Good Order with AI supplier selection
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_order_to_kafka()  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    5. RowEvent Item.set_item_unit_price_from_supplier()  
  SysSupplierReq  
    6. RowEvent SysSupplierReq.select_supplier_via_ai()  
```
**Logic Log** in Scenario: Good Order with AI supplier selection (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa07570) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,039 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10aa099d0  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,039 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: behave, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa099d0  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,039 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07570)   										 - 2026-12-15 07:27:32,039 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07570)   										 - 2026-12-15 07:27:32,039 - logic_logger - INFO
..Order[20] {AfterFlush Event} id: 20, notes: behave, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa099d0  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,039 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa07680) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,043 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 20, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa0b950  session: 0x10aa07680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,043 - logic_logger - INFO
..Item[None] {Product Egyptian Cotton Sheets has 2 suppliers, requesting AI selection} id: None, order_id: 20, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa0b950  session: 0x10aa07680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,044 - logic_logger - INFO
....SysSupplierReq[None] {Insert - AI supplier selection request} id: None, request: None, reason: None, created_on: None, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10aad6990  session: 0x10aa07680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,044 - logic_logger - INFO
....SysSupplierReq[None] {Calling LLM (no LLM configured) with 2 candidates, world conditions: Suez Canal blocked - use alternate shipping routes} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10aad6990  session: 0x10aa07680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,045 - logic_logger - INFO
....SysSupplierReq[None] {Using fallback (minimum cost): no LLM configured} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10aad6990  session: 0x10aa07680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,045 - logic_logger - INFO
..Item[None] {AI Request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes} id: None, order_id: 20, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa0b950  session: 0x10aa07680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,045 - logic_logger - INFO
..Item[None] {AI Results: supplier_id=1, price=105.0000000000, reason=Fallback: Genuine Sheets of Cairo ($105.0000000000) - minimum cost (no LLM configured)} id: None, order_id: 20, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa0b950  session: 0x10aa07680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,045 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 20, product_id: 6, quantity: 2, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10aa0b950  session: 0x10aa07680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,045 - logic_logger - INFO
....Order[20] {Update - Adjusting order: amount_total} id: 20, notes: behave, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10aaad5d0  session: 0x10aa07680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,045 - logic_logger - INFO
......Customer[20] {Update - Adjusting customer: balance} id: 20, name: Test Cust 1797348452035, balance:  [0E-10-->] 210.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aaaf0d0  session: 0x10aa07680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,045 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07680)   										 - 2026-12-15 07:27:32,045 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07680)   										 - 2026-12-15 07:27:32,046 - logic_logger - INFO
....Order[20] {AfterFlush Event} id: 20, notes: behave, customer_id: 20, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10aaad5d0  session: 0x10aa07680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,046 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Item Quantity Change ✅ (0.04 s)
&emsp;  Scenario: Item Quantity Change  
&emsp;&emsp;    Given a customer with credit limit 5000  
&emsp;&emsp;    And an order is placed with 2 Egyptian Cotton Sheets  
&emsp;&emsp;    When the item quantity is changed to 3  
&emsp;&emsp;    Then the order amount_total is quantity times unit_price  
&emsp;&emsp;    And the customer balance equals the order amount_total  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Item Quantity Change
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_order_to_kafka()  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    5. RowEvent Item.set_item_unit_price_from_supplier()  
  SysSupplierReq  
    6. RowEvent SysSupplierReq.select_supplier_via_ai()  
```
**Logic Log** in Scenario: Item Quantity Change (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa07350) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,070 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10aa09ed0  session: 0x10aa07350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,070 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: behave, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa09ed0  session: 0x10aa07350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,071 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07350)   										 - 2026-12-15 07:27:32,071 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07350)   										 - 2026-12-15 07:27:32,072 - logic_logger - INFO
..Order[21] {AfterFlush Event} id: 21, notes: behave, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa09ed0  session: 0x10aa07350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,072 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa07460) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,079 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 21, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa09bd0  session: 0x10aa07460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,079 - logic_logger - INFO
..Item[None] {Product Egyptian Cotton Sheets has 2 suppliers, requesting AI selection} id: None, order_id: 21, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa09bd0  session: 0x10aa07460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,080 - logic_logger - INFO
....SysSupplierReq[None] {Insert - AI supplier selection request} id: None, request: None, reason: None, created_on: None, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab14550  session: 0x10aa07460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,080 - logic_logger - INFO
....SysSupplierReq[None] {Calling LLM (no LLM configured) with 2 candidates, world conditions: Suez Canal blocked - use alternate shipping routes} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab14550  session: 0x10aa07460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,082 - logic_logger - INFO
....SysSupplierReq[None] {Using fallback (minimum cost): no LLM configured} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab14550  session: 0x10aa07460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,082 - logic_logger - INFO
..Item[None] {AI Request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes} id: None, order_id: 21, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa09bd0  session: 0x10aa07460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,083 - logic_logger - INFO
..Item[None] {AI Results: supplier_id=1, price=105.0000000000, reason=Fallback: Genuine Sheets of Cairo ($105.0000000000) - minimum cost (no LLM configured)} id: None, order_id: 21, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa09bd0  session: 0x10aa07460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,083 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 21, product_id: 6, quantity: 2, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10aa09bd0  session: 0x10aa07460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,083 - logic_logger - INFO
....Order[21] {Update - Adjusting order: amount_total} id: 21, notes: behave, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10aaaef50  session: 0x10aa07460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,083 - logic_logger - INFO
......Customer[21] {Update - Adjusting customer: balance} id: 21, name: Test Cust 1797348452064, balance:  [0E-10-->] 210.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ab24150  session: 0x10aa07460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,083 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07460)   										 - 2026-12-15 07:27:32,083 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07460)   										 - 2026-12-15 07:27:32,084 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10aaaef50  session: 0x10aa07460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,084 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa06e00) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,089 - logic_logger - INFO
..Item[19] {Update - client} id: 19, order_id: 21, product_id: 6, quantity:  [2-->] 3, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10aaafcd0  session: 0x10aa06e00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,089 - logic_logger - INFO
..Item[19] {Formula amount} id: 19, order_id: 21, product_id: 6, quantity:  [2-->] 3, amount:  [210.0000000000-->] 315.0000000000, unit_price: 105.0000000000  row: 0x10aaafcd0  session: 0x10aa06e00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,089 - logic_logger - INFO
....Order[21] {Update - Adjusting order: amount_total} id: 21, notes: behave, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 315.0000000000  row: 0x10aaaedd0  session: 0x10aa06e00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,089 - logic_logger - INFO
......Customer[21] {Update - Adjusting customer: balance} id: 21, name: Test Cust 1797348452064, balance:  [210.0000000000-->] 315.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ab24cd0  session: 0x10aa06e00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,090 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa06e00)   										 - 2026-12-15 07:27:32,090 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa06e00)   										 - 2026-12-15 07:27:32,091 - logic_logger - INFO
....Order[21] {AfterFlush Event} id: 21, notes: behave, customer_id: 21, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 315.0000000000  row: 0x10aaaedd0  session: 0x10aa06e00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,091 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Delete Item ✅ (0.02 s)
&emsp;  Scenario: Delete Item  
&emsp;&emsp;    Given a customer with credit limit 5000  
&emsp;&emsp;    And an order is placed with 2 Egyptian Cotton Sheets  
&emsp;&emsp;    When the item is deleted  
&emsp;&emsp;    Then the order amount_total is 0  
&emsp;&emsp;    And the customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Delete Item
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_order_to_kafka()  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    5. RowEvent Item.set_item_unit_price_from_supplier()  
  SysSupplierReq  
    6. RowEvent SysSupplierReq.select_supplier_via_ai()  
```
**Logic Log** in Scenario: Delete Item (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa058c0) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,102 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10aa0aed0  session: 0x10aa058c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,102 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: behave, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa0aed0  session: 0x10aa058c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,102 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa058c0)   										 - 2026-12-15 07:27:32,103 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa058c0)   										 - 2026-12-15 07:27:32,103 - logic_logger - INFO
..Order[22] {AfterFlush Event} id: 22, notes: behave, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa0aed0  session: 0x10aa058c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,103 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa05ae0) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,106 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 22, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaafb50  session: 0x10aa05ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,107 - logic_logger - INFO
..Item[None] {Product Egyptian Cotton Sheets has 2 suppliers, requesting AI selection} id: None, order_id: 22, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaafb50  session: 0x10aa05ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,107 - logic_logger - INFO
....SysSupplierReq[None] {Insert - AI supplier selection request} id: None, request: None, reason: None, created_on: None, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab15b30  session: 0x10aa05ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,107 - logic_logger - INFO
....SysSupplierReq[None] {Calling LLM (no LLM configured) with 2 candidates, world conditions: Suez Canal blocked - use alternate shipping routes} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab15b30  session: 0x10aa05ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,108 - logic_logger - INFO
....SysSupplierReq[None] {Using fallback (minimum cost): no LLM configured} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab15b30  session: 0x10aa05ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,108 - logic_logger - INFO
..Item[None] {AI Request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes} id: None, order_id: 22, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaafb50  session: 0x10aa05ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,108 - logic_logger - INFO
..Item[None] {AI Results: supplier_id=1, price=105.0000000000, reason=Fallback: Genuine Sheets of Cairo ($105.0000000000) - minimum cost (no LLM configured)} id: None, order_id: 22, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaafb50  session: 0x10aa05ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,108 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 22, product_id: 6, quantity: 2, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10aaafb50  session: 0x10aa05ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,108 - logic_logger - INFO
....Order[22] {Update - Adjusting order: amount_total} id: 22, notes: behave, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10ab24bd0  session: 0x10aa05ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,109 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test Cust 1797348452099, balance:  [0E-10-->] 210.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ab252d0  session: 0x10aa05ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,109 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa05ae0)   										 - 2026-12-15 07:27:32,109 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa05ae0)   										 - 2026-12-15 07:27:32,110 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: behave, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10ab24bd0  session: 0x10aa05ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,110 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa07240) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,112 - logic_logger - INFO
..Item[20] {Delete - client} id: 20, order_id: 22, product_id: 6, quantity: 2, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10aaada50  session: 0x10aa07240  ins_upd_dlt: dlt, initial: dlt - 2026-12-15 07:27:32,112 - logic_logger - INFO
....Order[22] {Update - Adjusting order: amount_total} id: 22, notes: behave, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 0E-10  row: 0x10aaae950  session: 0x10aa07240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,112 - logic_logger - INFO
......Customer[22] {Update - Adjusting customer: balance} id: 22, name: Test Cust 1797348452099, balance:  [210.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aaae350  session: 0x10aa07240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,113 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07240)   										 - 2026-12-15 07:27:32,113 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07240)   										 - 2026-12-15 07:27:32,114 - logic_logger - INFO
....Order[22] {AfterFlush Event} id: 22, notes: behave, customer_id: 22, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 0E-10  row: 0x10aaae950  session: 0x10aa07240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,114 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Move Item to Another Order ✅ (0.03 s)
&emsp;  Scenario: Move Item to Another Order  
&emsp;&emsp;    Given a customer with credit limit 5000  
&emsp;&emsp;    And an order is placed with 2 Egyptian Cotton Sheets  
&emsp;&emsp;    And a second order for a second customer exists  
&emsp;&emsp;    When the item is moved to the second order  
&emsp;&emsp;    Then the first order amount_total is 0 and the first customer balance is 0  
&emsp;&emsp;    And the second customer balance equals the item amount  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Move Item to Another Order
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_order_to_kafka()  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    5. RowEvent Item.set_item_unit_price_from_supplier()  
  SysSupplierReq  
    6. RowEvent SysSupplierReq.select_supplier_via_ai()  
```
**Logic Log** in Scenario: Move Item to Another Order (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa07460) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,122 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10aaad450  session: 0x10aa07460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,122 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: behave, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aaad450  session: 0x10aa07460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,122 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07460)   										 - 2026-12-15 07:27:32,122 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07460)   										 - 2026-12-15 07:27:32,123 - logic_logger - INFO
..Order[23] {AfterFlush Event} id: 23, notes: behave, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aaad450  session: 0x10aa07460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,123 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa07570) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,126 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 23, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaafa50  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,126 - logic_logger - INFO
..Item[None] {Product Egyptian Cotton Sheets has 2 suppliers, requesting AI selection} id: None, order_id: 23, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaafa50  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,127 - logic_logger - INFO
....SysSupplierReq[None] {Insert - AI supplier selection request} id: None, request: None, reason: None, created_on: None, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab14e10  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,127 - logic_logger - INFO
....SysSupplierReq[None] {Calling LLM (no LLM configured) with 2 candidates, world conditions: Suez Canal blocked - use alternate shipping routes} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab14e10  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,128 - logic_logger - INFO
....SysSupplierReq[None] {Using fallback (minimum cost): no LLM configured} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab14e10  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,128 - logic_logger - INFO
..Item[None] {AI Request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes} id: None, order_id: 23, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaafa50  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,128 - logic_logger - INFO
..Item[None] {AI Results: supplier_id=1, price=105.0000000000, reason=Fallback: Genuine Sheets of Cairo ($105.0000000000) - minimum cost (no LLM configured)} id: None, order_id: 23, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaafa50  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,128 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 23, product_id: 6, quantity: 2, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10aaafa50  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,128 - logic_logger - INFO
....Order[23] {Update - Adjusting order: amount_total} id: 23, notes: behave, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10ab24ad0  session: 0x10aa07570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,128 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Test Cust 1797348452119, balance:  [0E-10-->] 210.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ab255d0  session: 0x10aa07570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,128 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07570)   										 - 2026-12-15 07:27:32,128 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07570)   										 - 2026-12-15 07:27:32,129 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: behave, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10ab24ad0  session: 0x10aa07570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,129 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa07ce0) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,133 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10aaadcd0  session: 0x10aa07ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,134 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: behave, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aaadcd0  session: 0x10aa07ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,134 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07ce0)   										 - 2026-12-15 07:27:32,134 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07ce0)   										 - 2026-12-15 07:27:32,134 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: behave, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aaadcd0  session: 0x10aa07ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,134 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa07df0) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,138 - logic_logger - INFO
..Item[21] {Update - client} id: 21, order_id:  [23-->] 24, product_id: 6, quantity: 2, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10ab24e50  session: 0x10aa07df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,138 - logic_logger - INFO
..Item[21] {Prune Formula: amount [['quantity', 'unit_price']]} id: 21, order_id:  [23-->] 24, product_id: 6, quantity: 2, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10ab24e50  session: 0x10aa07df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,138 - logic_logger - INFO
....Order[24] {Update - Adjusting order: amount_total, amount_total} id: 24, notes: behave, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10ab262d0  session: 0x10aa07df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,138 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: Test Cust 1797348452130, balance:  [0E-10-->] 210.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ab26850  session: 0x10aa07df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,138 - logic_logger - INFO
....Order[23] {Update - Adjusting Old order} id: 23, notes: behave, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 0E-10  row: 0x10ab24c50  session: 0x10aa07df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,138 - logic_logger - INFO
......Customer[23] {Update - Adjusting customer: balance} id: 23, name: Test Cust 1797348452119, balance:  [210.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ab26ad0  session: 0x10aa07df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,139 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07df0)   										 - 2026-12-15 07:27:32,139 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07df0)   										 - 2026-12-15 07:27:32,139 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: behave, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10ab262d0  session: 0x10aa07df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,139 - logic_logger - INFO
....Order[23] {AfterFlush Event} id: 23, notes: behave, customer_id: 23, CreatedOn: None, date_shipped: None, amount_total:  [210.0000000000-->] 0E-10  row: 0x10ab24c50  session: 0x10aa07df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,139 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Ship Order Leaves Balance ✅ (0.02 s)
&emsp;  Scenario: Ship Order Leaves Balance  
&emsp;&emsp;    Given a customer with credit limit 5000  
&emsp;&emsp;    And an order is placed with 2 Egyptian Cotton Sheets  
&emsp;&emsp;    When the order is shipped  
&emsp;&emsp;    Then the customer balance is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Ship Order Leaves Balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_order_to_kafka()  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    5. RowEvent Item.set_item_unit_price_from_supplier()  
  SysSupplierReq  
    6. RowEvent SysSupplierReq.select_supplier_via_ai()  
```
**Logic Log** in Scenario: Ship Order Leaves Balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ab54270) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,148 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10aa3ef50  session: 0x10ab54270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,148 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: behave, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa3ef50  session: 0x10ab54270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,149 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab54270)   										 - 2026-12-15 07:27:32,149 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab54270)   										 - 2026-12-15 07:27:32,149 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: behave, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa3ef50  session: 0x10ab54270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,149 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab54490) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,152 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 25, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaac050  session: 0x10ab54490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,152 - logic_logger - INFO
..Item[None] {Product Egyptian Cotton Sheets has 2 suppliers, requesting AI selection} id: None, order_id: 25, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaac050  session: 0x10ab54490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,153 - logic_logger - INFO
....SysSupplierReq[None] {Insert - AI supplier selection request} id: None, request: None, reason: None, created_on: None, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab500f0  session: 0x10ab54490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,153 - logic_logger - INFO
....SysSupplierReq[None] {Calling LLM (no LLM configured) with 2 candidates, world conditions: Suez Canal blocked - use alternate shipping routes} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab500f0  session: 0x10ab54490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,154 - logic_logger - INFO
....SysSupplierReq[None] {Using fallback (minimum cost): no LLM configured} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab500f0  session: 0x10ab54490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,154 - logic_logger - INFO
..Item[None] {AI Request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes} id: None, order_id: 25, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaac050  session: 0x10ab54490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,154 - logic_logger - INFO
..Item[None] {AI Results: supplier_id=1, price=105.0000000000, reason=Fallback: Genuine Sheets of Cairo ($105.0000000000) - minimum cost (no LLM configured)} id: None, order_id: 25, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaac050  session: 0x10ab54490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,154 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 25, product_id: 6, quantity: 2, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10aaac050  session: 0x10ab54490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,154 - logic_logger - INFO
....Order[25] {Update - Adjusting order: amount_total} id: 25, notes: behave, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10ab26150  session: 0x10ab54490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,154 - logic_logger - INFO
......Customer[25] {Update - Adjusting customer: balance} id: 25, name: Test Cust 1797348452145, balance:  [0E-10-->] 210.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ab26f50  session: 0x10ab54490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,154 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab54490)   										 - 2026-12-15 07:27:32,154 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab54490)   										 - 2026-12-15 07:27:32,155 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: behave, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10ab26150  session: 0x10ab54490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,155 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab547c0) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,157 - logic_logger - INFO
..Order[25] {Update - client} id: 25, notes: behave, customer_id: 25, CreatedOn: None, date_shipped:  [None-->] 2026-11-10 00:00:00, amount_total: 210.0000000000  row: 0x10ab25cd0  session: 0x10ab547c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,158 - logic_logger - INFO
....Customer[25] {Update - Adjusting customer: balance} id: 25, name: Test Cust 1797348452145, balance:  [210.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ab273d0  session: 0x10ab547c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,158 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab547c0)   										 - 2026-12-15 07:27:32,158 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab547c0)   										 - 2026-12-15 07:27:32,158 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: behave, customer_id: 25, CreatedOn: None, date_shipped:  [None-->] 2026-11-10 00:00:00, amount_total: 210.0000000000  row: 0x10ab25cd0  session: 0x10ab547c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,158 - logic_logger - INFO
..Order[25] {publish_kafka_message: topic='order_shipping', key={'id': 25} [Note: **Kafka not enabled**]} id: 25, notes: behave, customer_id: 25, CreatedOn: None, date_shipped:  [None-->] 2026-11-10 00:00:00, amount_total: 210.0000000000  row: 0x10ab25cd0  session: 0x10ab547c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,158 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Unship Order Enters Balance ✅ (0.02 s)
&emsp;  Scenario: Unship Order Enters Balance  
&emsp;&emsp;    Given a customer with credit limit 5000  
&emsp;&emsp;    And an order is placed with 2 Egyptian Cotton Sheets  
&emsp;&emsp;    And the order is shipped  
&emsp;&emsp;    When the order is unshipped  
&emsp;&emsp;    Then the customer balance equals the order amount_total  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Unship Order Enters Balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_order_to_kafka()  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    5. RowEvent Item.set_item_unit_price_from_supplier()  
  SysSupplierReq  
    6. RowEvent SysSupplierReq.select_supplier_via_ai()  
```
**Logic Log** in Scenario: Unship Order Enters Balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ab548d0) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,165 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10aa09bd0  session: 0x10ab548d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,165 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: behave, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa09bd0  session: 0x10ab548d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,165 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab548d0)   										 - 2026-12-15 07:27:32,165 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab548d0)   										 - 2026-12-15 07:27:32,166 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa09bd0  session: 0x10ab548d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,166 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab549e0) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,169 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 26, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10ab24450  session: 0x10ab549e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,169 - logic_logger - INFO
..Item[None] {Product Egyptian Cotton Sheets has 2 suppliers, requesting AI selection} id: None, order_id: 26, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10ab24450  session: 0x10ab549e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,169 - logic_logger - INFO
....SysSupplierReq[None] {Insert - AI supplier selection request} id: None, request: None, reason: None, created_on: None, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab520d0  session: 0x10ab549e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,170 - logic_logger - INFO
....SysSupplierReq[None] {Calling LLM (no LLM configured) with 2 candidates, world conditions: Suez Canal blocked - use alternate shipping routes} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab520d0  session: 0x10ab549e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,171 - logic_logger - INFO
....SysSupplierReq[None] {Using fallback (minimum cost): no LLM configured} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab520d0  session: 0x10ab549e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,171 - logic_logger - INFO
..Item[None] {AI Request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes} id: None, order_id: 26, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10ab24450  session: 0x10ab549e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,171 - logic_logger - INFO
..Item[None] {AI Results: supplier_id=1, price=105.0000000000, reason=Fallback: Genuine Sheets of Cairo ($105.0000000000) - minimum cost (no LLM configured)} id: None, order_id: 26, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10ab24450  session: 0x10ab549e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,171 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 26, product_id: 6, quantity: 2, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10ab24450  session: 0x10ab549e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,171 - logic_logger - INFO
....Order[26] {Update - Adjusting order: amount_total} id: 26, notes: behave, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10ab26cd0  session: 0x10ab549e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,171 - logic_logger - INFO
......Customer[26] {Update - Adjusting customer: balance} id: 26, name: Test Cust 1797348452162, balance:  [0E-10-->] 210.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10aaaf950  session: 0x10ab549e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,171 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab549e0)   										 - 2026-12-15 07:27:32,171 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab549e0)   										 - 2026-12-15 07:27:32,172 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: behave, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10ab26cd0  session: 0x10ab549e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,172 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa07ac0) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,174 - logic_logger - INFO
..Order[26] {Update - client} id: 26, notes: behave, customer_id: 26, CreatedOn: None, date_shipped:  [None-->] 2026-11-10 00:00:00, amount_total: 210.0000000000  row: 0x10aaae4d0  session: 0x10aa07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,174 - logic_logger - INFO
....Customer[26] {Update - Adjusting customer: balance} id: 26, name: Test Cust 1797348452162, balance:  [210.0000000000-->] 0E-10, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ab26c50  session: 0x10aa07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,174 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07ac0)   										 - 2026-12-15 07:27:32,175 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07ac0)   										 - 2026-12-15 07:27:32,175 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave, customer_id: 26, CreatedOn: None, date_shipped:  [None-->] 2026-11-10 00:00:00, amount_total: 210.0000000000  row: 0x10aaae4d0  session: 0x10aa07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,175 - logic_logger - INFO
..Order[26] {publish_kafka_message: topic='order_shipping', key={'id': 26} [Note: **Kafka not enabled**]} id: 26, notes: behave, customer_id: 26, CreatedOn: None, date_shipped:  [None-->] 2026-11-10 00:00:00, amount_total: 210.0000000000  row: 0x10aaae4d0  session: 0x10aa07ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,175 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa07130) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,177 - logic_logger - INFO
..Order[26] {Update - client} id: 26, notes: behave, customer_id: 26, CreatedOn: None, date_shipped:  [2026-11-10-->] None, amount_total: 210.0000000000  row: 0x10aaae350  session: 0x10aa07130  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,177 - logic_logger - INFO
....Customer[26] {Update - Adjusting customer: balance} id: 26, name: Test Cust 1797348452162, balance:  [0E-10-->] 210.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ab24150  session: 0x10aa07130  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,177 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07130)   										 - 2026-12-15 07:27:32,177 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07130)   										 - 2026-12-15 07:27:32,178 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: behave, customer_id: 26, CreatedOn: None, date_shipped:  [2026-11-10-->] None, amount_total: 210.0000000000  row: 0x10aaae350  session: 0x10aa07130  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,178 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Credit Limit Boundary Accepted ✅ (0.02 s)
&emsp;  Scenario: Credit Limit Boundary Accepted  
&emsp;&emsp;    Given a customer whose credit limit equals the cost of 2 Egyptian Cotton Sheets  
&emsp;&emsp;    When an order is placed with 2 Egyptian Cotton Sheets  
&emsp;&emsp;    Then the order is accepted  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Credit Limit Boundary Accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_order_to_kafka()  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    5. RowEvent Item.set_item_unit_price_from_supplier()  
  SysSupplierReq  
    6. RowEvent SysSupplierReq.select_supplier_via_ai()  
```
**Logic Log** in Scenario: Credit Limit Boundary Accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa07350) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,188 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10aa0a150  session: 0x10aa07350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,188 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: behave, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa0a150  session: 0x10aa07350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,188 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07350)   										 - 2026-12-15 07:27:32,188 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07350)   										 - 2026-12-15 07:27:32,189 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: behave, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aa0a150  session: 0x10aa07350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,189 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa07570) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,192 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 27, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa3e650  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,192 - logic_logger - INFO
..Item[None] {Product Egyptian Cotton Sheets has 2 suppliers, requesting AI selection} id: None, order_id: 27, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa3e650  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,193 - logic_logger - INFO
....SysSupplierReq[None] {Insert - AI supplier selection request} id: None, request: None, reason: None, created_on: None, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10aad5c70  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,193 - logic_logger - INFO
....SysSupplierReq[None] {Calling LLM (no LLM configured) with 2 candidates, world conditions: Suez Canal blocked - use alternate shipping routes} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10aad5c70  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,194 - logic_logger - INFO
....SysSupplierReq[None] {Using fallback (minimum cost): no LLM configured} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10aad5c70  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,194 - logic_logger - INFO
..Item[None] {AI Request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes} id: None, order_id: 27, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa3e650  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,194 - logic_logger - INFO
..Item[None] {AI Results: supplier_id=1, price=105.0000000000, reason=Fallback: Genuine Sheets of Cairo ($105.0000000000) - minimum cost (no LLM configured)} id: None, order_id: 27, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aa3e650  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,194 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 27, product_id: 6, quantity: 2, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10aa3e650  session: 0x10aa07570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,194 - logic_logger - INFO
....Order[27] {Update - Adjusting order: amount_total} id: 27, notes: behave, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10ab272d0  session: 0x10aa07570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,194 - logic_logger - INFO
......Customer[27] {Update - Adjusting customer: balance} id: 27, name: Test Cust 1797348452185, balance:  [0E-10-->] 210.0000000000, credit_limit: 410.0000000000, email: None, email_opt_out: None  row: 0x10ab25f50  session: 0x10aa07570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,194 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07570)   										 - 2026-12-15 07:27:32,194 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07570)   										 - 2026-12-15 07:27:32,195 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: behave, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10ab272d0  session: 0x10aa07570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,195 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Exceed Credit Rejected ✅ (0.01 s)
&emsp;  Scenario: Exceed Credit Rejected  
&emsp;&emsp;    Given a customer with credit limit 1  
&emsp;&emsp;    When an order is placed with 2 Egyptian Cotton Sheets  
&emsp;&emsp;    Then the item is rejected with "exceeds credit limit"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Exceed Credit Rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
    2. Constraint Function: None  
  Order  
    3. RowEvent Order.send_order_to_kafka()  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    6. RowEvent Item.set_item_unit_price_from_supplier()  
  SysSupplierReq  
    7. RowEvent SysSupplierReq.select_supplier_via_ai()  
```
**Logic Log** in Scenario: Exceed Credit Rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa06cf0) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,202 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10aaafcd0  session: 0x10aa06cf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,202 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: behave, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aaafcd0  session: 0x10aa06cf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,202 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa06cf0)   										 - 2026-12-15 07:27:32,202 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa06cf0)   										 - 2026-12-15 07:27:32,203 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: behave, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10aaafcd0  session: 0x10aa06cf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,203 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa07240) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,206 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 28, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaafdd0  session: 0x10aa07240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,206 - logic_logger - INFO
..Item[None] {Product Egyptian Cotton Sheets has 2 suppliers, requesting AI selection} id: None, order_id: 28, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaafdd0  session: 0x10aa07240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,207 - logic_logger - INFO
....SysSupplierReq[None] {Insert - AI supplier selection request} id: None, request: None, reason: None, created_on: None, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab507d0  session: 0x10aa07240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,207 - logic_logger - INFO
....SysSupplierReq[None] {Calling LLM (no LLM configured) with 2 candidates, world conditions: Suez Canal blocked - use alternate shipping routes} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab507d0  session: 0x10aa07240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,208 - logic_logger - INFO
....SysSupplierReq[None] {Using fallback (minimum cost): no LLM configured} id: None, request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes, reason: None, created_on: 2026-12-15T07:27:32, fallback_used: None, item_id: None, product_id: 6, chosen_supplier_id: None, chosen_unit_price: None  row: 0x10ab507d0  session: 0x10aa07240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,208 - logic_logger - INFO
..Item[None] {AI Request: Select supplier for Egyptian Cotton Sheets: Candidates=[Sheets for Less of NJ($205.0, New Jersey, 2days), Genuine Sheets of Cairo($105.0, Near East, 1days)], World=Suez Canal blocked - use alternate shipping routes} id: None, order_id: 28, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaafdd0  session: 0x10aa07240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,208 - logic_logger - INFO
..Item[None] {AI Results: supplier_id=1, price=105.0000000000, reason=Fallback: Genuine Sheets of Cairo ($105.0000000000) - minimum cost (no LLM configured)} id: None, order_id: 28, product_id: 6, quantity: 2, amount: None, unit_price: None  row: 0x10aaafdd0  session: 0x10aa07240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,208 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 28, product_id: 6, quantity: 2, amount: 210.0000000000, unit_price: 105.0000000000  row: 0x10aaafdd0  session: 0x10aa07240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,208 - logic_logger - INFO
....Order[28] {Update - Adjusting order: amount_total} id: 28, notes: behave, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 210.0000000000  row: 0x10ab24d50  session: 0x10aa07240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,208 - logic_logger - INFO
......Customer[28] {Update - Adjusting customer: balance} id: 28, name: Test Cust 1797348452199, balance:  [0E-10-->] 210.0000000000, credit_limit: 1.0000000000, email: None, email_opt_out: None  row: 0x10ab25bd0  session: 0x10aa07240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,208 - logic_logger - INFO
......Customer[28] {Constraint Failure: balance (210.0000000000) exceeds credit limit (1.0000000000)} id: 28, name: Test Cust 1797348452199, balance:  [0E-10-->] 210.0000000000, credit_limit: 1.0000000000, email: None, email_opt_out: None  row: 0x10ab25bd0  session: 0x10aa07240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,208 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Product Without Suppliers Uses Product Price ✅ (0.02 s)
&emsp;  Scenario: Product Without Suppliers Uses Product Price  
&emsp;&emsp;    Given a customer with credit limit 5000  
&emsp;&emsp;    When an order is placed with 2 Widget  
&emsp;&emsp;    Then the item unit_price equals the Widget product price  
&emsp;&emsp;    And no audit row exists for the item  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Product Without Suppliers Uses Product Price
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_order_to_kafka()  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
    5. RowEvent Item.set_item_unit_price_from_supplier()  
```
**Logic Log** in Scenario: Product Without Suppliers Uses Product Price (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ab54270) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,216 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: behave, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ab271d0  session: 0x10ab54270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,216 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: behave, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ab271d0  session: 0x10ab54270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,216 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab54270)   										 - 2026-12-15 07:27:32,216 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab54270)   										 - 2026-12-15 07:27:32,216 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: behave, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ab271d0  session: 0x10ab54270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,216 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ab54160) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,220 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 29, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10ab257d0  session: 0x10ab54160  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,220 - logic_logger - INFO
..Item[None] {No suppliers for Widget, using product default price} id: None, order_id: 29, product_id: 2, quantity: 2, amount: None, unit_price: None  row: 0x10ab257d0  session: 0x10ab54160  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,220 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 29, product_id: 2, quantity: 2, amount: 180.0000000000, unit_price: 90.0000000000  row: 0x10ab257d0  session: 0x10ab54160  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,220 - logic_logger - INFO
....Order[29] {Update - Adjusting order: amount_total} id: 29, notes: behave, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000  row: 0x10ac61350  session: 0x10ab54160  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,220 - logic_logger - INFO
......Customer[29] {Update - Adjusting customer: balance} id: 29, name: Test Cust 1797348452212, balance:  [0E-10-->] 180.0000000000, credit_limit: 5000.0000000000, email: None, email_opt_out: None  row: 0x10ac62050  session: 0x10ab54160  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,220 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ab54160)   										 - 2026-12-15 07:27:32,221 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ab54160)   										 - 2026-12-15 07:27:32,221 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: behave, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 180.0000000000  row: 0x10ac61350  session: 0x10ab54160  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,221 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Supplier Count Adjusts ✅ (0.01 s)
&emsp;  Scenario: Supplier Count Adjusts  
&emsp;&emsp;    Given a new product with no suppliers  
&emsp;&emsp;    When a supplier is added to the new product  
&emsp;&emsp;    Then the product count_suppliers is 1  
&emsp;&emsp;    And when the product supplier is deleted the product count_suppliers is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Supplier Count Adjusts
```
  Product  
    1. Derive Product.count_suppliers as Count(ProductSupplier Where  - None)  
```
**Logic Log** in Scenario: Supplier Count Adjusts (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa07240) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,235 - logic_logger - INFO
..ProductSupplier[None] {Insert - client} id: None, product_id: 8, supplier_id: 1, supplier_part_number: None, unit_cost: 5, lead_time_days: 3  row: 0x10aa3c350  session: 0x10aa07240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:27:32,235 - logic_logger - INFO
....Product[8] {Update - Adjusting product: count_suppliers} id: 8, name: Test Product 1797348452229, count_suppliers:  [0-->] 1, unit_price: 10.0000000000  row: 0x10ab20910  session: 0x10aa07240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,235 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa07240)   										 - 2026-12-15 07:27:32,235 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa07240)   										 - 2026-12-15 07:27:32,236 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa05480) (sqlalchemy before_flush)			 - 2026-12-15 07:27:32,240 - logic_logger - INFO
..ProductSupplier[3] {Delete - client} id: 3, product_id: 8, supplier_id: 1, supplier_part_number: None, unit_cost: 5.0000000000, lead_time_days: 3  row: 0x10aaadcd0  session: 0x10aa05480  ins_upd_dlt: dlt, initial: dlt - 2026-12-15 07:27:32,240 - logic_logger - INFO
....Product[8] {Update - Adjusting product: count_suppliers} id: 8, name: Test Product 1797348452229, count_suppliers:  [1-->] 0, unit_price: 10.0000000000  row: 0x10ab20830  session: 0x10aa05480  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:27:32,240 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa05480)   										 - 2026-12-15 07:27:32,240 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa05480)   										 - 2026-12-15 07:27:32,240 - logic_logger - INFO

```
</details>

&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/samples/basic_demo_ai_rules-supplier/test/api_logic_server_behave/behave_run.py completed at December 15, 2026 07:27:32  
Behave run time: 0.316 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | December 15, 2026 09:44 |
| Generator | `requirements_traceability_report.py` 2.41 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 41a5610aa4f5) |
| Tests last ran | December 15, 2026 07:27 |
| Project | basic_demo_ai_rules-supplier |
| Source commit | d0273b60 (uncommitted changes) |
| Project created | November 10, 2026 17:33:44 |
| Requirement files read | `docs/requirements/app_integration/requirements.md` (sha256 f1ca8662)<br>`docs/requirements/check_credit/requirements.md` (sha256 965d672e)<br>`docs/requirements/demo_ai_rules_supplier/requirements.md` (sha256 f3a7037e) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

