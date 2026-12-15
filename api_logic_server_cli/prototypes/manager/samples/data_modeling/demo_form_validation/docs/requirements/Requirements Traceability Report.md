# Requirements Traceability Report (RTR)

*Unlike most requirements documents, this one is derived from the running system, so it cannot drift from what the system does. That is possible because the logic is rules, not code: declarations you can read, enforced on every update. Each requirement is shown with the rules that implement it and the tests that prove it.*

<blockquote>

**About this system** _(from [readme.md](../../readme.md))_

<div style="float: right; width: 400px; margin: 0 0 0.5em 1.5em;" markdown>

[![The requirements, and the running system: Submit reports every error at once](https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/images/form_validation/submit-every-error.jpg)](https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/images/form_validation/submit-every-error.jpg)

</div>

**What it is:** a Declaration form with Lines and Parties, built the way legacy form systems work: a field left blank keeps its stored value, required fields (some only under a condition) are checked on Submit, every error is reported at once, changes are audited, and a Declaration can be copied with its Lines and Parties.

**How it's created:** you paste one line into your AI assistant: `Create demo_form_validation from samples/prompts/demo_form_validation.prompt`. The delivered project is `samples/data_modeling/demo_form_validation`.

<div style="clear: both;"></div>

</blockquote>

&nbsp;


**Project:** demo_form_validation &nbsp;|&nbsp; **Generated:** December 15, 2026 09:44 &nbsp;|&nbsp; **Rules:** 13 &nbsp;|&nbsp; **Test scenarios:** 12 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.41

**Last test run:** December 14, 2026 08:15, took 0.20 s (25h 28m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 5 requirements implemented; all tested; all 12 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 12 passed, 0 failed (December 14, 2026 08:15, 25h 28m ago); took 0.20 s |
| Rules | 13 (10 declarative, 3 Python events) |
| Rule coverage | 12 of 13 rules ran in tests; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **2 to review** 🔴, 9 FYI 🟡: the assumptions the AI made beyond the requirements ([ad-libs.md](ad-libs.md)) |
| Security | not enabled; 10 roles, 0 row-level grants |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._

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
| Requirements | 5 |
| Implemented (at least one file) | 5 of 5 |
| Tested (at least one scenario) | 5 of 5 |
| Use cases | 1: Declaration |
| Implementation not traced to a requirement | `security/declare_security.py` |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 12 passed, 0 failed; took 0.20 s |
| Scenarios with a logic log | 12 of 12 |
| Rules seen in at least one scenario's log | 12 of 13 (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

_Test results are as current as the last run (see the header). A gap is any requirement with no implementation or no test._

<details markdown>
<summary>How to read this table</summary>

Test results are read from `logs/behave.log`, so they are only as current as that run. Not recorded here: which version of a requirement the code was built against, and which clause of a requirement a given rule serves.

</details>



&nbsp;

### Traceability matrix

This is the requirements traceability matrix (RTM) that auditors expect: each requirement, what implements it, and the tests that cover it. The sections that follow go further, with the logs that show the rules ran.


<details markdown>
<summary>Show the matrix: 5 requirements, the files that implement them, and their tests</summary>

| Use case | Requirement | Implemented by | Rules | Tests |
|---|---|---|---|---|
| Declaration | Audit | [logic/logic_discovery/declaration/audit.py](../../logic/logic_discovery/declaration/audit.py) | 1 | ✅ 2 scenarios: 2 passed |
| Declaration | Copy A Declaration | [logic/logic_discovery/declaration/copy_a_declaration.py](../../logic/logic_discovery/declaration/copy_a_declaration.py) | 1 | ✅ 1 scenario: 1 passed |
| Declaration | Save The Form | [logic/logic_discovery/declaration/save_the_form.py](../../logic/logic_discovery/declaration/save_the_form.py) | 1 | ✅ 2 scenarios: 2 passed |
| Declaration | Submit | [logic/logic_discovery/declaration/submit.py](../../logic/logic_discovery/declaration/submit.py) | 6 | ✅ 5 scenarios: 5 passed |
| Declaration | Totals | [logic/logic_discovery/declaration/totals.py](../../logic/logic_discovery/declaration/totals.py) | 3 | ✅ 2 scenarios: 2 passed |

</details>



&nbsp;

### Rule coverage by tests

**12 of 13 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `Declaration.commit_row_event → audit_declaration()` | Audit | 12: Changing the declared value is audited; Changing other fields is not audited; A copy has the lines and parties of its source, and starts as a Draft; +9 more |
| `Declaration.row_event → copy_declaration() [when is_inserted() and copied_from_id is not None]` | Copy A Declaration | 1: A copy has the lines and parties of its source, and starts as a Draft |
| `Declaration: keep old if empty: entry_location, remarks (0 is empty: declared_value)` | Save The Form | 12: Changing the declared value is audited; Changing other fields is not audited; A copy has the lines and parties of its source, and starts as a Draft; +9 more |
| `Declaration: required entry_location, declared_value [when status == 'Submitted']` | Submit | 1: Submit reports every missing field at once |
| `Declaration: line_count > 0` | Submit | 1: Submit reports every missing field at once |
| `Party: required name, city, country` | Submit | 2: A party reports every missing field at once; An importer needs a fax or an email |
| `Party: required state, postal_code [when country in ('US', 'CA')]` | Submit | 2: A party reports every missing field at once; An importer needs a fax or an email |
| `Party: required any of fax or email [when role == 'Importer']` | Submit | 2: A party reports every missing field at once; An importer needs a fax or an email |
| `Party: email is None or '@' in email` | Submit | 2: A party reports every missing field at once; An importer needs a fax or an email |
| `DeclarationLine.amount = (quantity or 0) * (unit_price or 0)` | Totals | 4: A copy has the lines and parties of its source, and starts as a Draft; A complete declaration is submitted; Line amounts roll up to the declaration; +1 more |
| `Declaration.amount_total = sum(DeclarationLine.amount)` | Totals | 4: A copy has the lines and parties of its source, and starts as a Draft; A complete declaration is submitted; Line amounts roll up to the declaration; +1 more |
| `Declaration.line_count = count(DeclarationLine)` | Totals | 4: A copy has the lines and parties of its source, and starts as a Draft; A complete declaration is submitted; Line amounts roll up to the declaration; +1 more |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |

</details>


_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**13 rules implement these requirements** (10 declarative, 3 Python events).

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
python system/ApiLogicServer-Internal-Dev/logic_diagram_gv.py samples/data_modeling/demo_form_validation --each
```

Each diagram is saved under `docs/requirements/<name>/logic_diagrams/`. Then regenerate this report (`python requirements_traceability_report.py run`, from `test/api_logic_server_behave`).

</details>

&nbsp;


#### Audit

Use case: Declaration

Tests: ✅ 2 scenarios: 2 passed

```
Process: Declaration

Audit
    1. When a Declaration's status or declared value changes,
       record an audit row with the old and new values, and when.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Declaration.commit_row_event → audit_declaration()` | commit_row_event | event (Python) | Declaration commit event: an audit row for each update that changes status or declared_value. | [audit.py](../../logic/logic_discovery/declaration/audit.py) |

#### Copy A Declaration

Use case: Declaration

Tests: ✅ 1 scenario: 1 passed

```
Process: Declaration

Copy a Declaration
    1. A Declaration can be created as a copy of another:
       its Lines and Parties are copied, and it starts as a Draft.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Declaration.row_event → copy_declaration() [when is_inserted() and copied_from_id is not None]` | row_event | event (Python) | Declaration event: when copied_from_id is set on insert, copy that Declaration's Lines and Parties. | [copy_a_declaration.py](../../logic/logic_discovery/declaration/copy_a_declaration.py) |

#### Save The Form

Use case: Declaration

Tests: ✅ 2 scenarios: 2 passed

```
Process: Declaration

Save the Form
    1. The form saves every field, blanks included. When a Declaration is saved,
       a blank entry location or remarks keeps the stored value,
       and so does a declared value of zero.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Declaration: keep old if empty: entry_location, remarks (0 is empty: declared_value)` | keep_old_if_empty | declarative (extension) |  | [save_the_form.py](../../logic/logic_discovery/declaration/save_the_form.py) |

#### Submit

Use case: Declaration

Tests: ✅ 5 scenarios: 5 passed

```
Process: Declaration

Submit
    1. A Declaration can be Submitted only with an entry location
       and a declared value, and at least one Line.
    2. Every Party needs a name, city and country;
       a state and postal code when the country is US or CA;
       and an Importer needs a fax or an email.
    3. An email, if entered, must contain @.
    4. Show the user every error at once, not one at a time.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Declaration: required entry_location, declared_value [when status == 'Submitted']` | required | declarative | Error names every empty column | [submit.py](../../logic/logic_discovery/declaration/submit.py) |
| `Declaration: line_count > 0` | constraint | declarative | Error: Declaration {row.id}: at least one Line is required to Submit | [submit.py](../../logic/logic_discovery/declaration/submit.py) |
| `Party: required name, city, country` | required | declarative | Error names every empty column | [submit.py](../../logic/logic_discovery/declaration/submit.py) |
| `Party: required state, postal_code [when country in ('US', 'CA')]` | required | declarative | Error names every empty column | [submit.py](../../logic/logic_discovery/declaration/submit.py) |
| `Party: required any of fax or email [when role == 'Importer']` | required | declarative | Error names every empty column | [submit.py](../../logic/logic_discovery/declaration/submit.py) |
| `Party: email is None or '@' in email` | constraint | declarative | Error: Party {row.name}: email {row.email} is not valid | [submit.py](../../logic/logic_discovery/declaration/submit.py) |

#### Totals

Use case: Declaration

Tests: ✅ 2 scenarios: 2 passed

```
Process: Declaration

Totals
    1. The Line amount is the quantity * unit price.
    2. The Declaration's amount total is the sum of its Line amounts,
       and its line count is the count of its Lines.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `DeclarationLine.amount = (quantity or 0) * (unit_price or 0)` | formula | declarative |  | [totals.py](../../logic/logic_discovery/declaration/totals.py) |
| `Declaration.amount_total = sum(DeclarationLine.amount)` | sum | declarative |  | [totals.py](../../logic/logic_discovery/declaration/totals.py) |
| `Declaration.line_count = count(DeclarationLine)` | count | declarative |  | [totals.py](../../logic/logic_discovery/declaration/totals.py) |


&nbsp;
&nbsp;

## Data Model

The tables the rules run over. Derived columns (in italics) are computed by rules — no code writes them. Tinted groups are the subtypes.

![db diagram](db_diagram.generated.svg)

_Generated from `docs/db.dbml` (parents above children; shaded rows are derived by rules). To use your own layout, save it as `docs/db_diagram.png`._



&nbsp;

### Derived columns


<details markdown>
<summary>Show the 3 derived columns and their rules</summary>

| Table | Column | Rule | Definition |
|---|---|---|---|
| DeclarationLine | amount | formula | `DeclarationLine.amount = (quantity or 0) * (unit_price or 0)` |
| Declaration | amount_total | sum | `Declaration.amount_total = sum(DeclarationLine.amount)` |
| Declaration | line_count | count | `Declaration.line_count = count(DeclarationLine)` |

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

No Kafka topics or custom API endpoints found.


&nbsp;
&nbsp;

## Tests and Results

**✅ 12 scenarios: 12 passed, 0 failed; took 0.20 s** (from the last run, `logs/behave.log`).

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
- Audit
- Copy A Declaration
- Save The Form
- Submit
- Totals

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

### Feature: Audit  

&nbsp;
&nbsp;

#### Scenario: Changing the declared value is audited ✅ (0.02 s)
&emsp;  Scenario: Changing the declared value is audited  
&emsp;&emsp;    Given a new declaration at "YVR" with remarks "none" and declared value 100  
&emsp;&emsp;    When the form is saved with entry location "YVR", remarks "none" and declared value 250  
&emsp;&emsp;    Then the declaration has 1 audit row  
&emsp;&emsp;    And the last audit row has old_declared_value 100 and declared_value 250  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing the declared value is audited
```
  Declaration  
    1. RowEvent Declaration.keep_old_if_empty() name: keep_stored_values  
    2. RowEvent Declaration.audit_declaration()  
```
**Logic Log** in Scenario: Changing the declared value is audited (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10d9a7250) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,051 - logic_logger - INFO
..Declaration[None] {Insert - client} id: None, status: None, entry_location: YVR, remarks: none, declared_value: 100, amount_total: None, line_count: None, copied_from_id: None, created_on: None  row: 0x10db59ef0  session: 0x10d9a7250  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,051 - logic_logger - INFO
..Declaration[None] {server_defaults: status amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db59ef0  session: 0x10d9a7250  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,051 - logic_logger - INFO
..Declaration[None] {server aggregate_defaults: amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db59ef0  session: 0x10d9a7250  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,051 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10d9a7250)   										 - 2026-12-14 08:15:50,051 - logic_logger - INFO
..Declaration[None] {Commit Event} id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db59ef0  session: 0x10d9a7250  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,051 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10d9a7250)   										 - 2026-12-14 08:15:50,052 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10d9a60d0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,055 - logic_logger - INFO
..Declaration[56] {Update - client} id: 56, status: Draft, entry_location: YVR, remarks: none, declared_value:  [100.00-->] 250, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db94690  session: 0x10d9a60d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,056 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10d9a60d0)   										 - 2026-12-14 08:15:50,056 - logic_logger - INFO
..Declaration[56] {Commit Event} id: 56, status: Draft, entry_location: YVR, remarks: none, declared_value:  [100.00-->] 250, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db94690  session: 0x10d9a60d0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,056 - logic_logger - INFO
....DeclarationAudit[None] {Insert - audit 56} id: None, declaration_id: None, status: Draft, declared_value: 250, old_status: Draft, old_declared_value: 100.00, changed_on: 2026-12-14T08:15:50  row: 0x10db600e0  session: 0x10d9a60d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,056 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10d9a60d0)   										 - 2026-12-14 08:15:50,057 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing other fields is not audited ✅ (0.01 s)
&emsp;  Scenario: Changing other fields is not audited  
&emsp;&emsp;    Given a new declaration at "YVR" with remarks "none" and declared value 100  
&emsp;&emsp;    When the form is saved with entry location "YYZ", remarks "changed" and declared value 100  
&emsp;&emsp;    Then the declaration has 0 audit rows  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing other fields is not audited
```
  Declaration  
    1. RowEvent Declaration.keep_old_if_empty() name: keep_stored_values  
    2. RowEvent Declaration.audit_declaration()  
```
**Logic Log** in Scenario: Changing other fields is not audited (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10d9d5fd0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,066 - logic_logger - INFO
..Declaration[None] {Insert - client} id: None, status: None, entry_location: YVR, remarks: none, declared_value: 100, amount_total: None, line_count: None, copied_from_id: None, created_on: None  row: 0x10db5a2b0  session: 0x10d9d5fd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,066 - logic_logger - INFO
..Declaration[None] {server_defaults: status amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db5a2b0  session: 0x10d9d5fd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,066 - logic_logger - INFO
..Declaration[None] {server aggregate_defaults: amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db5a2b0  session: 0x10d9d5fd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,066 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10d9d5fd0)   										 - 2026-12-14 08:15:50,066 - logic_logger - INFO
..Declaration[None] {Commit Event} id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db5a2b0  session: 0x10d9d5fd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,066 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10d9d5fd0)   										 - 2026-12-14 08:15:50,066 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf3130) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,069 - logic_logger - INFO
..Declaration[57] {Update - client} id: 57, status: Draft, entry_location:  [YVR-->] YYZ, remarks:  [none-->] changed, declared_value: 100, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db96c10  session: 0x10daf3130  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,069 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3130)   										 - 2026-12-14 08:15:50,069 - logic_logger - INFO
..Declaration[57] {Commit Event} id: 57, status: Draft, entry_location:  [YVR-->] YYZ, remarks:  [none-->] changed, declared_value: 100, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db96c10  session: 0x10daf3130  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,069 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3130)   										 - 2026-12-14 08:15:50,069 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Copy a Declaration  

&nbsp;
&nbsp;

#### Scenario: A copy has the lines and parties of its source, and starts as a Draft ✅ (0.03 s)
&emsp;  Scenario: A copy has the lines and parties of its source, and starts as a Draft  
&emsp;&emsp;    Given a new declaration at "YVR" with remarks "none" and declared value 100  
&emsp;&emsp;    And the declaration has a line of 3 at 10  
&emsp;&emsp;    And the declaration has a line of 2 at 25  
&emsp;&emsp;    And the declaration has a Vendor party "Acme" in "Lyon", "FR"  
&emsp;&emsp;    And the declaration is submitted  
&emsp;&emsp;    When a declaration is created as a copy of it  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the copy status is "Draft"  
&emsp;&emsp;    And the copy amount_total is 80  
&emsp;&emsp;    And the copy line_count is 2  
&emsp;&emsp;    And the copy has 1 party  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A copy has the lines and parties of its source, and starts as a Draft
```
  Declaration  
    1. RowEvent Declaration.keep_old_if_empty() name: keep_stored_values  
    2. RowEvent Declaration.audit_declaration()  
    3. Derive Declaration.line_count as Count(DeclarationLine Where  - None)  
    4. Derive Declaration.amount_total as Sum(DeclarationLine.amount Where  - None)  
    5. RowEvent Declaration.copy_declaration()  
  DeclarationLine  
    6. Derive DeclarationLine.amount as Formula (1): as_expression=lambda row: (row.quantity or 0) * ( [...]  
```
**Logic Log** in Scenario: A copy has the lines and parties of its source, and starts as a Draft (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10daf29c0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,074 - logic_logger - INFO
..Declaration[None] {Insert - client} id: None, status: None, entry_location: YVR, remarks: none, declared_value: 100, amount_total: None, line_count: None, copied_from_id: None, created_on: None  row: 0x10db96cb0  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,074 - logic_logger - INFO
..Declaration[None] {server_defaults: status amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db96cb0  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,074 - logic_logger - INFO
..Declaration[None] {server aggregate_defaults: amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db96cb0  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,075 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf29c0)   										 - 2026-12-14 08:15:50,075 - logic_logger - INFO
..Declaration[None] {Commit Event} id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db96cb0  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,075 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf29c0)   										 - 2026-12-14 08:15:50,075 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf3bd0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,077 - logic_logger - INFO
..DeclarationLine[None] {Insert - client} id: None, declaration_id: 58, description: part, quantity: 3, unit_price: 10, amount: None  row: 0x10db53f50  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,077 - logic_logger - INFO
..DeclarationLine[None] {server_defaults: amount } id: None, declaration_id: 58, description: part, quantity: 3, unit_price: 10, amount: 0  row: 0x10db53f50  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,077 - logic_logger - INFO
..DeclarationLine[None] {Formula amount} id: None, declaration_id: 58, description: part, quantity: 3, unit_price: 10, amount: 30  row: 0x10db53f50  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,078 - logic_logger - INFO
....Declaration[58] {Update - Adjusting declaration: amount_total, line_count} id: 58, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [0.00-->] 30.00, line_count:  [0-->] 1, copied_from_id: None, created_on: None  row: 0x10db97bb0  session: 0x10daf3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,078 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3bd0)   										 - 2026-12-14 08:15:50,078 - logic_logger - INFO
....Declaration[58] {Commit Event} id: 58, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [0.00-->] 30.00, line_count:  [0-->] 1, copied_from_id: None, created_on: None  row: 0x10db97bb0  session: 0x10daf3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,078 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3bd0)   										 - 2026-12-14 08:15:50,079 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf3f00) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,082 - logic_logger - INFO
..DeclarationLine[None] {Insert - client} id: None, declaration_id: 58, description: part, quantity: 2, unit_price: 25, amount: None  row: 0x10db53650  session: 0x10daf3f00  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,082 - logic_logger - INFO
..DeclarationLine[None] {server_defaults: amount } id: None, declaration_id: 58, description: part, quantity: 2, unit_price: 25, amount: 0  row: 0x10db53650  session: 0x10daf3f00  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,082 - logic_logger - INFO
..DeclarationLine[None] {Formula amount} id: None, declaration_id: 58, description: part, quantity: 2, unit_price: 25, amount: 50  row: 0x10db53650  session: 0x10daf3f00  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,082 - logic_logger - INFO
....Declaration[58] {Update - Adjusting declaration: amount_total, line_count} id: 58, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [30.00-->] 80.00, line_count:  [1-->] 2, copied_from_id: None, created_on: None  row: 0x10dbc1e50  session: 0x10daf3f00  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,082 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3f00)   										 - 2026-12-14 08:15:50,082 - logic_logger - INFO
....Declaration[58] {Commit Event} id: 58, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [30.00-->] 80.00, line_count:  [1-->] 2, copied_from_id: None, created_on: None  row: 0x10dbc1e50  session: 0x10daf3f00  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,082 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3f00)   										 - 2026-12-14 08:15:50,083 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf3f00) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,089 - logic_logger - INFO
..Declaration[58] {Update - client} id: 58, status:  [Draft-->] Submitted, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total: 80.00, line_count: 2, copied_from_id: None, created_on: None  row: 0x10db96a30  session: 0x10daf3f00  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,089 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3f00)   										 - 2026-12-14 08:15:50,089 - logic_logger - INFO
..Declaration[58] {Commit Event} id: 58, status:  [Draft-->] Submitted, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total: 80.00, line_count: 2, copied_from_id: None, created_on: None  row: 0x10db96a30  session: 0x10daf3f00  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,089 - logic_logger - INFO
....DeclarationAudit[None] {Insert - audit 58} id: None, declaration_id: None, status: Submitted, declared_value: 100.00, old_status: Draft, old_declared_value: 100.00, changed_on: 2026-12-14T08:15:50  row: 0x10db60b00  session: 0x10daf3f00  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,090 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3f00)   										 - 2026-12-14 08:15:50,090 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf3bd0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,092 - logic_logger - INFO
..Declaration[None] {Insert - client} id: None, status: None, entry_location: None, remarks: None, declared_value: None, amount_total: None, line_count: None, copied_from_id: 58, created_on: None  row: 0x10db96cb0  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,092 - logic_logger - INFO
..Declaration[None] {server_defaults: status amount_total line_count } id: None, status: Draft, entry_location: None, remarks: None, declared_value: None, amount_total: 0, line_count: 0, copied_from_id: 58, created_on: None  row: 0x10db96cb0  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,092 - logic_logger - INFO
..Declaration[None] {server aggregate_defaults: amount_total line_count } id: None, status: Draft, entry_location: None, remarks: None, declared_value: None, amount_total: 0, line_count: 0, copied_from_id: 58, created_on: None  row: 0x10db96cb0  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,092 - logic_logger - INFO
..Declaration[None] {Begin copy_children} id: None, status: Draft, entry_location: None, remarks: None, declared_value: None, amount_total: 0, line_count: 0, copied_from_id: 58, created_on: None  row: 0x10db96cb0  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,093 - logic_logger - INFO
....DeclarationLine[None] {server_defaults: quantity unit_price amount } id: None, declaration_id: None, description: None, quantity: 1, unit_price: 0, amount: 0  row: 0x10db53650  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,093 - logic_logger - INFO
....DeclarationLine[None] {Insert - Copy Children DeclarationLineList} id: None, declaration_id: None, description: part, quantity: 3, unit_price: 10.00, amount: 30.00  row: 0x10db53650  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,093 - logic_logger - INFO
......Declaration[None] {Update - Adjusting declaration: amount_total, line_count} id: None, status: Draft, entry_location: None, remarks: None, declared_value: None, amount_total:  [0-->] 30.00, line_count:  [0-->] 1, copied_from_id: 58, created_on: None  row: 0x10db96cb0  session: 0x10daf3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,094 - logic_logger - INFO
......Declaration[None] {Event nesting suppressed: keep_old_if_empty} id: None, status: Draft, entry_location: None, remarks: None, declared_value: None, amount_total:  [0-->] 30.00, line_count:  [0-->] 1, copied_from_id: 58, created_on: None  row: 0x10db96cb0  session: 0x10daf3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,094 - logic_logger - INFO
....DeclarationLine[None] {server_defaults: quantity unit_price amount } id: None, declaration_id: None, description: None, quantity: 1, unit_price: 0, amount: 0  row: 0x10db92350  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,094 - logic_logger - INFO
....DeclarationLine[None] {Insert - Copy Children DeclarationLineList} id: None, declaration_id: None, description: part, quantity: 2, unit_price: 25.00, amount: 50.00  row: 0x10db92350  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,094 - logic_logger - INFO
......Declaration[None] {Update - Adjusting declaration: amount_total, line_count} id: None, status: Draft, entry_location: None, remarks: None, declared_value: None, amount_total:  [30.00-->] 80.00, line_count:  [1-->] 2, copied_from_id: 58, created_on: None  row: 0x10db96cb0  session: 0x10daf3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,094 - logic_logger - INFO
......Declaration[None] {Event nesting suppressed: keep_old_if_empty} id: None, status: Draft, entry_location: None, remarks: None, declared_value: None, amount_total:  [30.00-->] 80.00, line_count:  [1-->] 2, copied_from_id: 58, created_on: None  row: 0x10db96cb0  session: 0x10daf3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,094 - logic_logger - INFO
....Party[None] {Insert - Copy Children PartyList} id: None, declaration_id: None, role: Vendor, name: Acme, city: Lyon, country: FR, state: None, postal_code: None, fax: None, email: None  row: 0x10d9c9f40  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,095 - logic_logger - INFO
..Declaration[None] {End copy_children - 2 copied} id: None, status: Draft, entry_location: None, remarks: None, declared_value: None, amount_total: 80.00, line_count: 2, copied_from_id: 58, created_on: None  row: 0x10db96cb0  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,095 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3bd0)   										 - 2026-12-14 08:15:50,095 - logic_logger - INFO
..Declaration[None] {Commit Event} id: None, status: Draft, entry_location: None, remarks: None, declared_value: None, amount_total: 80.00, line_count: 2, copied_from_id: 58, created_on: None  row: 0x10db96cb0  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,095 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3bd0)   										 - 2026-12-14 08:15:50,096 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Save the Form  

&nbsp;
&nbsp;

#### Scenario: Blank fields keep the stored values ✅ (0.01 s)
&emsp;  Scenario: Blank fields keep the stored values  
&emsp;&emsp;    Given a new declaration at "YVR" with remarks "fragile" and declared value 1500  
&emsp;&emsp;    When the form is saved with a blank entry location and remarks, and declared value 0  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the declaration entry_location is "YVR"  
&emsp;&emsp;    And the declaration remarks is "fragile"  
&emsp;&emsp;    And the declaration declared_value is 1500  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Blank fields keep the stored values
```
  Declaration  
    1. RowEvent Declaration.keep_old_if_empty() name: keep_stored_values  
    2. RowEvent Declaration.audit_declaration()  
```
**Logic Log** in Scenario: Blank fields keep the stored values (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10daf29c0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,105 - logic_logger - INFO
..Declaration[None] {Insert - client} id: None, status: None, entry_location: YVR, remarks: fragile, declared_value: 1500, amount_total: None, line_count: None, copied_from_id: None, created_on: None  row: 0x10db97890  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,105 - logic_logger - INFO
..Declaration[None] {server_defaults: status amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: fragile, declared_value: 1500, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db97890  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,106 - logic_logger - INFO
..Declaration[None] {server aggregate_defaults: amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: fragile, declared_value: 1500, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db97890  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,106 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf29c0)   										 - 2026-12-14 08:15:50,106 - logic_logger - INFO
..Declaration[None] {Commit Event} id: None, status: Draft, entry_location: YVR, remarks: fragile, declared_value: 1500, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db97890  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,106 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf29c0)   										 - 2026-12-14 08:15:50,106 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf3130) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,108 - logic_logger - INFO
..Declaration[60] {Update - client} id: 60, status: Draft, entry_location:  [YVR-->] , remarks:  [fragile-->] , declared_value:  [1500.00-->] 0, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dbf9450  session: 0x10daf3130  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,108 - logic_logger - INFO
..Declaration[60] {keep_old_if_empty: entry_location kept 'YVR' (incoming '')} id: 60, status: Draft, entry_location: YVR, remarks:  [fragile-->] , declared_value:  [1500.00-->] 0, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dbf9450  session: 0x10daf3130  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,108 - logic_logger - INFO
..Declaration[60] {keep_old_if_empty: remarks kept 'fragile' (incoming '')} id: 60, status: Draft, entry_location: YVR, remarks: fragile, declared_value:  [1500.00-->] 0, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dbf9450  session: 0x10daf3130  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,108 - logic_logger - INFO
..Declaration[60] {keep_old_if_empty: declared_value kept Decimal('1500.00') (incoming Decimal('0'))} id: 60, status: Draft, entry_location: YVR, remarks: fragile, declared_value: 1500.00, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dbf9450  session: 0x10daf3130  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,108 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3130)   										 - 2026-12-14 08:15:50,109 - logic_logger - INFO
..Declaration[60] {Commit Event} id: 60, status: Draft, entry_location: YVR, remarks: fragile, declared_value: 1500.00, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dbf9450  session: 0x10daf3130  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,109 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3130)   										 - 2026-12-14 08:15:50,109 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Entered fields replace the stored values ✅ (0.01 s)
&emsp;  Scenario: Entered fields replace the stored values  
&emsp;&emsp;    Given a new declaration at "YVR" with remarks "fragile" and declared value 1500  
&emsp;&emsp;    When the form is saved with entry location "YYZ", remarks "handle with care" and declared value 900  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the declaration entry_location is "YYZ"  
&emsp;&emsp;    And the declaration declared_value is 900  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Entered fields replace the stored values
```
  Declaration  
    1. RowEvent Declaration.keep_old_if_empty() name: keep_stored_values  
    2. RowEvent Declaration.audit_declaration()  
```
**Logic Log** in Scenario: Entered fields replace the stored values (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10daf3570) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,115 - logic_logger - INFO
..Declaration[None] {Insert - client} id: None, status: None, entry_location: YVR, remarks: fragile, declared_value: 1500, amount_total: None, line_count: None, copied_from_id: None, created_on: None  row: 0x10dbf9810  session: 0x10daf3570  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,115 - logic_logger - INFO
..Declaration[None] {server_defaults: status amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: fragile, declared_value: 1500, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dbf9810  session: 0x10daf3570  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,115 - logic_logger - INFO
..Declaration[None] {server aggregate_defaults: amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: fragile, declared_value: 1500, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dbf9810  session: 0x10daf3570  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,116 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3570)   										 - 2026-12-14 08:15:50,116 - logic_logger - INFO
..Declaration[None] {Commit Event} id: None, status: Draft, entry_location: YVR, remarks: fragile, declared_value: 1500, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dbf9810  session: 0x10daf3570  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,116 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3570)   										 - 2026-12-14 08:15:50,116 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf3130) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,118 - logic_logger - INFO
..Declaration[61] {Update - client} id: 61, status: Draft, entry_location:  [YVR-->] YYZ, remarks:  [fragile-->] handle with care, declared_value:  [1500.00-->] 900, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db97e30  session: 0x10daf3130  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,119 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3130)   										 - 2026-12-14 08:15:50,119 - logic_logger - INFO
..Declaration[61] {Commit Event} id: 61, status: Draft, entry_location:  [YVR-->] YYZ, remarks:  [fragile-->] handle with care, declared_value:  [1500.00-->] 900, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db97e30  session: 0x10daf3130  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,119 - logic_logger - INFO
....DeclarationAudit[None] {Insert - audit 61} id: None, declaration_id: None, status: Draft, declared_value: 900, old_status: Draft, old_declared_value: 1500.00, changed_on: 2026-12-14T08:15:50  row: 0x10db60b00  session: 0x10daf3130  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,119 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3130)   										 - 2026-12-14 08:15:50,119 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Submit  

&nbsp;
&nbsp;

#### Scenario: Submit reports every missing field at once ✅ (0.01 s)
&emsp;  Scenario: Submit reports every missing field at once  
&emsp;&emsp;    Given a new empty declaration  
&emsp;&emsp;    When the declaration is submitted  
&emsp;&emsp;    Then the request is rejected with "required: entry_location, declared_value"  
&emsp;&emsp;    And the rejection also says "at least one Line is required to Submit"  
&emsp;&emsp;    And the declaration status is "Draft"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Submit reports every missing field at once
```
  Declaration  
    1. RowEvent Declaration.keep_old_if_empty() name: keep_stored_values  
    2. RowEvent Declaration.audit_declaration()  
    3. Required Declaration.submit_required entry_location, declared_value  
    4. Constraint Declaration.submit_has_lines  
```
**Logic Log** in Scenario: Submit reports every missing field at once (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10daf3790) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,126 - logic_logger - INFO
..Declaration[None] {Insert - client} id: None, status: None, entry_location: None, remarks: None, declared_value: None, amount_total: None, line_count: None, copied_from_id: None, created_on: None  row: 0x10db96530  session: 0x10daf3790  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,126 - logic_logger - INFO
..Declaration[None] {server_defaults: status amount_total line_count } id: None, status: Draft, entry_location: None, remarks: None, declared_value: None, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db96530  session: 0x10daf3790  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,126 - logic_logger - INFO
..Declaration[None] {server aggregate_defaults: amount_total line_count } id: None, status: Draft, entry_location: None, remarks: None, declared_value: None, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db96530  session: 0x10daf3790  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,126 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3790)   										 - 2026-12-14 08:15:50,126 - logic_logger - INFO
..Declaration[None] {Commit Event} id: None, status: Draft, entry_location: None, remarks: None, declared_value: None, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db96530  session: 0x10daf3790  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,126 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3790)   										 - 2026-12-14 08:15:50,126 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf3bd0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,129 - logic_logger - INFO
..Declaration[62] {Update - client} id: 62, status:  [Draft-->] Submitted, entry_location: None, remarks: None, declared_value: None, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dbf9db0  session: 0x10daf3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,129 - logic_logger - INFO
..Declaration[62] {Required Failure (collected) (Declaration.submit_required): Declaration 62: required: entry_location, declared_value} id: 62, status:  [Draft-->] Submitted, entry_location: None, remarks: None, declared_value: None, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dbf9db0  session: 0x10daf3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,129 - logic_logger - INFO
..Declaration[62] {Constraint Failure (collected) (Declaration.submit_has_lines): Declaration 62: at least one Line is required to Submit} id: 62, status:  [Draft-->] Submitted, entry_location: None, remarks: None, declared_value: None, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dbf9db0  session: 0x10daf3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,129 - logic_logger - INFO
..Declaration[62] {Constraint Failures (collected): 2} id: 62, status:  [Draft-->] Submitted, entry_location: None, remarks: None, declared_value: None, amount_total: 0.00, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dbf9db0  session: 0x10daf3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,129 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A complete declaration is submitted ✅ (0.01 s)
&emsp;  Scenario: A complete declaration is submitted  
&emsp;&emsp;    Given a new declaration at "YVR" with remarks "none" and declared value 100  
&emsp;&emsp;    And the declaration has a line of 1 at 100  
&emsp;&emsp;    When the declaration is submitted  
&emsp;&emsp;    Then the request succeeds  
&emsp;&emsp;    And the declaration status is "Submitted"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A complete declaration is submitted
```
  Declaration  
    1. RowEvent Declaration.keep_old_if_empty() name: keep_stored_values  
    2. RowEvent Declaration.audit_declaration()  
    3. Derive Declaration.line_count as Count(DeclarationLine Where  - None)  
    4. Derive Declaration.amount_total as Sum(DeclarationLine.amount Where  - None)  
  DeclarationLine  
    5. Derive DeclarationLine.amount as Formula (1): as_expression=lambda row: (row.quantity or 0) * ( [...]  
```
**Logic Log** in Scenario: A complete declaration is submitted (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10daf3460) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,136 - logic_logger - INFO
..Declaration[None] {Insert - client} id: None, status: None, entry_location: YVR, remarks: none, declared_value: 100, amount_total: None, line_count: None, copied_from_id: None, created_on: None  row: 0x10db96670  session: 0x10daf3460  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,136 - logic_logger - INFO
..Declaration[None] {server_defaults: status amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db96670  session: 0x10daf3460  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,136 - logic_logger - INFO
..Declaration[None] {server aggregate_defaults: amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db96670  session: 0x10daf3460  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,136 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3460)   										 - 2026-12-14 08:15:50,136 - logic_logger - INFO
..Declaration[None] {Commit Event} id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10db96670  session: 0x10daf3460  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,136 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3460)   										 - 2026-12-14 08:15:50,136 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf29c0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,138 - logic_logger - INFO
..DeclarationLine[None] {Insert - client} id: None, declaration_id: 63, description: part, quantity: 1, unit_price: 100, amount: None  row: 0x10dbedbd0  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,138 - logic_logger - INFO
..DeclarationLine[None] {server_defaults: amount } id: None, declaration_id: 63, description: part, quantity: 1, unit_price: 100, amount: 0  row: 0x10dbedbd0  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,138 - logic_logger - INFO
..DeclarationLine[None] {Formula amount} id: None, declaration_id: 63, description: part, quantity: 1, unit_price: 100, amount: 100  row: 0x10dbedbd0  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,139 - logic_logger - INFO
....Declaration[63] {Update - Adjusting declaration: amount_total, line_count} id: 63, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [0.00-->] 100.00, line_count:  [0-->] 1, copied_from_id: None, created_on: None  row: 0x10dc599f0  session: 0x10daf29c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,139 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf29c0)   										 - 2026-12-14 08:15:50,139 - logic_logger - INFO
....Declaration[63] {Commit Event} id: 63, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [0.00-->] 100.00, line_count:  [0-->] 1, copied_from_id: None, created_on: None  row: 0x10dc599f0  session: 0x10daf29c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,139 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf29c0)   										 - 2026-12-14 08:15:50,139 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10dbdc6b0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,141 - logic_logger - INFO
..Declaration[63] {Update - client} id: 63, status:  [Draft-->] Submitted, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total: 100.00, line_count: 1, copied_from_id: None, created_on: None  row: 0x10dc59e50  session: 0x10dbdc6b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,141 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10dbdc6b0)   										 - 2026-12-14 08:15:50,141 - logic_logger - INFO
..Declaration[63] {Commit Event} id: 63, status:  [Draft-->] Submitted, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total: 100.00, line_count: 1, copied_from_id: None, created_on: None  row: 0x10dc59e50  session: 0x10dbdc6b0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,142 - logic_logger - INFO
....DeclarationAudit[None] {Insert - audit 63} id: None, declaration_id: None, status: Submitted, declared_value: 100.00, old_status: Draft, old_declared_value: 100.00, changed_on: 2026-12-14T08:15:50  row: 0x10dc51ac0  session: 0x10dbdc6b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,142 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10dbdc6b0)   										 - 2026-12-14 08:15:50,142 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A party reports every missing field at once ✅ (0.01 s)
&emsp;  Scenario: A party reports every missing field at once  
&emsp;&emsp;    Given a new declaration at "YVR" with remarks "none" and declared value 100  
&emsp;&emsp;    When an Importer party "Ann" in "Austin", "US" with email "ann-at-example" is added  
&emsp;&emsp;    Then the request is rejected with "required: state, postal_code"  
&emsp;&emsp;    And the rejection also says "email ann-at-example is not valid"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A party reports every missing field at once
```
  Declaration  
    1. RowEvent Declaration.keep_old_if_empty() name: keep_stored_values  
    2. RowEvent Declaration.audit_declaration()  
  Party  
    3. Required Party.party_state_for_us_ca state, postal_code  
    4. Constraint Party.email_format  
```
**Logic Log** in Scenario: A party reports every missing field at once (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10daf39b0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,147 - logic_logger - INFO
..Declaration[None] {Insert - client} id: None, status: None, entry_location: YVR, remarks: none, declared_value: 100, amount_total: None, line_count: None, copied_from_id: None, created_on: None  row: 0x10dc59d10  session: 0x10daf39b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,147 - logic_logger - INFO
..Declaration[None] {server_defaults: status amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dc59d10  session: 0x10daf39b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,147 - logic_logger - INFO
..Declaration[None] {server aggregate_defaults: amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dc59d10  session: 0x10daf39b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,147 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf39b0)   										 - 2026-12-14 08:15:50,147 - logic_logger - INFO
..Declaration[None] {Commit Event} id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dc59d10  session: 0x10daf39b0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,147 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf39b0)   										 - 2026-12-14 08:15:50,147 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10dbdc9e0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,149 - logic_logger - INFO
..Party[None] {Insert - client} id: None, declaration_id: 64, role: Importer, name: Ann, city: Austin, country: US, state: None, postal_code: None, fax: None, email: ann-at-example  row: 0x10d9cbb70  session: 0x10dbdc9e0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,149 - logic_logger - INFO
..Party[None] {Required Failure (collected) (Party.party_state_for_us_ca): Party: required: state, postal_code} id: None, declaration_id: 64, role: Importer, name: Ann, city: Austin, country: US, state: None, postal_code: None, fax: None, email: ann-at-example  row: 0x10d9cbb70  session: 0x10dbdc9e0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,150 - logic_logger - INFO
..Party[None] {Constraint Failure (collected) (Party.email_format): Party Ann: email ann-at-example is not valid} id: None, declaration_id: 64, role: Importer, name: Ann, city: Austin, country: US, state: None, postal_code: None, fax: None, email: ann-at-example  row: 0x10d9cbb70  session: 0x10dbdc9e0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,150 - logic_logger - INFO
..Party[None] {Constraint Failures (collected): 2} id: None, declaration_id: 64, role: Importer, name: Ann, city: Austin, country: US, state: None, postal_code: None, fax: None, email: ann-at-example  row: 0x10d9cbb70  session: 0x10dbdc9e0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,150 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: An importer needs a fax or an email ✅ (0.01 s)
&emsp;  Scenario: An importer needs a fax or an email  
&emsp;&emsp;    Given a new declaration at "YVR" with remarks "none" and declared value 100  
&emsp;&emsp;    When an Importer party "Bob" in "Lyon", "FR" with no contact is added  
&emsp;&emsp;    Then the request is rejected with "required: fax or email"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: An importer needs a fax or an email
```
  Declaration  
    1. RowEvent Declaration.keep_old_if_empty() name: keep_stored_values  
    2. RowEvent Declaration.audit_declaration()  
  Party  
    3. Required Party.importer_contact  any of fax, email  
```
**Logic Log** in Scenario: An importer needs a fax or an email (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10dbdd480) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,153 - logic_logger - INFO
..Declaration[None] {Insert - client} id: None, status: None, entry_location: YVR, remarks: none, declared_value: 100, amount_total: None, line_count: None, copied_from_id: None, created_on: None  row: 0x10dc5a710  session: 0x10dbdd480  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,153 - logic_logger - INFO
..Declaration[None] {server_defaults: status amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dc5a710  session: 0x10dbdd480  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,153 - logic_logger - INFO
..Declaration[None] {server aggregate_defaults: amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dc5a710  session: 0x10dbdd480  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,153 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10dbdd480)   										 - 2026-12-14 08:15:50,153 - logic_logger - INFO
..Declaration[None] {Commit Event} id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dc5a710  session: 0x10dbdd480  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,153 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10dbdd480)   										 - 2026-12-14 08:15:50,154 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10dbdcf30) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,156 - logic_logger - INFO
..Party[None] {Insert - client} id: None, declaration_id: 65, role: Importer, name: Bob, city: Lyon, country: FR, state: None, postal_code: None, fax: None, email: None  row: 0x10dd0c680  session: 0x10dbdcf30  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,156 - logic_logger - INFO
..Party[None] {Required Failure (collected) (Party.importer_contact): Party: required: fax or email} id: None, declaration_id: 65, role: Importer, name: Bob, city: Lyon, country: FR, state: None, postal_code: None, fax: None, email: None  row: 0x10dd0c680  session: 0x10dbdcf30  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,156 - logic_logger - INFO
..Party[None] {Constraint Failures (collected): 1} id: None, declaration_id: 65, role: Importer, name: Bob, city: Lyon, country: FR, state: None, postal_code: None, fax: None, email: None  row: 0x10dd0c680  session: 0x10dbdcf30  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,156 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A complete party is accepted ✅ (0.01 s)
&emsp;  Scenario: A complete party is accepted  
&emsp;&emsp;    Given a new declaration at "YVR" with remarks "none" and declared value 100  
&emsp;&emsp;    When an Importer party "Cy" in "Lyon", "FR" with email "cy@example.com" is added  
&emsp;&emsp;    Then the request succeeds  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A complete party is accepted
```
  Declaration  
    1. RowEvent Declaration.keep_old_if_empty() name: keep_stored_values  
    2. RowEvent Declaration.audit_declaration()  
```
**Logic Log** in Scenario: A complete party is accepted (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10dbdd9d0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,159 - logic_logger - INFO
..Declaration[None] {Insert - client} id: None, status: None, entry_location: YVR, remarks: none, declared_value: 100, amount_total: None, line_count: None, copied_from_id: None, created_on: None  row: 0x10dd20370  session: 0x10dbdd9d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,160 - logic_logger - INFO
..Declaration[None] {server_defaults: status amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dd20370  session: 0x10dbdd9d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,160 - logic_logger - INFO
..Declaration[None] {server aggregate_defaults: amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dd20370  session: 0x10dbdd9d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,160 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10dbdd9d0)   										 - 2026-12-14 08:15:50,160 - logic_logger - INFO
..Declaration[None] {Commit Event} id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dd20370  session: 0x10dbdd9d0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,160 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10dbdd9d0)   										 - 2026-12-14 08:15:50,160 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Totals  

&nbsp;
&nbsp;

#### Scenario: Line amounts roll up to the declaration ✅ (0.01 s)
&emsp;  Scenario: Line amounts roll up to the declaration  
&emsp;&emsp;    Given a new declaration at "YVR" with remarks "none" and declared value 100  
&emsp;&emsp;    When the declaration has a line of 3 at 10  
&emsp;&emsp;    And the declaration has a line of 2 at 25  
&emsp;&emsp;    Then the declaration amount_total is 80  
&emsp;&emsp;    And the declaration line_count is 2  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Line amounts roll up to the declaration
```
  Declaration  
    1. RowEvent Declaration.keep_old_if_empty() name: keep_stored_values  
    2. RowEvent Declaration.audit_declaration()  
    3. Derive Declaration.line_count as Count(DeclarationLine Where  - None)  
    4. Derive Declaration.amount_total as Sum(DeclarationLine.amount Where  - None)  
  DeclarationLine  
    5. Derive DeclarationLine.amount as Formula (1): as_expression=lambda row: (row.quantity or 0) * ( [...]  
```
**Logic Log** in Scenario: Line amounts roll up to the declaration (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10dbdd6a0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,166 - logic_logger - INFO
..Declaration[None] {Insert - client} id: None, status: None, entry_location: YVR, remarks: none, declared_value: 100, amount_total: None, line_count: None, copied_from_id: None, created_on: None  row: 0x10dd21770  session: 0x10dbdd6a0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,166 - logic_logger - INFO
..Declaration[None] {server_defaults: status amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dd21770  session: 0x10dbdd6a0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,166 - logic_logger - INFO
..Declaration[None] {server aggregate_defaults: amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dd21770  session: 0x10dbdd6a0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,166 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10dbdd6a0)   										 - 2026-12-14 08:15:50,166 - logic_logger - INFO
..Declaration[None] {Commit Event} id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dd21770  session: 0x10dbdd6a0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,166 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10dbdd6a0)   										 - 2026-12-14 08:15:50,166 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10dbddbf0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,169 - logic_logger - INFO
..DeclarationLine[None] {Insert - client} id: None, declaration_id: 67, description: part, quantity: 3, unit_price: 10, amount: None  row: 0x10dd06950  session: 0x10dbddbf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,169 - logic_logger - INFO
..DeclarationLine[None] {server_defaults: amount } id: None, declaration_id: 67, description: part, quantity: 3, unit_price: 10, amount: 0  row: 0x10dd06950  session: 0x10dbddbf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,169 - logic_logger - INFO
..DeclarationLine[None] {Formula amount} id: None, declaration_id: 67, description: part, quantity: 3, unit_price: 10, amount: 30  row: 0x10dd06950  session: 0x10dbddbf0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,169 - logic_logger - INFO
....Declaration[67] {Update - Adjusting declaration: amount_total, line_count} id: 67, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [0.00-->] 30.00, line_count:  [0-->] 1, copied_from_id: None, created_on: None  row: 0x104e66f30  session: 0x10dbddbf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,169 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10dbddbf0)   										 - 2026-12-14 08:15:50,170 - logic_logger - INFO
....Declaration[67] {Commit Event} id: 67, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [0.00-->] 30.00, line_count:  [0-->] 1, copied_from_id: None, created_on: None  row: 0x104e66f30  session: 0x10dbddbf0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,170 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10dbddbf0)   										 - 2026-12-14 08:15:50,170 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf29c0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,172 - logic_logger - INFO
..DeclarationLine[None] {Insert - client} id: None, declaration_id: 67, description: part, quantity: 2, unit_price: 25, amount: None  row: 0x10db939d0  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,172 - logic_logger - INFO
..DeclarationLine[None] {server_defaults: amount } id: None, declaration_id: 67, description: part, quantity: 2, unit_price: 25, amount: 0  row: 0x10db939d0  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,172 - logic_logger - INFO
..DeclarationLine[None] {Formula amount} id: None, declaration_id: 67, description: part, quantity: 2, unit_price: 25, amount: 50  row: 0x10db939d0  session: 0x10daf29c0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,172 - logic_logger - INFO
....Declaration[67] {Update - Adjusting declaration: amount_total, line_count} id: 67, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [30.00-->] 80.00, line_count:  [1-->] 2, copied_from_id: None, created_on: None  row: 0x10dc5ae90  session: 0x10daf29c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,173 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf29c0)   										 - 2026-12-14 08:15:50,173 - logic_logger - INFO
....Declaration[67] {Commit Event} id: 67, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [30.00-->] 80.00, line_count:  [1-->] 2, copied_from_id: None, created_on: None  row: 0x10dc5ae90  session: 0x10daf29c0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,173 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf29c0)   										 - 2026-12-14 08:15:50,173 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing and deleting a line adjusts the totals ✅ (0.02 s)
&emsp;  Scenario: Changing and deleting a line adjusts the totals  
&emsp;&emsp;    Given a new declaration at "YVR" with remarks "none" and declared value 100  
&emsp;&emsp;    And the declaration has a line of 3 at 10  
&emsp;&emsp;    And the declaration has a line of 2 at 25  
&emsp;&emsp;    When the first line's quantity is changed to 5  
&emsp;&emsp;    Then the declaration amount_total is 100  
&emsp;&emsp;    When the second line is deleted  
&emsp;&emsp;    Then the declaration amount_total is 50  
&emsp;&emsp;    And the declaration line_count is 1  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing and deleting a line adjusts the totals
```
  Declaration  
    1. RowEvent Declaration.keep_old_if_empty() name: keep_stored_values  
    2. RowEvent Declaration.audit_declaration()  
    3. Derive Declaration.line_count as Count(DeclarationLine Where  - None)  
    4. Derive Declaration.amount_total as Sum(DeclarationLine.amount Where  - None)  
  DeclarationLine  
    5. Derive DeclarationLine.amount as Formula (1): as_expression=lambda row: (row.quantity or 0) * ( [...]  
```
**Logic Log** in Scenario: Changing and deleting a line adjusts the totals (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10daf38a0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,179 - logic_logger - INFO
..Declaration[None] {Insert - client} id: None, status: None, entry_location: YVR, remarks: none, declared_value: 100, amount_total: None, line_count: None, copied_from_id: None, created_on: None  row: 0x10dc5b930  session: 0x10daf38a0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,179 - logic_logger - INFO
..Declaration[None] {server_defaults: status amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dc5b930  session: 0x10daf38a0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,179 - logic_logger - INFO
..Declaration[None] {server aggregate_defaults: amount_total line_count } id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dc5b930  session: 0x10daf38a0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,179 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf38a0)   										 - 2026-12-14 08:15:50,179 - logic_logger - INFO
..Declaration[None] {Commit Event} id: None, status: Draft, entry_location: YVR, remarks: none, declared_value: 100, amount_total: 0, line_count: 0, copied_from_id: None, created_on: None  row: 0x10dc5b930  session: 0x10daf38a0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,179 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf38a0)   										 - 2026-12-14 08:15:50,180 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf3bd0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,182 - logic_logger - INFO
..DeclarationLine[None] {Insert - client} id: None, declaration_id: 68, description: part, quantity: 3, unit_price: 10, amount: None  row: 0x10dbec9d0  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,182 - logic_logger - INFO
..DeclarationLine[None] {server_defaults: amount } id: None, declaration_id: 68, description: part, quantity: 3, unit_price: 10, amount: 0  row: 0x10dbec9d0  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,182 - logic_logger - INFO
..DeclarationLine[None] {Formula amount} id: None, declaration_id: 68, description: part, quantity: 3, unit_price: 10, amount: 30  row: 0x10dbec9d0  session: 0x10daf3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,182 - logic_logger - INFO
....Declaration[68] {Update - Adjusting declaration: amount_total, line_count} id: 68, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [0.00-->] 30.00, line_count:  [0-->] 1, copied_from_id: None, created_on: None  row: 0x10dc5a490  session: 0x10daf3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,182 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3bd0)   										 - 2026-12-14 08:15:50,182 - logic_logger - INFO
....Declaration[68] {Commit Event} id: 68, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [0.00-->] 30.00, line_count:  [0-->] 1, copied_from_id: None, created_on: None  row: 0x10dc5a490  session: 0x10daf3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,182 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3bd0)   										 - 2026-12-14 08:15:50,182 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf3df0) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,185 - logic_logger - INFO
..DeclarationLine[None] {Insert - client} id: None, declaration_id: 68, description: part, quantity: 2, unit_price: 25, amount: None  row: 0x10db90250  session: 0x10daf3df0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,185 - logic_logger - INFO
..DeclarationLine[None] {server_defaults: amount } id: None, declaration_id: 68, description: part, quantity: 2, unit_price: 25, amount: 0  row: 0x10db90250  session: 0x10daf3df0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,185 - logic_logger - INFO
..DeclarationLine[None] {Formula amount} id: None, declaration_id: 68, description: part, quantity: 2, unit_price: 25, amount: 50  row: 0x10db90250  session: 0x10daf3df0  ins_upd_dlt: ins, initial: ins - 2026-12-14 08:15:50,185 - logic_logger - INFO
....Declaration[68] {Update - Adjusting declaration: amount_total, line_count} id: 68, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [30.00-->] 80.00, line_count:  [1-->] 2, copied_from_id: None, created_on: None  row: 0x10dc59e50  session: 0x10daf3df0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,185 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3df0)   										 - 2026-12-14 08:15:50,185 - logic_logger - INFO
....Declaration[68] {Commit Event} id: 68, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [30.00-->] 80.00, line_count:  [1-->] 2, copied_from_id: None, created_on: None  row: 0x10dc59e50  session: 0x10daf3df0  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,185 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3df0)   										 - 2026-12-14 08:15:50,186 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf3790) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,188 - logic_logger - INFO
..DeclarationLine[48] {Update - client} id: 48, declaration_id: 68, description: part, quantity:  [3-->] 5, unit_price: 10.00, amount: 30.00  row: 0x10dd06e50  session: 0x10daf3790  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,188 - logic_logger - INFO
..DeclarationLine[48] {Formula amount} id: 48, declaration_id: 68, description: part, quantity:  [3-->] 5, unit_price: 10.00, amount:  [30.00-->] 50.00  row: 0x10dd06e50  session: 0x10daf3790  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,188 - logic_logger - INFO
....Declaration[68] {Update - Adjusting declaration: amount_total} id: 68, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [80.00-->] 100.00, line_count: 2, copied_from_id: None, created_on: None  row: 0x10dc58d70  session: 0x10daf3790  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,188 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3790)   										 - 2026-12-14 08:15:50,188 - logic_logger - INFO
....Declaration[68] {Commit Event} id: 68, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [80.00-->] 100.00, line_count: 2, copied_from_id: None, created_on: None  row: 0x10dc58d70  session: 0x10daf3790  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,189 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3790)   										 - 2026-12-14 08:15:50,189 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10daf3130) (sqlalchemy before_flush)			 - 2026-12-14 08:15:50,192 - logic_logger - INFO
..DeclarationLine[49] {Delete - client} id: 49, declaration_id: 68, description: part, quantity: 2, unit_price: 25.00, amount: 50.00  row: 0x10db91dd0  session: 0x10daf3130  ins_upd_dlt: dlt, initial: dlt - 2026-12-14 08:15:50,192 - logic_logger - INFO
....Declaration[68] {Update - Adjusting declaration: amount_total, line_count} id: 68, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [100.00-->] 50.00, line_count:  [2-->] 1, copied_from_id: None, created_on: None  row: 0x10dbf9c70  session: 0x10daf3130  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,192 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10daf3130)   										 - 2026-12-14 08:15:50,193 - logic_logger - INFO
....Declaration[68] {Commit Event} id: 68, status: Draft, entry_location: YVR, remarks: none, declared_value: 100.00, amount_total:  [100.00-->] 50.00, line_count:  [2-->] 1, copied_from_id: None, created_on: None  row: 0x10dbf9c70  session: 0x10daf3130  ins_upd_dlt: upd, initial: upd - 2026-12-14 08:15:50,193 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10daf3130)   										 - 2026-12-14 08:15:50,193 - logic_logger - INFO

```
</details>

&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/demo_form_validation/test/api_logic_server_behave/behave_run.py completed at December 14, 2026 08:15:50  
Behave run time: 0.205 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | December 15, 2026 09:44 |
| Generator | `requirements_traceability_report.py` 2.41 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 41a5610aa4f5) |
| Tests last ran | December 14, 2026 08:15 |
| Project | demo_form_validation |
| Source commit | d0273b60 (uncommitted changes) |
| Project created | December 14, 2026 08:11:09 |
| Requirement files read | `docs/requirements/audit/requirements.md` (sha256 27f20569)<br>`docs/requirements/copy_a_declaration/requirements.md` (sha256 f55474ad)<br>`docs/requirements/save_the_form/requirements.md` (sha256 b21729c5)<br>`docs/requirements/submit/requirements.md` (sha256 8cabc3de)<br>`docs/requirements/totals/requirements.md` (sha256 899eb8de) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

