# Requirements Traceability Report (RTR)

*Unlike most requirements documents, this one is derived from the running system, so it cannot drift from what the system does. That is possible because the logic is rules, not code: declarations you can read, enforced on every update. Each requirement is shown with the rules that implement it and the tests that prove it.*


**Project:** basic_demo_rule_reuse &nbsp;|&nbsp; **Generated:** December 15, 2026 09:44 &nbsp;|&nbsp; **Rules:** 7 &nbsp;|&nbsp; **Test scenarios:** 16 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.41

**Last test run:** December 15, 2026 07:23, took 0.34 s (2h 20m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 3 requirements implemented; all tested; all 16 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 16 passed, 0 failed (December 15, 2026 07:23, 2h 20m ago); took 0.34 s |
| Rules | 7 (5 declarative, 2 Python events) |
| Rule coverage | 6 of 7 rules ran in tests; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **3 to review** 🔴, 6 FYI 🟡: the assumptions the AI made beyond the requirements ([basic_demo_rule_reuse/ad-libs.md](basic_demo_rule_reuse/ad-libs.md)) |
| Security | not enabled; 10 roles, 0 row-level grants |
| Messages and APIs | 0 Kafka topics in, 1 out; 0 HTTP endpoints |
| Kafka | simulated, no broker: messages are tested through /consume_debug; live delivery not verified |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._



&nbsp;

### What flows in and out

```mermaid
flowchart LR
    sys[["basic_demo_rule_reuse<br/>7 rules, enforced at every commit"]]
    app("Admin App, JSON:API, agents") --> sys
    sys --> kout0[/"Kafka: order_shipping"/]
```

_Each arrow is a row of [Messages and APIs](#messages-and-apis) (dotted: data read on request). Every path in goes through the same rules._

**About this project** _(from [readme_standard.md](../../readme_standard.md))_

This is an order-management system for customers, orders, items and products. Five declarative rules keep a customer's balance within their credit limit, computed live from unshipped order totals, item amounts (quantity * unit price) and prices copied from products, on every insert, update or delete. Moving an order to another customer needs no rule of its own: the same balance sum adjusts both customers and the same credit check runs. A sixth rule publishes an order to Kafka topic `order_shipping` once, when it ships.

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
| Requirements | 3 |
| Implemented (at least one file) | 3 of 3 |
| Tested (at least one scenario) | 3 of 3 |
| Use cases | 2: Place Order, Move Order |
| Implementation not traced to a requirement | `security/declare_security.py` |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 16 passed, 0 failed; took 0.34 s |
| Scenarios with a logic log | 16 of 16 |
| Rules seen in at least one scenario's log | 6 of 7 (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

_Test results are as current as the last run (see the header). A gap is any requirement with no implementation or no test._

<details markdown>
<summary>How to read this table</summary>

Test results are read from `logs/behave.log`, so they are only as current as that run. Not recorded here: which version of a requirement the code was built against, and which clause of a requirement a given rule serves.

</details>



&nbsp;

### Traceability matrix

This is the requirements traceability matrix (RTM) that auditors expect: each requirement, what implements it, and the tests that cover it. The sections that follow go further, with the logs that show the rules ran.


<details markdown>
<summary>Show the matrix: 3 requirements, the files that implement them, and their tests</summary>

| Use case | Requirement | Implemented by | Rules | Tests |
|---|---|---|---|---|
| Place Order | Check Credit (Placing Orders) | [logic/logic_discovery/place_order/check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) | 5 | ✅ 11 scenarios: 11 passed |
| Place Order | App Integration | [logic/logic_discovery/place_order/app_integration.py](../../logic/logic_discovery/place_order/app_integration.py) | 1 | ✅ 3 scenarios: 3 passed |
| Move Order | Check Credit (Moving Orders to a different Customer) | covered by existing rules:<br>uses `Customer.balance` (Check Credit (Placing Orders))<br>uses `Customer.credit_limit_check` (Check Credit (Placing Orders))<br>(placeholder: [logic/logic_discovery/move_order/check_credit.py](../../logic/logic_discovery/move_order/check_credit.py)) | 2 | ✅ 2 scenarios: 2 passed |

</details>



&nbsp;

### Rule coverage by tests

**6 of 7 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when date_shipped is not None]` | App Integration | 16: Shipping an Order publishes it; Editing an unshipped Order does not publish; Editing a shipped Order does not publish again; +13 more |
| `Customer: balance <= credit_limit` | Check Credit (Placing Orders) | 2: Order over the credit limit is rejected; Moving an Order over the new Customer's limit is rejected |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None` | Check Credit (Placing Orders) | 16: Shipping an Order publishes it; Editing an unshipped Order does not publish; Editing a shipped Order does not publish again; +13 more |
| `Order.amount_total = sum(Item.amount)` | Check Credit (Placing Orders) | 16: Shipping an Order publishes it; Editing an unshipped Order does not publish; Editing a shipped Order does not publish again; +13 more |
| `Item.amount = quantity * unit_price` | Check Credit (Placing Orders) | 16: Shipping an Order publishes it; Editing an unshipped Order does not publish; Editing a shipped Order does not publish again; +13 more |
| `Item.unit_price = copy of Product.unit_price` | Check Credit (Placing Orders) | 16: Shipping an Order publishes it; Editing an unshipped Order does not publish; Editing a shipped Order does not publish again; +13 more |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |

</details>


_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**7 rules implement these requirements** (5 declarative, 2 Python events).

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
python system/ApiLogicServer-Internal-Dev/logic_diagram_gv.py samples/basic_demo_rule_reuse --each
```

Each diagram is saved under `docs/requirements/<name>/logic_diagrams/`. Then regenerate this report (`python requirements_traceability_report.py run`, from `test/api_logic_server_behave`).

</details>

&nbsp;


#### Check Credit (Placing Orders)

Use case: Place Order

Tests: ✅ 11 scenarios: 11 passed

```
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the unshipped Order amount_total
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price
    5. The Item unit_price is copied from the Product unit_price
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Customer: balance <= credit_limit` | constraint | declarative | Error: Customer balance ({row.balance}) exceeds credit limit ({row.credit_limit}) | [check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) |
| `Order.amount_total = sum(Item.amount)` | sum | declarative |  | [check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) |
| `Item.amount = quantity * unit_price` | formula | declarative |  | [check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) |
| `Item.unit_price = copy of Product.unit_price` | copy | declarative |  | [check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) |

#### App Integration

Use case: Place Order

Tests: ✅ 3 scenarios: 3 passed

```
    1. Publish the Order to Kafka topic 'order_shipping' when the date_shipped becomes not None.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when date_shipped is not None]` | after_flush_row_event | event (Python) | (no docstring) | [app_integration.py](../../logic/logic_discovery/place_order/app_integration.py) |

#### Check Credit (Moving Orders to a different Customer)

Use case: Move Order

Tests: ✅ 2 scenarios: 2 passed

```
    1. Recompute the customers balances as the sum of the unhipped order totals
    2. The Customer's balance must not exceed the credit limit
    Uses: Customer.balance (Check Credit), Customer.credit_limit_check (Check Credit)
```

**Covered by existing rules.** This requirement needs no rules of its own: it is met by `Customer.balance` (Check Credit (Placing Orders)), `Customer.credit_limit_check` (Check Credit (Placing Orders)), which the engine enforces on every write path, automatically. Rules are not written per path, so a requirement about one path is usually already met. Kept for its tests, and so that a change to the rule it uses shows here.

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `check_credit.py` | module |  | On Moving Orders to a different Customer, Check Credit | [check_credit.py](../../logic/logic_discovery/move_order/check_credit.py) |
| `Customer.balance = sum(Order.amount_total) where date_shipped is None` | sum | declarative | (used from Check Credit (Placing Orders): `Customer.balance`) | [check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) |
| `Customer: balance <= credit_limit` | constraint | declarative | Error: Customer balance ({row.balance}) exceeds credit limit ({row.credit_limit}) (used from Check Credit (Placing Orders): `Customer.credit_limit_check`) | [check_credit.py](../../logic/logic_discovery/place_order/check_credit.py) |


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
| ⬅ out | Kafka | `order_shipping` | ⚠ message checked in the log, not on the topic | Order.after_flush_row_event → kafka_producer.send_row_to_kafka() [when date_shipped is not None] - (no docstring) |  |  | App Integration |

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

**✅ 16 scenarios: 16 passed, 0 failed; took 0.34 s** (from the last run, `logs/behave.log`).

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
- Check Credit (Placing Orders)
- App Integration
- Check Credit (Moving Orders to a different Customer)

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
<summary>Show the 16 scenarios, each with the rules it ran and its logic log</summary>


&nbsp;
&nbsp;

### Feature: App Integration  

&nbsp;
&nbsp;

#### Scenario: Shipping an Order publishes it ✅ (0.02 s)
&emsp;  Scenario: Shipping an Order publishes it  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    And Order "O1" is created for "Ann" with 1 Widget  
&emsp;&emsp;    When Order "O1" is shipped  
&emsp;&emsp;    Then Order "O1" is published to topic "order_shipping" 1 time  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipping an Order publishes it
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Shipping an Order publishes it (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c88f110) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,742 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca0f150  session: 0x10c88f110  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,742 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca0f150  session: 0x10c88f110  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,742 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c88f110)   										 - 2026-12-15 07:23:48,742 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c88f110)   										 - 2026-12-15 07:23:48,743 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: test O1, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca0f150  session: 0x10c88f110  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,743 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c94b6f0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,748 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 24, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10c9b66d0  session: 0x10c94b6f0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,748 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 24, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10c9b66d0  session: 0x10c94b6f0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,749 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 24, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10c9b66d0  session: 0x10c94b6f0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,749 - logic_logger - INFO
....Order[24] {Update - Adjusting order: amount_total} id: 24, notes: test O1, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ca3c5d0  session: 0x10c94b6f0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,749 - logic_logger - INFO
......Customer[24] {Update - Adjusting customer: balance} id: 24, name: Ann 1797348228736, balance:  [0E-10-->] 90.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca3e0d0  session: 0x10c94b6f0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,750 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c94b6f0)   										 - 2026-12-15 07:23:48,750 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c94b6f0)   										 - 2026-12-15 07:23:48,752 - logic_logger - INFO
....Order[24] {AfterFlush Event} id: 24, notes: test O1, customer_id: 24, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ca3c5d0  session: 0x10c94b6f0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,752 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c8b6330) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,756 - logic_logger - INFO
..Order[24] {Update - client} id: 24, notes: test O1, customer_id: 24, CreatedOn: None, date_shipped:  [None-->] 2026-11-22 00:00:00, amount_total: 90.0000000000  row: 0x10ca3f1d0  session: 0x10c8b6330  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,756 - logic_logger - INFO
....Customer[24] {Update - Adjusting customer: balance} id: 24, name: Ann 1797348228736, balance:  [90.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca98f50  session: 0x10c8b6330  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,756 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c8b6330)   										 - 2026-12-15 07:23:48,756 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c8b6330)   										 - 2026-12-15 07:23:48,757 - logic_logger - INFO
..Order[24] {AfterFlush Event} id: 24, notes: test O1, customer_id: 24, CreatedOn: None, date_shipped:  [None-->] 2026-11-22 00:00:00, amount_total: 90.0000000000  row: 0x10ca3f1d0  session: 0x10c8b6330  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,757 - logic_logger - INFO
..Order[24] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 24, notes: test O1, customer_id: 24, CreatedOn: None, date_shipped:  [None-->] 2026-11-22 00:00:00, amount_total: 90.0000000000  row: 0x10ca3f1d0  session: 0x10c8b6330  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,757 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Editing an unshipped Order does not publish ✅ (0.02 s)
&emsp;  Scenario: Editing an unshipped Order does not publish  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    And Order "O1" is created for "Ann" with 1 Widget  
&emsp;&emsp;    When Order "O1" notes are changed  
&emsp;&emsp;    Then Order "O1" is published to topic "order_shipping" 0 times  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Editing an unshipped Order does not publish
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Editing an unshipped Order does not publish (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c977ac0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,764 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca0d3d0  session: 0x10c977ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,764 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca0d3d0  session: 0x10c977ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,764 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c977ac0)   										 - 2026-12-15 07:23:48,764 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c977ac0)   										 - 2026-12-15 07:23:48,765 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes: test O1, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca0d3d0  session: 0x10c977ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,765 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c9779b0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,768 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 25, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ca3d8d0  session: 0x10c9779b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,769 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 25, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ca3d8d0  session: 0x10c9779b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,769 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 25, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ca3d8d0  session: 0x10c9779b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,769 - logic_logger - INFO
....Order[25] {Update - Adjusting order: amount_total} id: 25, notes: test O1, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ca988d0  session: 0x10c9779b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,769 - logic_logger - INFO
......Customer[25] {Update - Adjusting customer: balance} id: 25, name: Ann 1797348228760, balance:  [0E-10-->] 90.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca99550  session: 0x10c9779b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,769 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c9779b0)   										 - 2026-12-15 07:23:48,769 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c9779b0)   										 - 2026-12-15 07:23:48,770 - logic_logger - INFO
....Order[25] {AfterFlush Event} id: 25, notes: test O1, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ca988d0  session: 0x10c9779b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,770 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca69040) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,772 - logic_logger - INFO
..Order[25] {Update - client} id: 25, notes:  [test O1-->] edited 1797348228771, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 90.0000000000  row: 0x10ca987d0  session: 0x10ca69040  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,772 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca69040)   										 - 2026-12-15 07:23:48,772 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca69040)   										 - 2026-12-15 07:23:48,773 - logic_logger - INFO
..Order[25] {AfterFlush Event} id: 25, notes:  [test O1-->] edited 1797348228771, customer_id: 25, CreatedOn: None, date_shipped: None, amount_total: 90.0000000000  row: 0x10ca987d0  session: 0x10ca69040  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,773 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Editing a shipped Order does not publish again ✅ (0.02 s)
&emsp;  Scenario: Editing a shipped Order does not publish again  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    And Order "O1" is created for "Ann" with 1 Widget  
&emsp;&emsp;    And Order "O1" is shipped  
&emsp;&emsp;    When Order "O1" notes are changed  
&emsp;&emsp;    Then Order "O1" is published to topic "order_shipping" 1 time  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Editing a shipped Order does not publish again
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Editing a shipped Order does not publish again (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ca69590) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,779 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca3f2d0  session: 0x10ca69590  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,779 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3f2d0  session: 0x10ca69590  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,779 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca69590)   										 - 2026-12-15 07:23:48,779 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca69590)   										 - 2026-12-15 07:23:48,779 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: test O1, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3f2d0  session: 0x10ca69590  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,779 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca697b0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,783 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 26, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ca3ec50  session: 0x10ca697b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,783 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 26, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ca3ec50  session: 0x10ca697b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,783 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 26, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ca3ec50  session: 0x10ca697b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,783 - logic_logger - INFO
....Order[26] {Update - Adjusting order: amount_total} id: 26, notes: test O1, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ca98c50  session: 0x10ca697b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,783 - logic_logger - INFO
......Customer[26] {Update - Adjusting customer: balance} id: 26, name: Ann 1797348228775, balance:  [0E-10-->] 90.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca99e50  session: 0x10ca697b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,784 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca697b0)   										 - 2026-12-15 07:23:48,784 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca697b0)   										 - 2026-12-15 07:23:48,784 - logic_logger - INFO
....Order[26] {AfterFlush Event} id: 26, notes: test O1, customer_id: 26, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ca98c50  session: 0x10ca697b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,784 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca698c0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,787 - logic_logger - INFO
..Order[26] {Update - client} id: 26, notes: test O1, customer_id: 26, CreatedOn: None, date_shipped:  [None-->] 2026-11-22 00:00:00, amount_total: 90.0000000000  row: 0x10ca98cd0  session: 0x10ca698c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,787 - logic_logger - INFO
....Customer[26] {Update - Adjusting customer: balance} id: 26, name: Ann 1797348228775, balance:  [90.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca9a2d0  session: 0x10ca698c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,787 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca698c0)   										 - 2026-12-15 07:23:48,787 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca698c0)   										 - 2026-12-15 07:23:48,787 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes: test O1, customer_id: 26, CreatedOn: None, date_shipped:  [None-->] 2026-11-22 00:00:00, amount_total: 90.0000000000  row: 0x10ca98cd0  session: 0x10ca698c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,787 - logic_logger - INFO
..Order[26] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 26, notes: test O1, customer_id: 26, CreatedOn: None, date_shipped:  [None-->] 2026-11-22 00:00:00, amount_total: 90.0000000000  row: 0x10ca98cd0  session: 0x10ca698c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,787 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca69bf0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,789 - logic_logger - INFO
..Order[26] {Update - client} id: 26, notes:  [test O1-->] edited 1797348228789, customer_id: 26, CreatedOn: None, date_shipped: 2026-11-22, amount_total: 90.0000000000  row: 0x10ca98d50  session: 0x10ca69bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,790 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca69bf0)   										 - 2026-12-15 07:23:48,790 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca69bf0)   										 - 2026-12-15 07:23:48,790 - logic_logger - INFO
..Order[26] {AfterFlush Event} id: 26, notes:  [test O1-->] edited 1797348228789, customer_id: 26, CreatedOn: None, date_shipped: 2026-11-22, amount_total: 90.0000000000  row: 0x10ca98d50  session: 0x10ca69bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,790 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Check Credit  

&nbsp;
&nbsp;

#### Scenario: Order with Item is created ✅ (0.01 s)
&emsp;  Scenario: Order with Item is created  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    When Order "O1" is created for "Ann" with 2 Gadget  
&emsp;&emsp;    Then Item of Order "O1" has unit_price 150 and amount 300  
&emsp;&emsp;    And Order "O1" amount_total is 300  
&emsp;&emsp;    And Customer "Ann" balance is 300  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order with Item is created
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order with Item is created (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c9778a0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,796 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca3dc50  session: 0x10c9778a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,796 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3dc50  session: 0x10c9778a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,796 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c9778a0)   										 - 2026-12-15 07:23:48,797 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c9778a0)   										 - 2026-12-15 07:23:48,797 - logic_logger - INFO
..Order[27] {AfterFlush Event} id: 27, notes: test O1, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3dc50  session: 0x10c9778a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,797 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c977460) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,800 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 27, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca0ead0  session: 0x10c977460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,800 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 27, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca0ead0  session: 0x10c977460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,800 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 27, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca0ead0  session: 0x10c977460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,800 - logic_logger - INFO
....Order[27] {Update - Adjusting order: amount_total} id: 27, notes: test O1, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca9a1d0  session: 0x10c977460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,801 - logic_logger - INFO
......Customer[27] {Update - Adjusting customer: balance} id: 27, name: Ann 1797348228793, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca99650  session: 0x10c977460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,801 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c977460)   										 - 2026-12-15 07:23:48,801 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c977460)   										 - 2026-12-15 07:23:48,801 - logic_logger - INFO
....Order[27] {AfterFlush Event} id: 27, notes: test O1, customer_id: 27, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca9a1d0  session: 0x10c977460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,801 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Item quantity is changed ✅ (0.02 s)
&emsp;  Scenario: Item quantity is changed  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    And Order "O1" is created for "Ann" with 2 Gadget  
&emsp;&emsp;    When Item of Order "O1" quantity is changed to 3  
&emsp;&emsp;    Then Item of Order "O1" has unit_price 150 and amount 450  
&emsp;&emsp;    And Order "O1" amount_total is 450  
&emsp;&emsp;    And Customer "Ann" balance is 450  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Item quantity is changed
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Item quantity is changed (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ca699d0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,811 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca3fc50  session: 0x10ca699d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,811 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3fc50  session: 0x10ca699d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,811 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca699d0)   										 - 2026-12-15 07:23:48,812 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca699d0)   										 - 2026-12-15 07:23:48,812 - logic_logger - INFO
..Order[28] {AfterFlush Event} id: 28, notes: test O1, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3fc50  session: 0x10ca699d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,812 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca696a0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,815 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 28, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca3d1d0  session: 0x10ca696a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,815 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 28, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca3d1d0  session: 0x10ca696a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,815 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 28, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca3d1d0  session: 0x10ca696a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,815 - logic_logger - INFO
....Order[28] {Update - Adjusting order: amount_total} id: 28, notes: test O1, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca99450  session: 0x10ca696a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,815 - logic_logger - INFO
......Customer[28] {Update - Adjusting customer: balance} id: 28, name: Ann 1797348228808, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca989d0  session: 0x10ca696a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,816 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca696a0)   										 - 2026-12-15 07:23:48,816 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca696a0)   										 - 2026-12-15 07:23:48,816 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: test O1, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca99450  session: 0x10ca696a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,816 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca69370) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,819 - logic_logger - INFO
..Item[27] {Update - client} id: 27, order_id: 28, product_id: 1, quantity:  [2-->] 3, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca9a3d0  session: 0x10ca69370  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,819 - logic_logger - INFO
..Item[27] {Formula amount} id: 27, order_id: 28, product_id: 1, quantity:  [2-->] 3, amount:  [300.0000000000-->] 450.0000000000, unit_price: 150.0000000000  row: 0x10ca9a3d0  session: 0x10ca69370  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,819 - logic_logger - INFO
....Order[28] {Update - Adjusting order: amount_total} id: 28, notes: test O1, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 450.0000000000  row: 0x10ca99750  session: 0x10ca69370  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,819 - logic_logger - INFO
......Customer[28] {Update - Adjusting customer: balance} id: 28, name: Ann 1797348228808, balance:  [300.0000000000-->] 450.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca9ab50  session: 0x10ca69370  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,819 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca69370)   										 - 2026-12-15 07:23:48,819 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca69370)   										 - 2026-12-15 07:23:48,820 - logic_logger - INFO
....Order[28] {AfterFlush Event} id: 28, notes: test O1, customer_id: 28, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 450.0000000000  row: 0x10ca99750  session: 0x10ca69370  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,820 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Item product is changed ✅ (0.02 s)
&emsp;  Scenario: Item product is changed  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    And Order "O1" is created for "Ann" with 2 Gadget  
&emsp;&emsp;    When Item of Order "O1" product is changed to Widget  
&emsp;&emsp;    Then Item of Order "O1" has unit_price 90 and amount 180  
&emsp;&emsp;    And Order "O1" amount_total is 180  
&emsp;&emsp;    And Customer "Ann" balance is 180  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Item product is changed
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Item product is changed (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ca68d10) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,829 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca3e450  session: 0x10ca68d10  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,829 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3e450  session: 0x10ca68d10  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,829 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca68d10)   										 - 2026-12-15 07:23:48,830 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca68d10)   										 - 2026-12-15 07:23:48,830 - logic_logger - INFO
..Order[29] {AfterFlush Event} id: 29, notes: test O1, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3e450  session: 0x10ca68d10  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,830 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca68270) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,833 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 29, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca3d8d0  session: 0x10ca68270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,833 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 29, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca3d8d0  session: 0x10ca68270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,833 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 29, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca3d8d0  session: 0x10ca68270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,833 - logic_logger - INFO
....Order[29] {Update - Adjusting order: amount_total} id: 29, notes: test O1, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca9a050  session: 0x10ca68270  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,834 - logic_logger - INFO
......Customer[29] {Update - Adjusting customer: balance} id: 29, name: Ann 1797348228826, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca9b250  session: 0x10ca68270  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,834 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca68270)   										 - 2026-12-15 07:23:48,834 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca68270)   										 - 2026-12-15 07:23:48,834 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: test O1, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca9a050  session: 0x10ca68270  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,834 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca69d00) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,838 - logic_logger - INFO
..Item[28] {Update - client} id: 28, order_id: 29, product_id:  [1-->] 2, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca99950  session: 0x10ca69d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,838 - logic_logger - INFO
..Item[28] {copy_rules for role: product - unit_price} id: 28, order_id: 29, product_id:  [1-->] 2, quantity: 2, amount: 300.0000000000, unit_price:  [150.0000000000-->] 90.0000000000  row: 0x10ca99950  session: 0x10ca69d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,838 - logic_logger - INFO
..Item[28] {Formula amount} id: 28, order_id: 29, product_id:  [1-->] 2, quantity: 2, amount:  [300.0000000000-->] 180.0000000000, unit_price:  [150.0000000000-->] 90.0000000000  row: 0x10ca99950  session: 0x10ca69d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,839 - logic_logger - INFO
....Order[29] {Update - Adjusting order: amount_total} id: 29, notes: test O1, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 180.0000000000  row: 0x10ca9b450  session: 0x10ca69d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,839 - logic_logger - INFO
......Customer[29] {Update - Adjusting customer: balance} id: 29, name: Ann 1797348228826, balance:  [300.0000000000-->] 180.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca9bed0  session: 0x10ca69d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,839 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca69d00)   										 - 2026-12-15 07:23:48,839 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca69d00)   										 - 2026-12-15 07:23:48,839 - logic_logger - INFO
....Order[29] {AfterFlush Event} id: 29, notes: test O1, customer_id: 29, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 180.0000000000  row: 0x10ca9b450  session: 0x10ca69d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,839 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Item is deleted ✅ (0.02 s)
&emsp;  Scenario: Item is deleted  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    And Order "O1" is created for "Ann" with 2 Gadget  
&emsp;&emsp;    When Item of Order "O1" is deleted  
&emsp;&emsp;    Then Order "O1" amount_total is 0  
&emsp;&emsp;    And Customer "Ann" balance is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Item is deleted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Item is deleted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ca69e10) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,848 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca3f1d0  session: 0x10ca69e10  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,848 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3f1d0  session: 0x10ca69e10  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,848 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca69e10)   										 - 2026-12-15 07:23:48,849 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca69e10)   										 - 2026-12-15 07:23:48,849 - logic_logger - INFO
..Order[30] {AfterFlush Event} id: 30, notes: test O1, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3f1d0  session: 0x10ca69e10  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,849 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca6a8b0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,852 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 30, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca9b1d0  session: 0x10ca6a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,852 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 30, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca9b1d0  session: 0x10ca6a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,853 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 30, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca9b1d0  session: 0x10ca6a8b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,853 - logic_logger - INFO
....Order[30] {Update - Adjusting order: amount_total} id: 30, notes: test O1, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca9bcd0  session: 0x10ca6a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,853 - logic_logger - INFO
......Customer[30] {Update - Adjusting customer: balance} id: 30, name: Ann 1797348228845, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cae83d0  session: 0x10ca6a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,853 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca6a8b0)   										 - 2026-12-15 07:23:48,853 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca6a8b0)   										 - 2026-12-15 07:23:48,854 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: test O1, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca9bcd0  session: 0x10ca6a8b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,854 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c977f00) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,856 - logic_logger - INFO
..Item[29] {Delete - client} id: 29, order_id: 30, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca9a550  session: 0x10c977f00  ins_upd_dlt: dlt, initial: dlt - 2026-12-15 07:23:48,856 - logic_logger - INFO
....Order[30] {Update - Adjusting order: amount_total} id: 30, notes: test O1, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10  row: 0x10ca9bd50  session: 0x10c977f00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,856 - logic_logger - INFO
......Customer[30] {Update - Adjusting customer: balance} id: 30, name: Ann 1797348228845, balance:  [300.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca996d0  session: 0x10c977f00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,856 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c977f00)   										 - 2026-12-15 07:23:48,856 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c977f00)   										 - 2026-12-15 07:23:48,857 - logic_logger - INFO
....Order[30] {AfterFlush Event} id: 30, notes: test O1, customer_id: 30, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10  row: 0x10ca9bd50  session: 0x10c977f00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,857 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Item is moved to another Order ✅ (0.03 s)
&emsp;  Scenario: Item is moved to another Order  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    And Order "O1" is created for "Ann" with 2 Gadget  
&emsp;&emsp;    And Order "O2" is created for "Ann" with 1 Widget  
&emsp;&emsp;    When Item of Order "O1" is moved to Order "O2"  
&emsp;&emsp;    Then Order "O1" amount_total is 0  
&emsp;&emsp;    And Order "O2" amount_total is 390  
&emsp;&emsp;    And Customer "Ann" balance is 390  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Item is moved to another Order
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Item is moved to another Order (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c977020) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,864 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10c9fc450  session: 0x10c977020  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,865 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10c9fc450  session: 0x10c977020  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,865 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c977020)   										 - 2026-12-15 07:23:48,865 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c977020)   										 - 2026-12-15 07:23:48,865 - logic_logger - INFO
..Order[31] {AfterFlush Event} id: 31, notes: test O1, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10c9fc450  session: 0x10c977020  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,865 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c9779b0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,868 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 31, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca98850  session: 0x10c9779b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,868 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 31, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca98850  session: 0x10c9779b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,869 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 31, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca98850  session: 0x10c9779b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,869 - logic_logger - INFO
....Order[31] {Update - Adjusting order: amount_total} id: 31, notes: test O1, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca992d0  session: 0x10c9779b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,869 - logic_logger - INFO
......Customer[31] {Update - Adjusting customer: balance} id: 31, name: Ann 1797348228862, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca989d0  session: 0x10c9779b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,869 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c9779b0)   										 - 2026-12-15 07:23:48,869 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c9779b0)   										 - 2026-12-15 07:23:48,870 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: test O1, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca992d0  session: 0x10c9779b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,870 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c977460) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,872 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O2, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca994d0  session: 0x10c977460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,872 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O2, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca994d0  session: 0x10c977460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,872 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c977460)   										 - 2026-12-15 07:23:48,872 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c977460)   										 - 2026-12-15 07:23:48,873 - logic_logger - INFO
..Order[32] {AfterFlush Event} id: 32, notes: test O2, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca994d0  session: 0x10c977460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,873 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca6a140) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,876 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 32, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ca990d0  session: 0x10ca6a140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,876 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 32, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ca990d0  session: 0x10ca6a140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,876 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 32, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ca990d0  session: 0x10ca6a140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,876 - logic_logger - INFO
....Order[32] {Update - Adjusting order: amount_total} id: 32, notes: test O2, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ca9a950  session: 0x10ca6a140  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,876 - logic_logger - INFO
......Customer[31] {Update - Adjusting customer: balance} id: 31, name: Ann 1797348228862, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca3ddd0  session: 0x10ca6a140  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,877 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca6a140)   										 - 2026-12-15 07:23:48,877 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca6a140)   										 - 2026-12-15 07:23:48,877 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: test O2, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ca9a950  session: 0x10ca6a140  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,877 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca6a250) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,879 - logic_logger - INFO
..Item[30] {Update - client} id: 30, order_id:  [31-->] 32, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca9b650  session: 0x10ca6a250  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,880 - logic_logger - INFO
..Item[30] {Prune Formula: amount [['quantity', 'unit_price']]} id: 30, order_id:  [31-->] 32, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca9b650  session: 0x10ca6a250  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,880 - logic_logger - INFO
....Order[32] {Update - Adjusting order: amount_total, amount_total} id: 32, notes: test O2, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10ca3d9d0  session: 0x10ca6a250  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,880 - logic_logger - INFO
......Customer[31] {Update - Adjusting customer: balance} id: 31, name: Ann 1797348228862, balance:  [390.0000000000-->] 690.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca3ead0  session: 0x10ca6a250  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,880 - logic_logger - INFO
....Order[31] {Update - Adjusting Old order} id: 31, notes: test O1, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10  row: 0x10ca3f1d0  session: 0x10ca6a250  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,880 - logic_logger - INFO
......Customer[31] {Update - Adjusting customer: balance} id: 31, name: Ann 1797348228862, balance:  [690.0000000000-->] 390.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca3ead0  session: 0x10ca6a250  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,880 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca6a250)   										 - 2026-12-15 07:23:48,880 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca6a250)   										 - 2026-12-15 07:23:48,881 - logic_logger - INFO
....Order[32] {AfterFlush Event} id: 32, notes: test O2, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [90.0000000000-->] 390.0000000000  row: 0x10ca3d9d0  session: 0x10ca6a250  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,881 - logic_logger - INFO
....Order[31] {AfterFlush Event} id: 31, notes: test O1, customer_id: 31, CreatedOn: None, date_shipped: None, amount_total:  [300.0000000000-->] 0E-10  row: 0x10ca3f1d0  session: 0x10ca6a250  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,881 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order is deleted ✅ (0.02 s)
&emsp;  Scenario: Order is deleted  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    And Order "O1" is created for "Ann" with 2 Gadget  
&emsp;&emsp;    And Order "O2" is created for "Ann" with 1 Widget  
&emsp;&emsp;    When Order "O1" is deleted  
&emsp;&emsp;    Then Customer "Ann" balance is 90  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order is deleted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order is deleted (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ca689e0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,890 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10c9989d0  session: 0x10ca689e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,890 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10c9989d0  session: 0x10ca689e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,890 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca689e0)   										 - 2026-12-15 07:23:48,890 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca689e0)   										 - 2026-12-15 07:23:48,891 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test O1, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10c9989d0  session: 0x10ca689e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,891 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca69150) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,894 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 33, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca9b5d0  session: 0x10ca69150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,894 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 33, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca9b5d0  session: 0x10ca69150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,894 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 33, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca9b5d0  session: 0x10ca69150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,894 - logic_logger - INFO
....Order[33] {Update - Adjusting order: amount_total} id: 33, notes: test O1, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca99050  session: 0x10ca69150  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,894 - logic_logger - INFO
......Customer[32] {Update - Adjusting customer: balance} id: 32, name: Ann 1797348228887, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cae81d0  session: 0x10ca69150  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,895 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca69150)   										 - 2026-12-15 07:23:48,895 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca69150)   										 - 2026-12-15 07:23:48,895 - logic_logger - INFO
....Order[33] {AfterFlush Event} id: 33, notes: test O1, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca99050  session: 0x10ca69150  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,895 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca69260) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,897 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O2, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca3cd50  session: 0x10ca69260  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,897 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O2, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3cd50  session: 0x10ca69260  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,897 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca69260)   										 - 2026-12-15 07:23:48,898 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca69260)   										 - 2026-12-15 07:23:48,898 - logic_logger - INFO
..Order[34] {AfterFlush Event} id: 34, notes: test O2, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3cd50  session: 0x10ca69260  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,898 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca69590) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,901 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 34, product_id: 2, quantity: 1, amount: None, unit_price: None  row: 0x10ca3d7d0  session: 0x10ca69590  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,901 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 34, product_id: 2, quantity: 1, amount: None, unit_price: 90.0000000000  row: 0x10ca3d7d0  session: 0x10ca69590  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,902 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 34, product_id: 2, quantity: 1, amount: 90.0000000000, unit_price: 90.0000000000  row: 0x10ca3d7d0  session: 0x10ca69590  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,902 - logic_logger - INFO
....Order[34] {Update - Adjusting order: amount_total} id: 34, notes: test O2, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ca987d0  session: 0x10ca69590  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,902 - logic_logger - INFO
......Customer[32] {Update - Adjusting customer: balance} id: 32, name: Ann 1797348228887, balance:  [300.0000000000-->] 390.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cae87d0  session: 0x10ca69590  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,902 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca69590)   										 - 2026-12-15 07:23:48,902 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca69590)   										 - 2026-12-15 07:23:48,902 - logic_logger - INFO
....Order[34] {AfterFlush Event} id: 34, notes: test O2, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 90.0000000000  row: 0x10ca987d0  session: 0x10ca69590  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,903 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca697b0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,905 - logic_logger - INFO
..Order[33] {Delete - client} id: 33, notes: test O1, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000  row: 0x10ca99650  session: 0x10ca697b0  ins_upd_dlt: dlt, initial: dlt - 2026-12-15 07:23:48,905 - logic_logger - INFO
....Customer[32] {Update - Adjusting customer: balance} id: 32, name: Ann 1797348228887, balance:  [390.0000000000-->] 90.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cae8450  session: 0x10ca697b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,905 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca697b0)   										 - 2026-12-15 07:23:48,905 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca697b0)   										 - 2026-12-15 07:23:48,906 - logic_logger - INFO
..Order[33] {AfterFlush Event} id: 33, notes: test O1, customer_id: 32, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000  row: 0x10ca99650  session: 0x10ca697b0  ins_upd_dlt: dlt, initial: dlt - 2026-12-15 07:23:48,906 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Shipped Order leaves the balance ✅ (0.01 s)
&emsp;  Scenario: Shipped Order leaves the balance  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    And Order "O1" is created for "Ann" with 2 Gadget  
&emsp;&emsp;    When Order "O1" is shipped  
&emsp;&emsp;    Then Customer "Ann" balance is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Shipped Order leaves the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Shipped Order leaves the balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ca6a690) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,912 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca0d3d0  session: 0x10ca6a690  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,912 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca0d3d0  session: 0x10ca6a690  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,912 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca6a690)   										 - 2026-12-15 07:23:48,913 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca6a690)   										 - 2026-12-15 07:23:48,913 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: test O1, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca0d3d0  session: 0x10ca6a690  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,913 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca6aad0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,916 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 35, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca9b550  session: 0x10ca6aad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,916 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 35, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca9b550  session: 0x10ca6aad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,917 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 35, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca9b550  session: 0x10ca6aad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,917 - logic_logger - INFO
....Order[35] {Update - Adjusting order: amount_total} id: 35, notes: test O1, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10cae9150  session: 0x10ca6aad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,917 - logic_logger - INFO
......Customer[33] {Update - Adjusting customer: balance} id: 33, name: Ann 1797348228909, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cae9ad0  session: 0x10ca6aad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,917 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca6aad0)   										 - 2026-12-15 07:23:48,917 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca6aad0)   										 - 2026-12-15 07:23:48,918 - logic_logger - INFO
....Order[35] {AfterFlush Event} id: 35, notes: test O1, customer_id: 33, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10cae9150  session: 0x10ca6aad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,918 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c9779b0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,920 - logic_logger - INFO
..Order[35] {Update - client} id: 35, notes: test O1, customer_id: 33, CreatedOn: None, date_shipped:  [None-->] 2026-11-22 00:00:00, amount_total: 300.0000000000  row: 0x10ca9ab50  session: 0x10c9779b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,920 - logic_logger - INFO
....Customer[33] {Update - Adjusting customer: balance} id: 33, name: Ann 1797348228909, balance:  [300.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca9a1d0  session: 0x10c9779b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,920 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c9779b0)   										 - 2026-12-15 07:23:48,920 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c9779b0)   										 - 2026-12-15 07:23:48,921 - logic_logger - INFO
..Order[35] {AfterFlush Event} id: 35, notes: test O1, customer_id: 33, CreatedOn: None, date_shipped:  [None-->] 2026-11-22 00:00:00, amount_total: 300.0000000000  row: 0x10ca9ab50  session: 0x10c9779b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,921 - logic_logger - INFO
..Order[35] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 35, notes: test O1, customer_id: 33, CreatedOn: None, date_shipped:  [None-->] 2026-11-22 00:00:00, amount_total: 300.0000000000  row: 0x10ca9ab50  session: 0x10c9779b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,921 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Unshipped Order re-enters the balance ✅ (0.02 s)
&emsp;  Scenario: Unshipped Order re-enters the balance  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    And Order "O1" is created for "Ann" with 2 Gadget  
&emsp;&emsp;    And Order "O1" is shipped  
&emsp;&emsp;    When Order "O1" is unshipped  
&emsp;&emsp;    Then Customer "Ann" balance is 300  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Unshipped Order re-enters the balance
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Unshipped Order re-enters the balance (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c9778a0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,927 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca3d9d0  session: 0x10c9778a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,928 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3d9d0  session: 0x10c9778a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,928 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c9778a0)   										 - 2026-12-15 07:23:48,928 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c9778a0)   										 - 2026-12-15 07:23:48,928 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: test O1, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3d9d0  session: 0x10c9778a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,928 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c977df0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,931 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 36, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca3dc50  session: 0x10c977df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,931 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 36, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca3dc50  session: 0x10c977df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,932 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 36, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca3dc50  session: 0x10c977df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,932 - logic_logger - INFO
....Order[36] {Update - Adjusting order: amount_total} id: 36, notes: test O1, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca999d0  session: 0x10c977df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,932 - logic_logger - INFO
......Customer[34] {Update - Adjusting customer: balance} id: 34, name: Ann 1797348228924, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca9add0  session: 0x10c977df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,932 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c977df0)   										 - 2026-12-15 07:23:48,932 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c977df0)   										 - 2026-12-15 07:23:48,932 - logic_logger - INFO
....Order[36] {AfterFlush Event} id: 36, notes: test O1, customer_id: 34, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca999d0  session: 0x10c977df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,933 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca698c0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,935 - logic_logger - INFO
..Order[36] {Update - client} id: 36, notes: test O1, customer_id: 34, CreatedOn: None, date_shipped:  [None-->] 2026-11-22 00:00:00, amount_total: 300.0000000000  row: 0x10ca9a850  session: 0x10ca698c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,935 - logic_logger - INFO
....Customer[34] {Update - Adjusting customer: balance} id: 34, name: Ann 1797348228924, balance:  [300.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca9b8d0  session: 0x10ca698c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,935 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca698c0)   										 - 2026-12-15 07:23:48,935 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca698c0)   										 - 2026-12-15 07:23:48,935 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: test O1, customer_id: 34, CreatedOn: None, date_shipped:  [None-->] 2026-11-22 00:00:00, amount_total: 300.0000000000  row: 0x10ca9a850  session: 0x10ca698c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,936 - logic_logger - INFO
..Order[36] {Sending Order to Kafka topic 'order_shipping' [Note: **Kafka not enabled** ]} id: 36, notes: test O1, customer_id: 34, CreatedOn: None, date_shipped:  [None-->] 2026-11-22 00:00:00, amount_total: 300.0000000000  row: 0x10ca9a850  session: 0x10ca698c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,936 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca6a470) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,938 - logic_logger - INFO
..Order[36] {Update - client} id: 36, notes: test O1, customer_id: 34, CreatedOn: None, date_shipped:  [2026-11-22-->] None, amount_total: 300.0000000000  row: 0x10ca98f50  session: 0x10ca6a470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,938 - logic_logger - INFO
....Customer[34] {Update - Adjusting customer: balance} id: 34, name: Ann 1797348228924, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca98050  session: 0x10ca6a470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,938 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca6a470)   										 - 2026-12-15 07:23:48,938 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca6a470)   										 - 2026-12-15 07:23:48,938 - logic_logger - INFO
..Order[36] {AfterFlush Event} id: 36, notes: test O1, customer_id: 34, CreatedOn: None, date_shipped:  [2026-11-22-->] None, amount_total: 300.0000000000  row: 0x10ca98f50  session: 0x10ca6a470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,938 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order within the credit limit is accepted ✅ (0.01 s)
&emsp;  Scenario: Order within the credit limit is accepted  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    When Order "O1" is created for "Ann" with 3 Gadget  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And Customer "Ann" balance is 450  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order within the credit limit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order within the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ca69370) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,945 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca3efd0  session: 0x10ca69370  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,945 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3efd0  session: 0x10ca69370  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,945 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca69370)   										 - 2026-12-15 07:23:48,945 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca69370)   										 - 2026-12-15 07:23:48,946 - logic_logger - INFO
..Order[37] {AfterFlush Event} id: 37, notes: test O1, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3efd0  session: 0x10ca69370  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,946 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca69040) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,949 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 37, product_id: 1, quantity: 3, amount: None, unit_price: None  row: 0x10ca3fe50  session: 0x10ca69040  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,949 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 37, product_id: 1, quantity: 3, amount: None, unit_price: 150.0000000000  row: 0x10ca3fe50  session: 0x10ca69040  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,949 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 37, product_id: 1, quantity: 3, amount: 450.0000000000, unit_price: 150.0000000000  row: 0x10ca3fe50  session: 0x10ca69040  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,949 - logic_logger - INFO
....Order[37] {Update - Adjusting order: amount_total} id: 37, notes: test O1, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 450.0000000000  row: 0x10ca99050  session: 0x10ca69040  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,949 - logic_logger - INFO
......Customer[35] {Update - Adjusting customer: balance} id: 35, name: Ann 1797348228942, balance:  [0E-10-->] 450.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca98250  session: 0x10ca69040  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,950 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca69040)   										 - 2026-12-15 07:23:48,950 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca69040)   										 - 2026-12-15 07:23:48,950 - logic_logger - INFO
....Order[37] {AfterFlush Event} id: 37, notes: test O1, customer_id: 35, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 450.0000000000  row: 0x10ca99050  session: 0x10ca69040  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,950 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order exactly at the credit limit is accepted ✅ (0.01 s)
&emsp;  Scenario: Order exactly at the credit limit is accepted  
&emsp;&emsp;    Given Customer "Ann" with credit limit 300  
&emsp;&emsp;    When Order "O1" is created for "Ann" with 2 Gadget  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And Customer "Ann" balance is 300  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order exactly at the credit limit is accepted
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order exactly at the credit limit is accepted (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ca6a580) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,957 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca3f2d0  session: 0x10ca6a580  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,957 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3f2d0  session: 0x10ca6a580  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,957 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca6a580)   										 - 2026-12-15 07:23:48,957 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca6a580)   										 - 2026-12-15 07:23:48,958 - logic_logger - INFO
..Order[38] {AfterFlush Event} id: 38, notes: test O1, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3f2d0  session: 0x10ca6a580  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,958 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca68270) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,961 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 38, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10c9dedd0  session: 0x10ca68270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,961 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 38, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10c9dedd0  session: 0x10ca68270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,961 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 38, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10c9dedd0  session: 0x10ca68270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,961 - logic_logger - INFO
....Order[38] {Update - Adjusting order: amount_total} id: 38, notes: test O1, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca98850  session: 0x10ca68270  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,961 - logic_logger - INFO
......Customer[36] {Update - Adjusting customer: balance} id: 36, name: Ann 1797348228954, balance:  [0E-10-->] 300.0000000000, credit_limit: 300.0000000000, email: None, email_opt_out: None  row: 0x10cae88d0  session: 0x10ca68270  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,962 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca68270)   										 - 2026-12-15 07:23:48,962 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca68270)   										 - 2026-12-15 07:23:48,962 - logic_logger - INFO
....Order[38] {AfterFlush Event} id: 38, notes: test O1, customer_id: 36, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10ca98850  session: 0x10ca68270  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,962 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order over the credit limit is rejected ✅ (0.01 s)
&emsp;  Scenario: Order over the credit limit is rejected  
&emsp;&emsp;    Given Customer "Ann" with credit limit 200  
&emsp;&emsp;    When Order "O1" is created for "Ann" with 2 Gadget  
&emsp;&emsp;    Then the transaction is rejected with "exceeds credit limit"  
&emsp;&emsp;    And Customer "Ann" balance is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order over the credit limit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
    2. Constraint Customer.credit_limit_check  
  Order  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.unit_price as Copy(product.unit_price)  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Order over the credit limit is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ca6a360) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,969 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10ca3ddd0  session: 0x10ca6a360  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,969 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3ddd0  session: 0x10ca6a360  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,969 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca6a360)   										 - 2026-12-15 07:23:48,969 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca6a360)   										 - 2026-12-15 07:23:48,969 - logic_logger - INFO
..Order[39] {AfterFlush Event} id: 39, notes: test O1, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10ca3ddd0  session: 0x10ca6a360  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,969 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca69f20) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,973 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 39, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10ca9b750  session: 0x10ca69f20  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,973 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 39, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10ca9b750  session: 0x10ca69f20  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,973 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 39, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10ca9b750  session: 0x10ca69f20  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,973 - logic_logger - INFO
....Order[39] {Update - Adjusting order: amount_total} id: 39, notes: test O1, customer_id: 37, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10cae86d0  session: 0x10ca69f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,973 - logic_logger - INFO
......Customer[37] {Update - Adjusting customer: balance} id: 37, name: Ann 1797348228966, balance:  [0E-10-->] 300.0000000000, credit_limit: 200.0000000000, email: None, email_opt_out: None  row: 0x10cae81d0  session: 0x10ca69f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,973 - logic_logger - INFO
......Customer[37] {Constraint Failure (Customer.credit_limit_check): Customer balance (300.0000000000) exceeds credit limit (200.0000000000)} id: 37, name: Ann 1797348228966, balance:  [0E-10-->] 300.0000000000, credit_limit: 200.0000000000, email: None, email_opt_out: None  row: 0x10cae81d0  session: 0x10ca69f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,973 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Move Order Check Credit  

&nbsp;
&nbsp;

#### Scenario: Moving an Order adjusts both balances ✅ (0.02 s)
&emsp;  Scenario: Moving an Order adjusts both balances  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    And Customer "Bob" with credit limit 1000  
&emsp;&emsp;    And Order "O1" is created for "Ann" with 2 Gadget  
&emsp;&emsp;    When Order "O1" is moved to Customer "Bob"  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And Customer "Ann" balance is 0  
&emsp;&emsp;    And Customer "Bob" balance is 300  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an Order adjusts both balances
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
  Order  
    2. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    3. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    4. Derive Item.unit_price as Copy(product.unit_price)  
    5. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Moving an Order adjusts both balances (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10ca6b460) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,984 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10cae9550  session: 0x10ca6b460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,984 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10cae9550  session: 0x10ca6b460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,984 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca6b460)   										 - 2026-12-15 07:23:48,985 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca6b460)   										 - 2026-12-15 07:23:48,985 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: test O1, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10cae9550  session: 0x10ca6b460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,985 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca6b8a0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,988 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 40, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cae8dd0  session: 0x10ca6b8a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,988 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 40, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cae8dd0  session: 0x10ca6b8a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,989 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 40, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cae8dd0  session: 0x10ca6b8a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:48,989 - logic_logger - INFO
....Order[40] {Update - Adjusting order: amount_total} id: 40, notes: test O1, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10cc184d0  session: 0x10ca6b8a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,989 - logic_logger - INFO
......Customer[38] {Update - Adjusting customer: balance} id: 38, name: Ann 1797348228979, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cc18cd0  session: 0x10ca6b8a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,989 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca6b8a0)   										 - 2026-12-15 07:23:48,989 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca6b8a0)   										 - 2026-12-15 07:23:48,990 - logic_logger - INFO
....Order[40] {AfterFlush Event} id: 40, notes: test O1, customer_id: 38, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10cc184d0  session: 0x10ca6b8a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,990 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca6bac0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:48,992 - logic_logger - INFO
..Order[40] {Update - client} id: 40, notes: test O1, customer_id:  [38-->] 39, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000  row: 0x10cc187d0  session: 0x10ca6bac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,992 - logic_logger - INFO
....Customer[39] {Update - Adjusting customer: balance, balance} id: 39, name: Bob 1797348228981, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cc19050  session: 0x10ca6bac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,992 - logic_logger - INFO
....Customer[38] {Update - Adjusting Old customer} id: 38, name: Ann 1797348228979, balance:  [300.0000000000-->] 0E-10, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10cc19250  session: 0x10ca6bac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,992 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10ca6bac0)   										 - 2026-12-15 07:23:48,992 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10ca6bac0)   										 - 2026-12-15 07:23:48,993 - logic_logger - INFO
..Order[40] {AfterFlush Event} id: 40, notes: test O1, customer_id:  [38-->] 39, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000  row: 0x10cc187d0  session: 0x10ca6bac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:48,993 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an Order over the new Customer's limit is rejected ✅ (0.02 s)
&emsp;  Scenario: Moving an Order over the new Customer's limit is rejected  
&emsp;&emsp;    Given Customer "Ann" with credit limit 1000  
&emsp;&emsp;    And Customer "Bob" with credit limit 200  
&emsp;&emsp;    And Order "O1" is created for "Ann" with 2 Gadget  
&emsp;&emsp;    When Order "O1" is moved to Customer "Bob"  
&emsp;&emsp;    Then the transaction is rejected with "exceeds credit limit"  
&emsp;&emsp;    And Customer "Ann" balance is 300  
&emsp;&emsp;    And Customer "Bob" balance is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an Order over the new Customer's limit is rejected
```
  Customer  
    1. Derive Customer.balance as Sum(Order.amount_total Where Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None))  
    2. Constraint Customer.credit_limit_check  
  Order  
    3. RowEvent Order.send_row_to_kafka() name: shipping_publish  
    4. Derive Order.amount_total as Sum(Item.amount Where  - None)  
  Item  
    5. Derive Item.unit_price as Copy(product.unit_price)  
    6. Derive Item.amount as Formula (1): Rule.formula(derive=models.Item.amount, as_expres [...]  
```
**Logic Log** in Scenario: Moving an Order over the new Customer's limit is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10c9779b0) (sqlalchemy before_flush)			 - 2026-12-15 07:23:49,004 - logic_logger - INFO
..Order[None] {Insert - client} id: None, notes: test O1, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: None  row: 0x10cc07750  session: 0x10c9779b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:49,004 - logic_logger - INFO
..Order[None] {server aggregate_defaults: amount_total } id: None, notes: test O1, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10cc07750  session: 0x10c9779b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:49,004 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c9779b0)   										 - 2026-12-15 07:23:49,004 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c9779b0)   										 - 2026-12-15 07:23:49,004 - logic_logger - INFO
..Order[41] {AfterFlush Event} id: 41, notes: test O1, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total: 0  row: 0x10cc07750  session: 0x10c9779b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:49,004 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10c977460) (sqlalchemy before_flush)			 - 2026-12-15 07:23:49,007 - logic_logger - INFO
..Item[None] {Insert - client} id: None, order_id: 41, product_id: 1, quantity: 2, amount: None, unit_price: None  row: 0x10cc07cd0  session: 0x10c977460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:49,008 - logic_logger - INFO
..Item[None] {copy_rules for role: product - unit_price} id: None, order_id: 41, product_id: 1, quantity: 2, amount: None, unit_price: 150.0000000000  row: 0x10cc07cd0  session: 0x10c977460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:49,008 - logic_logger - INFO
..Item[None] {Formula amount} id: None, order_id: 41, product_id: 1, quantity: 2, amount: 300.0000000000, unit_price: 150.0000000000  row: 0x10cc07cd0  session: 0x10c977460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:23:49,008 - logic_logger - INFO
....Order[41] {Update - Adjusting order: amount_total} id: 41, notes: test O1, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10cae99d0  session: 0x10c977460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:49,008 - logic_logger - INFO
......Customer[40] {Update - Adjusting customer: balance} id: 40, name: Ann 1797348228998, balance:  [0E-10-->] 300.0000000000, credit_limit: 1000.0000000000, email: None, email_opt_out: None  row: 0x10ca3fed0  session: 0x10c977460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:49,008 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10c977460)   										 - 2026-12-15 07:23:49,008 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10c977460)   										 - 2026-12-15 07:23:49,009 - logic_logger - INFO
....Order[41] {AfterFlush Event} id: 41, notes: test O1, customer_id: 40, CreatedOn: None, date_shipped: None, amount_total:  [0E-10-->] 300.0000000000  row: 0x10cae99d0  session: 0x10c977460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:49,009 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10ca6b460) (sqlalchemy before_flush)			 - 2026-12-15 07:23:49,011 - logic_logger - INFO
..Order[41] {Update - client} id: 41, notes: test O1, customer_id:  [40-->] 41, CreatedOn: None, date_shipped: None, amount_total: 300.0000000000  row: 0x10ca3dd50  session: 0x10ca6b460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:49,011 - logic_logger - INFO
....Customer[41] {Update - Adjusting customer: balance, balance} id: 41, name: Bob 1797348229000, balance:  [0E-10-->] 300.0000000000, credit_limit: 200.0000000000, email: None, email_opt_out: None  row: 0x10ca9a4d0  session: 0x10ca6b460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:49,012 - logic_logger - INFO
....Customer[41] {Constraint Failure (Customer.credit_limit_check): Customer balance (300.0000000000) exceeds credit limit (200.0000000000)} id: 41, name: Bob 1797348229000, balance:  [0E-10-->] 300.0000000000, credit_limit: 200.0000000000, email: None, email_opt_out: None  row: 0x10ca9a4d0  session: 0x10ca6b460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:23:49,012 - logic_logger - INFO

```
</details>

&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/samples/basic_demo_rule_reuse/test/api_logic_server_behave/behave_run.py completed at December 15, 2026 07:23:49  
Behave run time: 0.339 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | December 15, 2026 09:44 |
| Generator | `requirements_traceability_report.py` 2.41 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 41a5610aa4f5) |
| Tests last ran | December 15, 2026 07:23 |
| Project | basic_demo_rule_reuse |
| Source commit | d0273b60 (uncommitted changes) |
| Project created | November 22, 2026 08:49:56 |
| Requirement files read | `docs/requirements/app_integration/requirements.md` (sha256 1c1f2680)<br>`docs/requirements/basic_demo_rule_reuse/requirements.md` (sha256 76bcf59f)<br>`docs/requirements/check_credit/requirements.md` (sha256 1fe2fc99)<br>`docs/requirements/move_order_check_credit/requirements.md` (sha256 4d29c76e) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

