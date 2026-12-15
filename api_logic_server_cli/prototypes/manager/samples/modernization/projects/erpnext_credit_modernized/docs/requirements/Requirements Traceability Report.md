# Requirements Traceability Report (RTR)

*Unlike most requirements documents, this one is derived from the running system, so it cannot drift from what the system does. That is possible because the logic is rules, not code: declarations you can read, enforced on every update. Each requirement is shown with the rules that implement it and the tests that prove it.*


**Project:** erpnext_credit_modernized &nbsp;|&nbsp; **Generated:** December 15, 2026 09:44 &nbsp;|&nbsp; **Rules:** 32 &nbsp;|&nbsp; **Test scenarios:** 52 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.41

**Last test run:** December 15, 2026 07:24, took 2.2 s (2h 20m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 4 requirements implemented; all tested; all 52 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 52 passed, 0 failed (December 15, 2026 07:24, 2h 20m ago); took 2.2 s |
| Rules | 32 (15 declarative, 13 Python functions, 4 Python events) |
| Rule coverage | 26 of 32 rules ran in tests - not run: §2 The credit limit that applies (5 rules), §4 The credit check (5 rules), §5 Where the check runs (5 rules), §6 Maintaining limits; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **12 to review** 🔴, 12 FYI 🟡: the assumptions the AI made beyond the requirements ([erpnext_credit/ad-libs.md](erpnext_credit/ad-libs.md)) |
| Security | enabled (Keycloak provider); 10 roles, 0 row-level grants |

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
| Requirements | 4 |
| Implemented (at least one file) | 4 of 4 |
| Tested (at least one scenario) | 4 of 4 |
| Implementation not traced to a requirement | `logic/logic_discovery/ledger_posting.py`, `security/declare_security.py` |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 52 passed, 0 failed; took 2.2 s |
| Scenarios with a logic log | 52 of 52 |
| Rules seen in at least one scenario's log | 26 of 32 - not seen: `SalesOrder: _sales_order_credit_check()`, `DeliveryNote: _delivery_note_credit_check()`, `SalesInvoice: _sales_invoice_credit_check()`, `JournalEntry: _journal_entry_credit_check()`, `each_class.early_row_event → _link_customer_company()` (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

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

| Requirement | Implemented by | Rules | Tests |
|---|---|---|---|
| §2 The credit limit that applies | [logic/logic_discovery/credit_check.py](../../logic/logic_discovery/credit_check.py)<br>[logic/logic_discovery/outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) | 24 | ✅ 6 scenarios: 6 passed |
| §4 The credit check | [logic/logic_discovery/credit_check.py](../../logic/logic_discovery/credit_check.py)<br>[logic/logic_discovery/outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) | 24 | ✅ 20 scenarios: 20 passed |
| §5 Where the check runs | [logic/logic_discovery/credit_check.py](../../logic/logic_discovery/credit_check.py)<br>[logic/logic_discovery/outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) | 24 | ✅ 17 scenarios: 17 passed |
| §6 Maintaining limits | [logic/logic_discovery/credit_limit_maintenance.py](../../logic/logic_discovery/credit_limit_maintenance.py)<br>[api/api_discovery/copy_credit_limits_from_group.py](../../api/api_discovery/copy_credit_limits_from_group.py)<br>[logic/logic_discovery/outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) | 18 | ✅ 9 scenarios: 9 passed |

</details>



&nbsp;

### Rule coverage by tests

**31 of 32 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `DeliveryNote.unlinked_line_count = count(DeliveryNoteItem) where sales_order_id is None and sales_invoice_id is None` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs | 14: Delivered but not billed amount; Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; +11 more |
| `DeliveryNote.no_invoice_line_count = count(DeliveryNoteItem) where sales_invoice_id is None` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs | 14: Delivered but not billed amount; Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; +11 more |
| `DeliveryNoteItem.grand_total_share = _delivery_line_grand_total_share()` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs | 14: Delivered but not billed amount; Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; +11 more |
| `DeliveryNote.uninvoiced_share = sum(DeliveryNoteItem.grand_total_share) where sales_invoice_id is None` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs | 14: Delivered but not billed amount; Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; +11 more |
| `DeliveryNote.so_linked_uninvoiced_share = sum(DeliveryNoteItem.grand_total_share) where sales_invoice_id is None and sales_order_id is not None` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs | 14: Delivered but not billed amount; Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; +11 more |
| `DeliveryNote.bypass_extra_amount = _delivery_note_bypass_extra_amount()` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs | 14: Delivered but not billed amount; Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; +11 more |
| `SalesInvoice.unlinked_line_count = count(SalesInvoiceItem) where sales_order_id is None and delivery_note_item_id is None` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs | 8: Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; Invoice line deleted or moved to another delivery line; +5 more |
| `SalesOrder: _sales_order_credit_check()` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs | ⚠ not seen in any scenario's log |
| `DeliveryNote: _delivery_note_credit_check()` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs | ⚠ not seen in any scenario's log |
| `SalesInvoice: _sales_invoice_credit_check()` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs | ⚠ not seen in any scenario's log |
| `JournalEntry: _journal_entry_credit_check()` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs | ⚠ not seen in any scenario's log |
| `CustomerCreditLimit: _customer_row_unique()` | §6 Maintaining limits | 1: Second customer row for the same company is rejected |
| `CustomerGroupCreditLimit: _group_row_unique()` | §6 Maintaining limits | 1: Second group row for the same company is rejected |
| `CustomerCreditLimit: _limit_covers_outstanding()` | §6 Maintaining limits | 1: Second customer row for the same company is rejected |
| `CustomerCompany.customer_credit_limit = sum(CustomerCreditLimit.credit_limit)` | §6 Maintaining limits | 14: Sales Order with the bypass flag is not checked; Delivery Note with the flag adds Sales Order linked lines as extra; Delivery Note with the flag is rejected when ledger plus extra exceeds the limit; +11 more |
| `CustomerCompany.bypass_credit_limit_check = sum(CustomerCreditLimit.bypass_credit_limit_check)` | §6 Maintaining limits | 14: Sales Order with the bypass flag is not checked; Delivery Note with the flag adds Sales Order linked lines as extra; Delivery Note with the flag is rejected when ledger plus extra exceeds the limit; +11 more |
| `SalesInvoice.early_row_event → _post_sales_invoice()` | (none) | 8: Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; Invoice line deleted or moved to another delivery line; +5 more |
| `JournalEntry.early_row_event → _post_journal_entry()` | (none) | 2: Journal Entry with a customer debit is checked; Journal Entry with only a customer credit is not checked |
| `each_class.early_row_event → _link_customer_company()` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs; §6 Maintaining limits | ⚠ not seen in any scenario's log |
| `LedgerEntry.amount = (debit or 0) - (credit or 0)` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs; §6 Maintaining limits | 25: Ledger entries roll up to the ledger balance; Cancelled ledger entry leaves and re-enters the balance; Deleted ledger entry leaves the balance; +22 more |
| `CustomerCompany.ledger_balance = sum(LedgerEntry.amount) where is_cancelled != 1` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs; §6 Maintaining limits | 25: Ledger entries roll up to the ledger balance; Cancelled ledger entry leaves and re-enters the balance; Deleted ledger entry leaves the balance; +22 more |
| `SalesOrder.open_amount = _sales_order_open_amount()` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs; §6 Maintaining limits | 21: Open Sales Order amount follows per billed; Open Sales Order amount follows grand total; Closed and draft Sales Orders are not open; +18 more |
| `CustomerCompany.open_sales_order_amount = sum(SalesOrder.open_amount)` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs; §6 Maintaining limits | 21: Open Sales Order amount follows per billed; Open Sales Order amount follows grand total; Closed and draft Sales Orders are not open; +18 more |
| `SalesInvoiceItem.counts_as_billed = _invoice_line_counts_as_billed()` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs; §6 Maintaining limits | 8: Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; Invoice line deleted or moved to another delivery line; +5 more |
| `DeliveryNoteItem.billed_qty = sum(SalesInvoiceItem.qty) where counts_as_billed == 1` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs; §6 Maintaining limits | 8: Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; Invoice line deleted or moved to another delivery line; +5 more |
| `DeliveryNoteItem.unbilled_amount = _delivery_line_unbilled_amount()` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs; §6 Maintaining limits | 14: Delivered but not billed amount; Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; +11 more |
| `DeliveryNote.unbilled_line_total = sum(DeliveryNoteItem.unbilled_amount)` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs; §6 Maintaining limits | 14: Delivered but not billed amount; Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; +11 more |
| `DeliveryNote.unbilled_amount = _delivery_note_unbilled_amount()` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs; §6 Maintaining limits | 14: Delivered but not billed amount; Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; +11 more |
| `CustomerCompany.unbilled_delivery_amount = sum(DeliveryNote.unbilled_amount)` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs; §6 Maintaining limits | 14: Delivered but not billed amount; Billed and returned quantities reduce the unbilled amount; Cancelled invoice and return invoice do not count as billed; +11 more |
| `CustomerCompany.outstanding = (ledger_balance or 0) + (open_sales_order_amount or 0) + (unbilled_delivery_amount or 0)` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs; §6 Maintaining limits | 41: Ledger entries roll up to the ledger balance; Cancelled ledger entry leaves and re-enters the balance; Deleted ledger entry leaves the balance; +38 more |
| `CustomerCompany.outstanding_ignoring_sales_orders = (ledger_balance or 0) + (unbilled_delivery_amount or 0)` | §2 The credit limit that applies; §4 The credit check; §5 Where the check runs; §6 Maintaining limits | 29: Ledger entries roll up to the ledger balance; Cancelled ledger entry leaves and re-enters the balance; Deleted ledger entry leaves the balance; +26 more |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |

</details>


_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**32 rules implement these requirements** (15 declarative, 13 backed by a Python function, 4 Python events).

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
python system/ApiLogicServer-Internal-Dev/logic_diagram_gv.py samples/modernization/projects/erpnext_credit_modernized --each
```

Each diagram is saved under `docs/requirements/<name>/logic_diagrams/`. Then regenerate this report (`python requirements_traceability_report.py run`, from `test/api_logic_server_behave`).

</details>

&nbsp;


#### §2 The credit limit that applies

Tests: ✅ 6 scenarios: 6 passed

```
Feature: Credit Limit Lookup

For a customer and company, the first match wins:
1. The customer's own credit-limit row for that company, if its `credit_limit` is not zero.
2. Otherwise the customer's Customer Group's row for that company, but only if that row's `bypass_credit_limit_check` is off.
3. Otherwise the company's default `credit_limit`.

A limit of 0 or empty means no limit: no credit check is made.

---
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `DeliveryNote.unlinked_line_count = count(DeliveryNoteItem) where sales_order_id is None and sales_invoice_id is None` | count | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote.no_invoice_line_count = count(DeliveryNoteItem) where sales_invoice_id is None` | count | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNoteItem.grand_total_share = _delivery_line_grand_total_share()` | formula | Python function | Derive grand_total_share: line net_amount / note net_total x note grand_total (0 when the note's net_total is 0). | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote.uninvoiced_share = sum(DeliveryNoteItem.grand_total_share) where sales_invoice_id is None` | sum | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote.so_linked_uninvoiced_share = sum(DeliveryNoteItem.grand_total_share) where sales_invoice_id is None and sales_order_id is not None` | sum | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote.bypass_extra_amount = _delivery_note_bypass_extra_amount()` | formula | Python function | Derive bypass_extra_amount: the note's grand_total if its net_total is 0; else the grand-total share of lines with no Sales Invoice link that have a Sales Order link - or of every such line while the note is a draft. | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `SalesInvoice.unlinked_line_count = count(SalesInvoiceItem) where sales_order_id is None and delivery_note_item_id is None` | count | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `SalesOrder: _sales_order_credit_check()` | commit_constraint | Python function | Derive (constraint) Sales Order credit check: a submitted, not Closed Sales Order - on submit, update after submit or reopen from Closed - is checked with check(customer, company) unless the customer's row bypasses the check. | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote: _delivery_note_credit_check()` | commit_constraint | Python function | Derive (constraint) Delivery Note credit check on submit (not a return, per_billed below 100): flag off - checked if a line has no SO and no SI link; flag on - checked if a line has no SI link, ignoring Sales Orders, plus bypass_extra_amount. | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `SalesInvoice: _sales_invoice_credit_check()` | commit_constraint | Python function | Derive (constraint) Sales Invoice credit check on submit (not a return, not opening): checked if the flag is on or a line has neither a Sales Order nor a Delivery Note link, with check(customer, company, ignore=flag). | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `JournalEntry: _journal_entry_credit_check()` | commit_constraint | Python function | Derive (constraint) Journal Entry credit check on submit: for each customer with a line debit above 0, check(customer, company, ignore=flag). | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `each_class.early_row_event → _link_customer_company()` | early_row_event | event (Python) | LedgerEntry / SalesOrder / DeliveryNote / CustomerCreditLimit event: sets customer_company (the per-customer, per-company outstanding bucket) from customer_id and company_id, creating the bucket on first use, so the Rule.sum rules below roll this row into the right customer and company. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `LedgerEntry.amount = (debit or 0) - (credit or 0)` | formula | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.ledger_balance = sum(LedgerEntry.amount) where is_cancelled != 1` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `SalesOrder.open_amount = _sales_order_open_amount()` | formula | Python function | Derive open_amount: grand_total x (100 - per_billed) / 100 for a submitted Sales Order that is not Closed and is billed below 100%, else 0. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.open_sales_order_amount = sum(SalesOrder.open_amount)` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `SalesInvoiceItem.counts_as_billed = _invoice_line_counts_as_billed()` | formula | Python function | Derive counts_as_billed: 1 when the line's Sales Invoice is submitted and is not a return, else 0 (feeds the delivery line's billed quantity). | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNoteItem.billed_qty = sum(SalesInvoiceItem.qty) where counts_as_billed == 1` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNoteItem.unbilled_amount = _delivery_line_unbilled_amount()` | formula | Python function | Derive unbilled_amount: for a line with no Sales Order and no Sales Invoice link whose qty exceeds billed + returned qty, net_amount x (qty - billed - returned) / qty / note net_total x note grand_total; else 0. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNote.unbilled_line_total = sum(DeliveryNoteItem.unbilled_amount)` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNote.unbilled_amount = _delivery_note_unbilled_amount()` | formula | Python function | Derive unbilled_amount: the sum of the lines' unbilled amounts for a submitted Delivery Note that is not Closed or Stopped and has net_total above 0, else 0. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.unbilled_delivery_amount = sum(DeliveryNote.unbilled_amount)` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.outstanding = (ledger_balance or 0) + (open_sales_order_amount or 0) + (unbilled_delivery_amount or 0)` | formula | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.outstanding_ignoring_sales_orders = (ledger_balance or 0) + (unbilled_delivery_amount or 0)` | formula | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |

<details markdown>
<summary>Logic diagram: credit_check</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: credit_check](credit_check/logic_diagrams/logic_diagram_credit_check.svg)

</td>
<td width="35%">

**Rules**

1. `grand_total_share = _delivery_line_grand_total_share(row)` — Derive grand_total_share: line net_amount / note net_total x note grand_total (0 when the note's net_total is 0).<br>
2. `bypass_extra_amount = _delivery_note_bypass_extra_amount(row)` — Derive bypass_extra_amount: the note's grand_total if its net_total is 0; else the grand-total share of lines with no<br>
3. `unlinked_line_count = count(SalesInvoiceItem where sales_order_id, delivery_note_item_id)`<br>
4. `uninvoiced_share = sum(grand_total_share where sales_invoice_id)`<br>
5. `so_linked_uninvoiced_share = sum(grand_total_share where sales_invoice_id, sales_order_id)`<br>
6. `unlinked_line_count = count(DeliveryNoteItem where sales_order_id, sales_invoice_id)`<br>
7. `no_invoice_line_count = count(DeliveryNoteItem where sales_invoice_id)`<br>
1. The customer's own credit-limit row for that company, if its `credit_limit` is not zero.<br>
2. Otherwise the customer's Customer Group's row for that company, but only if that row's `bypass_credit_limit_check` is off.<br>
3. Otherwise the company's default `credit_limit`.<br>
1. Find the limit (section 2). If there is none, stop.<br>
2. Outstanding is section 3 (omitting part 2 if `ignore_open_sales_orders`), plus `extra_amount`.<br>
3. If the limit is above 0 and outstanding is strictly greater than the limit, the transaction is rejected with a message giving the customer, outstanding and limit. Outstanding equal to the limit is allowed.<br>
4. A user who holds the credit controller role (Accounts Settings) is not rejected. If no credit controller role is set, nobody is excused.

</td>
</tr></table>

</details>

<details markdown>
<summary>Logic diagram: outstanding_amount</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: outstanding_amount](outstanding_amount/logic_diagrams/logic_diagram_outstanding_amount.svg)

</td>
<td width="35%">

**Rules**

1. `amount = (debit or 0) - (credit or 0)`<br>
2. `outstanding = (ledger_balance or 0) + (open_sales_order_amount or 0) + (unbilled_delivery_amount or 0)`<br>
3. `outstanding_ignoring_sales_orders = (ledger_balance or 0) + (unbilled_delivery_amount or 0)`<br>
4. `open_amount = _sales_order_open_amount(row)` — Derive open_amount: grand_total x (100 - per_billed) / 100 for a submitted Sales Order that is not Closed and is billed below 100%, else 0.<br>
5. `counts_as_billed = _invoice_line_counts_as_billed(row)` — Derive counts_as_billed: 1 when the line's Sales Invoice is submitted and is not a return, else 0 (feeds the delivery line's billed quantity).<br>
6. `unbilled_amount = _delivery_line_unbilled_amount(row)` — Derive unbilled_amount: for a line with no Sales Order and no Sales Invoice link whose qty exceeds billed + returned qty,<br>
7. `unbilled_amount = _delivery_note_unbilled_amount(row)` — Derive unbilled_amount: the sum of the lines' unbilled amounts for a submitted Delivery Note that is not Closed or Stopped and has net_total above 0, else 0.<br>
8. `billed_qty = sum(qty where counts_as_billed)`<br>
9. `unbilled_line_total = sum(unbilled_amount)`<br>
10. `ledger_balance = sum(amount where is_cancelled)`<br>
11. `open_sales_order_amount = sum(open_amount)`<br>
12. `unbilled_delivery_amount = sum(unbilled_amount)`<br>
13. `each_class` → `_link_customer_company` (early) — LedgerEntry / SalesOrder / DeliveryNote / CustomerCreditLimit event: sets customer_company (the<br>
1. **Ledger balance**: the sum of `debit` minus the sum of `credit` over the customer's ledger entries for the company that are not cancelled.<br>
2. **Open Sales Orders** (omitted when the caller says to ignore Sales Orders): for each submitted Sales Order of the customer and company that is not Closed and has `per_billed` below 100: `grand total × (100 − per_billed) / 100`.<br>
3. **Delivered but not billed**: for each submitted Delivery Note of the customer and company that is not Closed or Stopped and has a net total above 0, and for each of its lines that has no link to a Sales Order and no link to a Sales Invoice, and whose quantity is greater than the billed quantity plus the returned quantity: `line net amount × (line quantity − billed quantity − returned quantity) / line quantity / note net total × note grand total`. Billed quantity is the quantity on submitted Sales Invoice lines that reference the delivery line, counting invoices that are not returns.

</td>
</tr></table>

</details>

#### §4 The credit check

Tests: ✅ 20 scenarios: 20 passed

```
Feature: Credit Check

`check(customer, company, ignore_open_sales_orders, extra_amount)`:
1. Find the limit (section 2). If there is none, stop.
2. Outstanding is section 3 (omitting part 2 if `ignore_open_sales_orders`), plus `extra_amount`.
3. If the limit is above 0 and outstanding is strictly greater than the limit, the transaction is rejected with a message giving the customer, outstanding and limit. Outstanding equal to the limit is allowed.
4. A user who holds the credit controller role (Accounts Settings) is not rejected. If no credit controller role is set, nobody is excused.

---
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `DeliveryNote.unlinked_line_count = count(DeliveryNoteItem) where sales_order_id is None and sales_invoice_id is None` | count | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote.no_invoice_line_count = count(DeliveryNoteItem) where sales_invoice_id is None` | count | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNoteItem.grand_total_share = _delivery_line_grand_total_share()` | formula | Python function | Derive grand_total_share: line net_amount / note net_total x note grand_total (0 when the note's net_total is 0). | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote.uninvoiced_share = sum(DeliveryNoteItem.grand_total_share) where sales_invoice_id is None` | sum | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote.so_linked_uninvoiced_share = sum(DeliveryNoteItem.grand_total_share) where sales_invoice_id is None and sales_order_id is not None` | sum | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote.bypass_extra_amount = _delivery_note_bypass_extra_amount()` | formula | Python function | Derive bypass_extra_amount: the note's grand_total if its net_total is 0; else the grand-total share of lines with no Sales Invoice link that have a Sales Order link - or of every such line while the note is a draft. | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `SalesInvoice.unlinked_line_count = count(SalesInvoiceItem) where sales_order_id is None and delivery_note_item_id is None` | count | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `SalesOrder: _sales_order_credit_check()` | commit_constraint | Python function | Derive (constraint) Sales Order credit check: a submitted, not Closed Sales Order - on submit, update after submit or reopen from Closed - is checked with check(customer, company) unless the customer's row bypasses the check. | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote: _delivery_note_credit_check()` | commit_constraint | Python function | Derive (constraint) Delivery Note credit check on submit (not a return, per_billed below 100): flag off - checked if a line has no SO and no SI link; flag on - checked if a line has no SI link, ignoring Sales Orders, plus bypass_extra_amount. | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `SalesInvoice: _sales_invoice_credit_check()` | commit_constraint | Python function | Derive (constraint) Sales Invoice credit check on submit (not a return, not opening): checked if the flag is on or a line has neither a Sales Order nor a Delivery Note link, with check(customer, company, ignore=flag). | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `JournalEntry: _journal_entry_credit_check()` | commit_constraint | Python function | Derive (constraint) Journal Entry credit check on submit: for each customer with a line debit above 0, check(customer, company, ignore=flag). | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `each_class.early_row_event → _link_customer_company()` | early_row_event | event (Python) | LedgerEntry / SalesOrder / DeliveryNote / CustomerCreditLimit event: sets customer_company (the per-customer, per-company outstanding bucket) from customer_id and company_id, creating the bucket on first use, so the Rule.sum rules below roll this row into the right customer and company. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `LedgerEntry.amount = (debit or 0) - (credit or 0)` | formula | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.ledger_balance = sum(LedgerEntry.amount) where is_cancelled != 1` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `SalesOrder.open_amount = _sales_order_open_amount()` | formula | Python function | Derive open_amount: grand_total x (100 - per_billed) / 100 for a submitted Sales Order that is not Closed and is billed below 100%, else 0. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.open_sales_order_amount = sum(SalesOrder.open_amount)` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `SalesInvoiceItem.counts_as_billed = _invoice_line_counts_as_billed()` | formula | Python function | Derive counts_as_billed: 1 when the line's Sales Invoice is submitted and is not a return, else 0 (feeds the delivery line's billed quantity). | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNoteItem.billed_qty = sum(SalesInvoiceItem.qty) where counts_as_billed == 1` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNoteItem.unbilled_amount = _delivery_line_unbilled_amount()` | formula | Python function | Derive unbilled_amount: for a line with no Sales Order and no Sales Invoice link whose qty exceeds billed + returned qty, net_amount x (qty - billed - returned) / qty / note net_total x note grand_total; else 0. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNote.unbilled_line_total = sum(DeliveryNoteItem.unbilled_amount)` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNote.unbilled_amount = _delivery_note_unbilled_amount()` | formula | Python function | Derive unbilled_amount: the sum of the lines' unbilled amounts for a submitted Delivery Note that is not Closed or Stopped and has net_total above 0, else 0. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.unbilled_delivery_amount = sum(DeliveryNote.unbilled_amount)` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.outstanding = (ledger_balance or 0) + (open_sales_order_amount or 0) + (unbilled_delivery_amount or 0)` | formula | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.outstanding_ignoring_sales_orders = (ledger_balance or 0) + (unbilled_delivery_amount or 0)` | formula | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |

<details markdown>
<summary>Logic diagram: credit_check</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: credit_check](credit_check/logic_diagrams/logic_diagram_credit_check.svg)

</td>
<td width="35%">

**Rules**

1. `grand_total_share = _delivery_line_grand_total_share(row)` — Derive grand_total_share: line net_amount / note net_total x note grand_total (0 when the note's net_total is 0).<br>
2. `bypass_extra_amount = _delivery_note_bypass_extra_amount(row)` — Derive bypass_extra_amount: the note's grand_total if its net_total is 0; else the grand-total share of lines with no<br>
3. `unlinked_line_count = count(SalesInvoiceItem where sales_order_id, delivery_note_item_id)`<br>
4. `uninvoiced_share = sum(grand_total_share where sales_invoice_id)`<br>
5. `so_linked_uninvoiced_share = sum(grand_total_share where sales_invoice_id, sales_order_id)`<br>
6. `unlinked_line_count = count(DeliveryNoteItem where sales_order_id, sales_invoice_id)`<br>
7. `no_invoice_line_count = count(DeliveryNoteItem where sales_invoice_id)`<br>
1. The customer's own credit-limit row for that company, if its `credit_limit` is not zero.<br>
2. Otherwise the customer's Customer Group's row for that company, but only if that row's `bypass_credit_limit_check` is off.<br>
3. Otherwise the company's default `credit_limit`.<br>
1. Find the limit (section 2). If there is none, stop.<br>
2. Outstanding is section 3 (omitting part 2 if `ignore_open_sales_orders`), plus `extra_amount`.<br>
3. If the limit is above 0 and outstanding is strictly greater than the limit, the transaction is rejected with a message giving the customer, outstanding and limit. Outstanding equal to the limit is allowed.<br>
4. A user who holds the credit controller role (Accounts Settings) is not rejected. If no credit controller role is set, nobody is excused.

</td>
</tr></table>

</details>

<details markdown>
<summary>Logic diagram: outstanding_amount</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: outstanding_amount](outstanding_amount/logic_diagrams/logic_diagram_outstanding_amount.svg)

</td>
<td width="35%">

**Rules**

1. `amount = (debit or 0) - (credit or 0)`<br>
2. `outstanding = (ledger_balance or 0) + (open_sales_order_amount or 0) + (unbilled_delivery_amount or 0)`<br>
3. `outstanding_ignoring_sales_orders = (ledger_balance or 0) + (unbilled_delivery_amount or 0)`<br>
4. `open_amount = _sales_order_open_amount(row)` — Derive open_amount: grand_total x (100 - per_billed) / 100 for a submitted Sales Order that is not Closed and is billed below 100%, else 0.<br>
5. `counts_as_billed = _invoice_line_counts_as_billed(row)` — Derive counts_as_billed: 1 when the line's Sales Invoice is submitted and is not a return, else 0 (feeds the delivery line's billed quantity).<br>
6. `unbilled_amount = _delivery_line_unbilled_amount(row)` — Derive unbilled_amount: for a line with no Sales Order and no Sales Invoice link whose qty exceeds billed + returned qty,<br>
7. `unbilled_amount = _delivery_note_unbilled_amount(row)` — Derive unbilled_amount: the sum of the lines' unbilled amounts for a submitted Delivery Note that is not Closed or Stopped and has net_total above 0, else 0.<br>
8. `billed_qty = sum(qty where counts_as_billed)`<br>
9. `unbilled_line_total = sum(unbilled_amount)`<br>
10. `ledger_balance = sum(amount where is_cancelled)`<br>
11. `open_sales_order_amount = sum(open_amount)`<br>
12. `unbilled_delivery_amount = sum(unbilled_amount)`<br>
13. `each_class` → `_link_customer_company` (early) — LedgerEntry / SalesOrder / DeliveryNote / CustomerCreditLimit event: sets customer_company (the<br>
1. **Ledger balance**: the sum of `debit` minus the sum of `credit` over the customer's ledger entries for the company that are not cancelled.<br>
2. **Open Sales Orders** (omitted when the caller says to ignore Sales Orders): for each submitted Sales Order of the customer and company that is not Closed and has `per_billed` below 100: `grand total × (100 − per_billed) / 100`.<br>
3. **Delivered but not billed**: for each submitted Delivery Note of the customer and company that is not Closed or Stopped and has a net total above 0, and for each of its lines that has no link to a Sales Order and no link to a Sales Invoice, and whose quantity is greater than the billed quantity plus the returned quantity: `line net amount × (line quantity − billed quantity − returned quantity) / line quantity / note net total × note grand total`. Billed quantity is the quantity on submitted Sales Invoice lines that reference the delivery line, counting invoices that are not returns.

</td>
</tr></table>

</details>

#### §5 Where the check runs

Tests: ✅ 17 scenarios: 17 passed

```
Feature: Credit Check On Documents

The customer's credit-limit row for the company is read for its `bypass_credit_limit_check` flag (off if there is no row).

* **Sales Order**: on submit, on update after submit, and when reopened from Closed. If the flag is on, no check is made. Otherwise `check(customer, company)`.
* **Delivery Note** (not a return; skipped when `per_billed` is 100): on submit.
  * Flag off: the check is made only if some line has neither a Sales Order nor a Sales Invoice link. `check(customer, company, ignore=false, extra=0)`.
  * Flag on: the check is made if some line has no Sales Invoice link. For each line with no Sales Invoice link, if the line has a Sales Order link or the note is a draft, add `line net amount / note net total × note grand total` to `extra`. If the note's net total is 0, `extra` is the note's grand total. `check(customer, company, ignore=true, extra)`.
* **Sales Invoice** (not a return, not an opening invoice): on submit. The check is made if the flag is on, or if some line has neither a Sales Order nor a Delivery Note link. `check(customer, company, ignore=flag)`.
* **Journal Entry**: on submit, for each customer that has a line with a debit above 0: `check(customer, company, ignore=flag)`.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `DeliveryNote.unlinked_line_count = count(DeliveryNoteItem) where sales_order_id is None and sales_invoice_id is None` | count | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote.no_invoice_line_count = count(DeliveryNoteItem) where sales_invoice_id is None` | count | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNoteItem.grand_total_share = _delivery_line_grand_total_share()` | formula | Python function | Derive grand_total_share: line net_amount / note net_total x note grand_total (0 when the note's net_total is 0). | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote.uninvoiced_share = sum(DeliveryNoteItem.grand_total_share) where sales_invoice_id is None` | sum | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote.so_linked_uninvoiced_share = sum(DeliveryNoteItem.grand_total_share) where sales_invoice_id is None and sales_order_id is not None` | sum | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote.bypass_extra_amount = _delivery_note_bypass_extra_amount()` | formula | Python function | Derive bypass_extra_amount: the note's grand_total if its net_total is 0; else the grand-total share of lines with no Sales Invoice link that have a Sales Order link - or of every such line while the note is a draft. | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `SalesInvoice.unlinked_line_count = count(SalesInvoiceItem) where sales_order_id is None and delivery_note_item_id is None` | count | declarative |  | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `SalesOrder: _sales_order_credit_check()` | commit_constraint | Python function | Derive (constraint) Sales Order credit check: a submitted, not Closed Sales Order - on submit, update after submit or reopen from Closed - is checked with check(customer, company) unless the customer's row bypasses the check. | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `DeliveryNote: _delivery_note_credit_check()` | commit_constraint | Python function | Derive (constraint) Delivery Note credit check on submit (not a return, per_billed below 100): flag off - checked if a line has no SO and no SI link; flag on - checked if a line has no SI link, ignoring Sales Orders, plus bypass_extra_amount. | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `SalesInvoice: _sales_invoice_credit_check()` | commit_constraint | Python function | Derive (constraint) Sales Invoice credit check on submit (not a return, not opening): checked if the flag is on or a line has neither a Sales Order nor a Delivery Note link, with check(customer, company, ignore=flag). | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `JournalEntry: _journal_entry_credit_check()` | commit_constraint | Python function | Derive (constraint) Journal Entry credit check on submit: for each customer with a line debit above 0, check(customer, company, ignore=flag). | [credit_check.py](../../logic/logic_discovery/credit_check.py) |
| `each_class.early_row_event → _link_customer_company()` | early_row_event | event (Python) | LedgerEntry / SalesOrder / DeliveryNote / CustomerCreditLimit event: sets customer_company (the per-customer, per-company outstanding bucket) from customer_id and company_id, creating the bucket on first use, so the Rule.sum rules below roll this row into the right customer and company. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `LedgerEntry.amount = (debit or 0) - (credit or 0)` | formula | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.ledger_balance = sum(LedgerEntry.amount) where is_cancelled != 1` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `SalesOrder.open_amount = _sales_order_open_amount()` | formula | Python function | Derive open_amount: grand_total x (100 - per_billed) / 100 for a submitted Sales Order that is not Closed and is billed below 100%, else 0. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.open_sales_order_amount = sum(SalesOrder.open_amount)` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `SalesInvoiceItem.counts_as_billed = _invoice_line_counts_as_billed()` | formula | Python function | Derive counts_as_billed: 1 when the line's Sales Invoice is submitted and is not a return, else 0 (feeds the delivery line's billed quantity). | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNoteItem.billed_qty = sum(SalesInvoiceItem.qty) where counts_as_billed == 1` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNoteItem.unbilled_amount = _delivery_line_unbilled_amount()` | formula | Python function | Derive unbilled_amount: for a line with no Sales Order and no Sales Invoice link whose qty exceeds billed + returned qty, net_amount x (qty - billed - returned) / qty / note net_total x note grand_total; else 0. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNote.unbilled_line_total = sum(DeliveryNoteItem.unbilled_amount)` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNote.unbilled_amount = _delivery_note_unbilled_amount()` | formula | Python function | Derive unbilled_amount: the sum of the lines' unbilled amounts for a submitted Delivery Note that is not Closed or Stopped and has net_total above 0, else 0. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.unbilled_delivery_amount = sum(DeliveryNote.unbilled_amount)` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.outstanding = (ledger_balance or 0) + (open_sales_order_amount or 0) + (unbilled_delivery_amount or 0)` | formula | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.outstanding_ignoring_sales_orders = (ledger_balance or 0) + (unbilled_delivery_amount or 0)` | formula | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |

<details markdown>
<summary>Logic diagram: credit_check</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: credit_check](credit_check/logic_diagrams/logic_diagram_credit_check.svg)

</td>
<td width="35%">

**Rules**

1. `grand_total_share = _delivery_line_grand_total_share(row)` — Derive grand_total_share: line net_amount / note net_total x note grand_total (0 when the note's net_total is 0).<br>
2. `bypass_extra_amount = _delivery_note_bypass_extra_amount(row)` — Derive bypass_extra_amount: the note's grand_total if its net_total is 0; else the grand-total share of lines with no<br>
3. `unlinked_line_count = count(SalesInvoiceItem where sales_order_id, delivery_note_item_id)`<br>
4. `uninvoiced_share = sum(grand_total_share where sales_invoice_id)`<br>
5. `so_linked_uninvoiced_share = sum(grand_total_share where sales_invoice_id, sales_order_id)`<br>
6. `unlinked_line_count = count(DeliveryNoteItem where sales_order_id, sales_invoice_id)`<br>
7. `no_invoice_line_count = count(DeliveryNoteItem where sales_invoice_id)`<br>
1. The customer's own credit-limit row for that company, if its `credit_limit` is not zero.<br>
2. Otherwise the customer's Customer Group's row for that company, but only if that row's `bypass_credit_limit_check` is off.<br>
3. Otherwise the company's default `credit_limit`.<br>
1. Find the limit (section 2). If there is none, stop.<br>
2. Outstanding is section 3 (omitting part 2 if `ignore_open_sales_orders`), plus `extra_amount`.<br>
3. If the limit is above 0 and outstanding is strictly greater than the limit, the transaction is rejected with a message giving the customer, outstanding and limit. Outstanding equal to the limit is allowed.<br>
4. A user who holds the credit controller role (Accounts Settings) is not rejected. If no credit controller role is set, nobody is excused.

</td>
</tr></table>

</details>

<details markdown>
<summary>Logic diagram: outstanding_amount</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: outstanding_amount](outstanding_amount/logic_diagrams/logic_diagram_outstanding_amount.svg)

</td>
<td width="35%">

**Rules**

1. `amount = (debit or 0) - (credit or 0)`<br>
2. `outstanding = (ledger_balance or 0) + (open_sales_order_amount or 0) + (unbilled_delivery_amount or 0)`<br>
3. `outstanding_ignoring_sales_orders = (ledger_balance or 0) + (unbilled_delivery_amount or 0)`<br>
4. `open_amount = _sales_order_open_amount(row)` — Derive open_amount: grand_total x (100 - per_billed) / 100 for a submitted Sales Order that is not Closed and is billed below 100%, else 0.<br>
5. `counts_as_billed = _invoice_line_counts_as_billed(row)` — Derive counts_as_billed: 1 when the line's Sales Invoice is submitted and is not a return, else 0 (feeds the delivery line's billed quantity).<br>
6. `unbilled_amount = _delivery_line_unbilled_amount(row)` — Derive unbilled_amount: for a line with no Sales Order and no Sales Invoice link whose qty exceeds billed + returned qty,<br>
7. `unbilled_amount = _delivery_note_unbilled_amount(row)` — Derive unbilled_amount: the sum of the lines' unbilled amounts for a submitted Delivery Note that is not Closed or Stopped and has net_total above 0, else 0.<br>
8. `billed_qty = sum(qty where counts_as_billed)`<br>
9. `unbilled_line_total = sum(unbilled_amount)`<br>
10. `ledger_balance = sum(amount where is_cancelled)`<br>
11. `open_sales_order_amount = sum(open_amount)`<br>
12. `unbilled_delivery_amount = sum(unbilled_amount)`<br>
13. `each_class` → `_link_customer_company` (early) — LedgerEntry / SalesOrder / DeliveryNote / CustomerCreditLimit event: sets customer_company (the<br>
1. **Ledger balance**: the sum of `debit` minus the sum of `credit` over the customer's ledger entries for the company that are not cancelled.<br>
2. **Open Sales Orders** (omitted when the caller says to ignore Sales Orders): for each submitted Sales Order of the customer and company that is not Closed and has `per_billed` below 100: `grand total × (100 − per_billed) / 100`.<br>
3. **Delivered but not billed**: for each submitted Delivery Note of the customer and company that is not Closed or Stopped and has a net total above 0, and for each of its lines that has no link to a Sales Order and no link to a Sales Invoice, and whose quantity is greater than the billed quantity plus the returned quantity: `line net amount × (line quantity − billed quantity − returned quantity) / line quantity / note net total × note grand total`. Billed quantity is the quantity on submitted Sales Invoice lines that reference the delivery line, counting invoices that are not returns.

</td>
</tr></table>

</details>

#### §6 Maintaining limits

Tests: ✅ 9 scenarios: 9 passed

```
Feature: Credit Limit Maintenance

* A Customer or Customer Group with two credit-limit rows for the same company is rejected.
* When a Customer's credit-limit rows change, each row with a non-zero `credit_limit` must be at least the customer's current outstanding for that company (with Sales Orders ignored when that row's flag is on). Otherwise the change is rejected. A row with a zero limit is allowed.
* **Copy from group**: an action on a Customer replaces its credit-limit rows with copies of its Customer Group's rows (company, `credit_limit`, flag).
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `CustomerCreditLimit: _customer_row_unique()` | constraint | Python function | Derive (constraint) CustomerCreditLimit uniqueness: a customer has at most one credit-limit row per company. | [credit_limit_maintenance.py](../../logic/logic_discovery/credit_limit_maintenance.py) |
| `CustomerGroupCreditLimit: _group_row_unique()` | constraint | Python function | Derive (constraint) CustomerGroupCreditLimit uniqueness: a customer group has at most one credit-limit row per company. | [credit_limit_maintenance.py](../../logic/logic_discovery/credit_limit_maintenance.py) |
| `CustomerCreditLimit: _limit_covers_outstanding()` | constraint | Python function | Derive (constraint) CustomerCreditLimit maintenance: when the row is inserted or its limit, flag, customer or company changes, a non-zero credit_limit must be at least the customer's current outstanding for the company (Sales Orders ignored when the row's flag is on); a zero limit is allowed. | [credit_limit_maintenance.py](../../logic/logic_discovery/credit_limit_maintenance.py) |
| `CustomerCompany.customer_credit_limit = sum(CustomerCreditLimit.credit_limit)` | sum | declarative |  | [credit_limit_maintenance.py](../../logic/logic_discovery/credit_limit_maintenance.py) |
| `CustomerCompany.bypass_credit_limit_check = sum(CustomerCreditLimit.bypass_credit_limit_check)` | sum | declarative |  | [credit_limit_maintenance.py](../../logic/logic_discovery/credit_limit_maintenance.py) |
| `copy_credit_limits_from_group.py` | module |  | Feature: Credit Limit Maintenance | [copy_credit_limits_from_group.py](../../api/api_discovery/copy_credit_limits_from_group.py) |
| `each_class.early_row_event → _link_customer_company()` | early_row_event | event (Python) | LedgerEntry / SalesOrder / DeliveryNote / CustomerCreditLimit event: sets customer_company (the per-customer, per-company outstanding bucket) from customer_id and company_id, creating the bucket on first use, so the Rule.sum rules below roll this row into the right customer and company. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `LedgerEntry.amount = (debit or 0) - (credit or 0)` | formula | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.ledger_balance = sum(LedgerEntry.amount) where is_cancelled != 1` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `SalesOrder.open_amount = _sales_order_open_amount()` | formula | Python function | Derive open_amount: grand_total x (100 - per_billed) / 100 for a submitted Sales Order that is not Closed and is billed below 100%, else 0. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.open_sales_order_amount = sum(SalesOrder.open_amount)` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `SalesInvoiceItem.counts_as_billed = _invoice_line_counts_as_billed()` | formula | Python function | Derive counts_as_billed: 1 when the line's Sales Invoice is submitted and is not a return, else 0 (feeds the delivery line's billed quantity). | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNoteItem.billed_qty = sum(SalesInvoiceItem.qty) where counts_as_billed == 1` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNoteItem.unbilled_amount = _delivery_line_unbilled_amount()` | formula | Python function | Derive unbilled_amount: for a line with no Sales Order and no Sales Invoice link whose qty exceeds billed + returned qty, net_amount x (qty - billed - returned) / qty / note net_total x note grand_total; else 0. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNote.unbilled_line_total = sum(DeliveryNoteItem.unbilled_amount)` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `DeliveryNote.unbilled_amount = _delivery_note_unbilled_amount()` | formula | Python function | Derive unbilled_amount: the sum of the lines' unbilled amounts for a submitted Delivery Note that is not Closed or Stopped and has net_total above 0, else 0. | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.unbilled_delivery_amount = sum(DeliveryNote.unbilled_amount)` | sum | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.outstanding = (ledger_balance or 0) + (open_sales_order_amount or 0) + (unbilled_delivery_amount or 0)` | formula | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |
| `CustomerCompany.outstanding_ignoring_sales_orders = (ledger_balance or 0) + (unbilled_delivery_amount or 0)` | formula | declarative |  | [outstanding_amount.py](../../logic/logic_discovery/outstanding_amount.py) |

<details markdown>
<summary>Logic diagram: credit_limit_maintenance</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: credit_limit_maintenance](credit_limit_maintenance/logic_diagrams/logic_diagram_credit_limit_maintenance.svg)

</td>
<td width="35%">

**Rules**

1. `customer_credit_limit = sum(credit_limit)`<br>
2. `bypass_credit_limit_check = sum(bypass_credit_limit_check)`<br>
3. constraint: `CustomerCreditLimit`<br>
4. constraint: `CustomerGroupCreditLimit`

</td>
</tr></table>

</details>

<details markdown>
<summary>Logic diagram: outstanding_amount</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: outstanding_amount](outstanding_amount/logic_diagrams/logic_diagram_outstanding_amount.svg)

</td>
<td width="35%">

**Rules**

1. `amount = (debit or 0) - (credit or 0)`<br>
2. `outstanding = (ledger_balance or 0) + (open_sales_order_amount or 0) + (unbilled_delivery_amount or 0)`<br>
3. `outstanding_ignoring_sales_orders = (ledger_balance or 0) + (unbilled_delivery_amount or 0)`<br>
4. `open_amount = _sales_order_open_amount(row)` — Derive open_amount: grand_total x (100 - per_billed) / 100 for a submitted Sales Order that is not Closed and is billed below 100%, else 0.<br>
5. `counts_as_billed = _invoice_line_counts_as_billed(row)` — Derive counts_as_billed: 1 when the line's Sales Invoice is submitted and is not a return, else 0 (feeds the delivery line's billed quantity).<br>
6. `unbilled_amount = _delivery_line_unbilled_amount(row)` — Derive unbilled_amount: for a line with no Sales Order and no Sales Invoice link whose qty exceeds billed + returned qty,<br>
7. `unbilled_amount = _delivery_note_unbilled_amount(row)` — Derive unbilled_amount: the sum of the lines' unbilled amounts for a submitted Delivery Note that is not Closed or Stopped and has net_total above 0, else 0.<br>
8. `billed_qty = sum(qty where counts_as_billed)`<br>
9. `unbilled_line_total = sum(unbilled_amount)`<br>
10. `ledger_balance = sum(amount where is_cancelled)`<br>
11. `open_sales_order_amount = sum(open_amount)`<br>
12. `unbilled_delivery_amount = sum(unbilled_amount)`<br>
13. `each_class` → `_link_customer_company` (early) — LedgerEntry / SalesOrder / DeliveryNote / CustomerCreditLimit event: sets customer_company (the<br>
1. **Ledger balance**: the sum of `debit` minus the sum of `credit` over the customer's ledger entries for the company that are not cancelled.<br>
2. **Open Sales Orders** (omitted when the caller says to ignore Sales Orders): for each submitted Sales Order of the customer and company that is not Closed and has `per_billed` below 100: `grand total × (100 − per_billed) / 100`.<br>
3. **Delivered but not billed**: for each submitted Delivery Note of the customer and company that is not Closed or Stopped and has a net total above 0, and for each of its lines that has no link to a Sales Order and no link to a Sales Invoice, and whose quantity is greater than the billed quantity plus the returned quantity: `line net amount × (line quantity − billed quantity − returned quantity) / line quantity / note net total × note grand total`. Billed quantity is the quantity on submitted Sales Invoice lines that reference the delivery line, counting invoices that are not returns.

</td>
</tr></table>

</details>

#### Rules not traced to a requirement

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `SalesInvoice.early_row_event → _post_sales_invoice()` | early_row_event | event (Python) | SalesInvoice event: on submit posts one LedgerEntry for the customer and company - a debit of grand_total, or a credit for a return - and on cancel sets is_cancelled on the entries it posted (early, so the posting is in outstanding before the credit check). | [ledger_posting.py](../../logic/logic_discovery/ledger_posting.py) |
| `JournalEntry.early_row_event → _post_journal_entry()` | early_row_event | event (Python) | JournalEntry event: on submit posts one LedgerEntry per customer line (party_type Customer) with the line's debit and credit, and on cancel sets is_cancelled on the entries those lines posted. | [ledger_posting.py](../../logic/logic_discovery/ledger_posting.py) |


&nbsp;
&nbsp;

## Data Model

The tables the rules run over. Derived columns (in italics) are computed by rules — no code writes them. Tinted groups are the subtypes.

![db diagram](db_diagram.generated.svg)

_Generated from `docs/db.dbml` (parents above children; shaded rows are derived by rules). To use your own layout, save it as `docs/db_diagram.png`._



&nbsp;

### Derived columns


<details markdown>
<summary>Show the 21 derived columns and their rules</summary>

| Table | Column | Rule | Definition |
|---|---|---|---|
| DeliveryNote | unlinked_line_count | count | `DeliveryNote.unlinked_line_count = count(DeliveryNoteItem) where sales_order_id is None and sales_invoice_id is None` |
| DeliveryNote | no_invoice_line_count | count | `DeliveryNote.no_invoice_line_count = count(DeliveryNoteItem) where sales_invoice_id is None` |
| DeliveryNoteItem | grand_total_share | formula | `DeliveryNoteItem.grand_total_share = _delivery_line_grand_total_share()` |
| DeliveryNote | uninvoiced_share | sum | `DeliveryNote.uninvoiced_share = sum(DeliveryNoteItem.grand_total_share) where sales_invoice_id is None` |
| DeliveryNote | so_linked_uninvoiced_share | sum | `DeliveryNote.so_linked_uninvoiced_share = sum(DeliveryNoteItem.grand_total_share) where sales_invoice_id is None and sales_order_id is not None` |
| DeliveryNote | bypass_extra_amount | formula | `DeliveryNote.bypass_extra_amount = _delivery_note_bypass_extra_amount()` |
| SalesInvoice | unlinked_line_count | count | `SalesInvoice.unlinked_line_count = count(SalesInvoiceItem) where sales_order_id is None and delivery_note_item_id is None` |
| CustomerCompany | customer_credit_limit | sum | `CustomerCompany.customer_credit_limit = sum(CustomerCreditLimit.credit_limit)` |
| CustomerCompany | bypass_credit_limit_check | sum | `CustomerCompany.bypass_credit_limit_check = sum(CustomerCreditLimit.bypass_credit_limit_check)` |
| LedgerEntry | amount | formula | `LedgerEntry.amount = (debit or 0) - (credit or 0)` |
| CustomerCompany | ledger_balance | sum | `CustomerCompany.ledger_balance = sum(LedgerEntry.amount) where is_cancelled != 1` |
| SalesOrder | open_amount | formula | `SalesOrder.open_amount = _sales_order_open_amount()` |
| CustomerCompany | open_sales_order_amount | sum | `CustomerCompany.open_sales_order_amount = sum(SalesOrder.open_amount)` |
| SalesInvoiceItem | counts_as_billed | formula | `SalesInvoiceItem.counts_as_billed = _invoice_line_counts_as_billed()` |
| DeliveryNoteItem | billed_qty | sum | `DeliveryNoteItem.billed_qty = sum(SalesInvoiceItem.qty) where counts_as_billed == 1` |
| DeliveryNoteItem | unbilled_amount | formula | `DeliveryNoteItem.unbilled_amount = _delivery_line_unbilled_amount()` |
| DeliveryNote | unbilled_line_total | sum | `DeliveryNote.unbilled_line_total = sum(DeliveryNoteItem.unbilled_amount)` |
| DeliveryNote | unbilled_amount | formula | `DeliveryNote.unbilled_amount = _delivery_note_unbilled_amount()` |
| CustomerCompany | unbilled_delivery_amount | sum | `CustomerCompany.unbilled_delivery_amount = sum(DeliveryNote.unbilled_amount)` |
| CustomerCompany | outstanding | formula | `CustomerCompany.outstanding = (ledger_balance or 0) + (open_sales_order_amount or 0) + (unbilled_delivery_amount or 0)` |
| CustomerCompany | outstanding_ignoring_sales_orders | formula | `CustomerCompany.outstanding_ignoring_sales_orders = (ledger_balance or 0) + (unbilled_delivery_amount or 0)` |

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

No Kafka topics or custom API endpoints found.


&nbsp;
&nbsp;

## Tests and Results

**✅ 52 scenarios: 52 passed, 0 failed; took 2.2 s** (from the last run, `logs/behave.log`).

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
- Credit Limit Lookup
- Credit Check
- Credit Check On Documents
- Credit Limit Maintenance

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
<summary>Show the 52 scenarios, each with the rules it ran and its logic log</summary>


&nbsp;
&nbsp;

### Feature: Credit Check  
  Background:   # features/credit_check.feature:3  

&nbsp;
&nbsp;

#### Scenario: Ledger entries roll up to the ledger balance ✅ (0.07 s)
&emsp;  Scenario: Ledger entries roll up to the ledger balance  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a ledger entry with debit 300 and credit 50 is posted for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the ledger_balance for "Alice" at "Acme" is 250  
&emsp;&emsp;    When the ledger entry debit is changed to 400  
&emsp;&emsp;    Then the ledger_balance for "Alice" at "Acme" is 350  
&emsp;&emsp;    And the outstanding for "Alice" at "Acme" is 350  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Ledger entries roll up to the ledger balance
```
  CustomerCompany  
    1. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    2. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  LedgerEntry  
    4. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    5. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Ledger entries roll up to the ledger balance (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e6e8950) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,434 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 151, company_id: 112, customer_company_id: None, debit: 300, credit: 50, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70cf70  session: 0x10e6e8950  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,434 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 151, company_id: 112, customer_company_id: None, debit: 300, credit: 50, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70cf70  session: 0x10e6e8950  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,434 - logic_logger - INFO
..LedgerEntry[None] {created CustomerCompany 109 for customer 151 / company 112} id: None, customer_id: 151, company_id: 112, customer_company_id: None, debit: 300, credit: 50, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70cf70  session: 0x10e6e8950  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,436 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 151, company_id: 112, customer_company_id: 109, debit: 300, credit: 50, is_cancelled: 0, amount: 250, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70cf70  session: 0x10e6e8950  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,436 - logic_logger - INFO
....CustomerCompany[109] {Update - Adjusting customer_company: ledger_balance} id: 109, customer_id: 151, company_id: 112, ledger_balance:  [0.00-->] 250.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70c7e0  session: 0x10e6e8950  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,436 - logic_logger - INFO
....CustomerCompany[109] {Formula outstanding} id: 109, customer_id: 151, company_id: 112, ledger_balance:  [0.00-->] 250.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 250.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70c7e0  session: 0x10e6e8950  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,436 - logic_logger - INFO
....CustomerCompany[109] {Formula outstanding_ignoring_sales_orders} id: 109, customer_id: 151, company_id: 112, ledger_balance:  [0.00-->] 250.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 250.00, outstanding_ignoring_sales_orders:  [0.00-->] 250.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70c7e0  session: 0x10e6e8950  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,436 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e6e8950)   										 - 2026-12-15 07:24:24,437 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e6e8950)   										 - 2026-12-15 07:24:24,438 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b16a0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,447 - logic_logger - INFO
..LedgerEntry[63] {Update - client} id: 63, customer_id: 151, company_id: 112, customer_company_id: 109, debit:  [300.00-->] 400, credit: 50.00, is_cancelled: 0, amount: 250.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70c730  session: 0x10f5b16a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,447 - logic_logger - INFO
..LedgerEntry[63] {Formula amount} id: 63, customer_id: 151, company_id: 112, customer_company_id: 109, debit:  [300.00-->] 400, credit: 50.00, is_cancelled: 0, amount:  [250.00-->] 350.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70c730  session: 0x10f5b16a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,447 - logic_logger - INFO
....CustomerCompany[109] {Update - Adjusting customer_company: ledger_balance} id: 109, customer_id: 151, company_id: 112, ledger_balance:  [250.00-->] 350.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 250.00, outstanding_ignoring_sales_orders: 250.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d180  session: 0x10f5b16a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,447 - logic_logger - INFO
....CustomerCompany[109] {Formula outstanding} id: 109, customer_id: 151, company_id: 112, ledger_balance:  [250.00-->] 350.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [250.00-->] 350.00, outstanding_ignoring_sales_orders: 250.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d180  session: 0x10f5b16a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,448 - logic_logger - INFO
....CustomerCompany[109] {Formula outstanding_ignoring_sales_orders} id: 109, customer_id: 151, company_id: 112, ledger_balance:  [250.00-->] 350.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [250.00-->] 350.00, outstanding_ignoring_sales_orders:  [250.00-->] 350.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d180  session: 0x10f5b16a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,448 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b16a0)   										 - 2026-12-15 07:24:24,448 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b16a0)   										 - 2026-12-15 07:24:24,448 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancelled ledger entry leaves and re-enters the balance ✅ (0.06 s)
&emsp;  Scenario: Cancelled ledger entry leaves and re-enters the balance  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a ledger entry with debit 300 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And the ledger entry is cancelled  
&emsp;&emsp;    Then the ledger_balance for "Alice" at "Acme" is 0  
&emsp;&emsp;    When the ledger entry is uncancelled  
&emsp;&emsp;    Then the ledger_balance for "Alice" at "Acme" is 300  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Cancelled ledger entry leaves and re-enters the balance
```
  CustomerCompany  
    1. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    2. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  LedgerEntry  
    4. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    5. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Cancelled ledger entry leaves and re-enters the balance (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b29c0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,475 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 153, company_id: 113, customer_company_id: None, debit: 300, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d2e0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,475 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 153, company_id: 113, customer_company_id: None, debit: 300, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d2e0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,475 - logic_logger - INFO
..LedgerEntry[None] {created CustomerCompany 110 for customer 153 / company 113} id: None, customer_id: 153, company_id: 113, customer_company_id: None, debit: 300, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d2e0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,476 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 153, company_id: 113, customer_company_id: 110, debit: 300, credit: 0, is_cancelled: 0, amount: 300, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d2e0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,476 - logic_logger - INFO
....CustomerCompany[110] {Update - Adjusting customer_company: ledger_balance} id: 110, customer_id: 153, company_id: 113, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d440  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,476 - logic_logger - INFO
....CustomerCompany[110] {Formula outstanding} id: 110, customer_id: 153, company_id: 113, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d440  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,476 - logic_logger - INFO
....CustomerCompany[110] {Formula outstanding_ignoring_sales_orders} id: 110, customer_id: 153, company_id: 113, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders:  [0.00-->] 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d440  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,476 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b29c0)   										 - 2026-12-15 07:24:24,476 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b29c0)   										 - 2026-12-15 07:24:24,477 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2be0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,480 - logic_logger - INFO
..LedgerEntry[64] {Update - client} id: 64, customer_id: 153, company_id: 113, customer_company_id: 110, debit: 300.00, credit: 0.00, is_cancelled:  [0-->] 1, amount: 300.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,480 - logic_logger - INFO
..LedgerEntry[64] {Prune Formula: amount [['debit', 'credit']]} id: 64, customer_id: 153, company_id: 113, customer_company_id: 110, debit: 300.00, credit: 0.00, is_cancelled:  [0-->] 1, amount: 300.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,481 - logic_logger - INFO
....CustomerCompany[110] {Update - Adjusting customer_company: ledger_balance} id: 110, customer_id: 153, company_id: 113, ledger_balance:  [300.00-->] 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 300.00, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,481 - logic_logger - INFO
....CustomerCompany[110] {Formula outstanding} id: 110, customer_id: 153, company_id: 113, ledger_balance:  [300.00-->] 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [300.00-->] 0, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,481 - logic_logger - INFO
....CustomerCompany[110] {Formula outstanding_ignoring_sales_orders} id: 110, customer_id: 153, company_id: 113, ledger_balance:  [300.00-->] 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [300.00-->] 0, outstanding_ignoring_sales_orders:  [300.00-->] 0, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,481 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2be0)   										 - 2026-12-15 07:24:24,481 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2be0)   										 - 2026-12-15 07:24:24,482 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2e00) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,488 - logic_logger - INFO
..LedgerEntry[64] {Update - client} id: 64, customer_id: 153, company_id: 113, customer_company_id: 110, debit: 300.00, credit: 0.00, is_cancelled:  [1-->] 0, amount: 300.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d020  session: 0x10f5b2e00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,488 - logic_logger - INFO
..LedgerEntry[64] {Prune Formula: amount [['debit', 'credit']]} id: 64, customer_id: 153, company_id: 113, customer_company_id: 110, debit: 300.00, credit: 0.00, is_cancelled:  [1-->] 0, amount: 300.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d020  session: 0x10f5b2e00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,489 - logic_logger - INFO
....CustomerCompany[110] {Update - Adjusting customer_company: ledger_balance} id: 110, customer_id: 153, company_id: 113, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70c730  session: 0x10f5b2e00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,489 - logic_logger - INFO
....CustomerCompany[110] {Formula outstanding} id: 110, customer_id: 153, company_id: 113, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70c730  session: 0x10f5b2e00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,489 - logic_logger - INFO
....CustomerCompany[110] {Formula outstanding_ignoring_sales_orders} id: 110, customer_id: 153, company_id: 113, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders:  [0.00-->] 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70c730  session: 0x10f5b2e00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,489 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2e00)   										 - 2026-12-15 07:24:24,489 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2e00)   										 - 2026-12-15 07:24:24,490 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleted ledger entry leaves the balance ✅ (0.03 s)
&emsp;  Scenario: Deleted ledger entry leaves the balance  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a ledger entry with debit 300 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And the ledger entry is deleted  
&emsp;&emsp;    Then the ledger_balance for "Alice" at "Acme" is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleted ledger entry leaves the balance
```
  CustomerCompany  
    1. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    2. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  LedgerEntry  
    4. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    5. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Deleted ledger entry leaves the balance (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b1d00) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,529 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 155, company_id: 114, customer_company_id: None, debit: 300, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,529 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 155, company_id: 114, customer_company_id: None, debit: 300, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,529 - logic_logger - INFO
..LedgerEntry[None] {created CustomerCompany 111 for customer 155 / company 114} id: None, customer_id: 155, company_id: 114, customer_company_id: None, debit: 300, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,530 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 155, company_id: 114, customer_company_id: 111, debit: 300, credit: 0, is_cancelled: 0, amount: 300, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,530 - logic_logger - INFO
....CustomerCompany[111] {Update - Adjusting customer_company: ledger_balance} id: 111, customer_id: 155, company_id: 114, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,530 - logic_logger - INFO
....CustomerCompany[111] {Formula outstanding} id: 111, customer_id: 155, company_id: 114, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,530 - logic_logger - INFO
....CustomerCompany[111] {Formula outstanding_ignoring_sales_orders} id: 111, customer_id: 155, company_id: 114, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders:  [0.00-->] 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,531 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1d00)   										 - 2026-12-15 07:24:24,531 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1d00)   										 - 2026-12-15 07:24:24,531 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b16a0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,535 - logic_logger - INFO
..LedgerEntry[65] {Delete - client} id: 65, customer_id: 155, company_id: 114, customer_company_id: 111, debit: 300.00, credit: 0.00, is_cancelled: 0, amount: 300.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d180  session: 0x10f5b16a0  ins_upd_dlt: dlt, initial: dlt - 2026-12-15 07:24:24,535 - logic_logger - INFO
....CustomerCompany[111] {Update - Adjusting customer_company: ledger_balance} id: 111, customer_id: 155, company_id: 114, ledger_balance:  [300.00-->] 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 300.00, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d2e0  session: 0x10f5b16a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,535 - logic_logger - INFO
....CustomerCompany[111] {Formula outstanding} id: 111, customer_id: 155, company_id: 114, ledger_balance:  [300.00-->] 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [300.00-->] 0, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d2e0  session: 0x10f5b16a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,535 - logic_logger - INFO
....CustomerCompany[111] {Formula outstanding_ignoring_sales_orders} id: 111, customer_id: 155, company_id: 114, ledger_balance:  [300.00-->] 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [300.00-->] 0, outstanding_ignoring_sales_orders:  [300.00-->] 0, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d2e0  session: 0x10f5b16a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,535 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b16a0)   										 - 2026-12-15 07:24:24,535 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b16a0)   										 - 2026-12-15 07:24:24,536 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Ledger entry moved to another customer adjusts both ✅ (0.03 s)
&emsp;  Scenario: Ledger entry moved to another customer adjusts both  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a ledger entry with debit 300 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And the ledger entry is moved to customer "Bob"  
&emsp;&emsp;    Then the ledger_balance for "Alice" at "Acme" is 0  
&emsp;&emsp;    And the ledger_balance for "Bob" at "Acme" is 300  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Ledger entry moved to another customer adjusts both
```
  CustomerCompany  
    1. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    2. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  LedgerEntry  
    4. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    5. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Ledger entry moved to another customer adjusts both (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b1d00) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,556 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 157, company_id: 115, customer_company_id: None, debit: 300, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,556 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 157, company_id: 115, customer_company_id: None, debit: 300, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,556 - logic_logger - INFO
..LedgerEntry[None] {created CustomerCompany 112 for customer 157 / company 115} id: None, customer_id: 157, company_id: 115, customer_company_id: None, debit: 300, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,557 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 157, company_id: 115, customer_company_id: 112, debit: 300, credit: 0, is_cancelled: 0, amount: 300, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,557 - logic_logger - INFO
....CustomerCompany[112] {Update - Adjusting customer_company: ledger_balance} id: 112, customer_id: 157, company_id: 115, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,557 - logic_logger - INFO
....CustomerCompany[112] {Formula outstanding} id: 112, customer_id: 157, company_id: 115, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,557 - logic_logger - INFO
....CustomerCompany[112] {Formula outstanding_ignoring_sales_orders} id: 112, customer_id: 157, company_id: 115, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders:  [0.00-->] 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,557 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1d00)   										 - 2026-12-15 07:24:24,558 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1d00)   										 - 2026-12-15 07:24:24,558 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2be0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,562 - logic_logger - INFO
..LedgerEntry[66] {Update - client} id: 66, customer_id:  [157-->] 158, company_id: 115, customer_company_id: 112, debit: 300.00, credit: 0.00, is_cancelled: 0, amount: 300.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70cb50  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,562 - logic_logger - INFO
..LedgerEntry[66] {created CustomerCompany 113 for customer 158 / company 115} id: 66, customer_id:  [157-->] 158, company_id: 115, customer_company_id: 112, debit: 300.00, credit: 0.00, is_cancelled: 0, amount: 300.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70cb50  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,562 - logic_logger - INFO
..LedgerEntry[66] {Prune Formula: amount [['debit', 'credit']]} id: 66, customer_id:  [157-->] 158, company_id: 115, customer_company_id:  [112-->] 113, debit: 300.00, credit: 0.00, is_cancelled: 0, amount: 300.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70cb50  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,563 - logic_logger - INFO
....CustomerCompany[113] {Update - Adjusting customer_company: ledger_balance, ledger_balance} id: 113, customer_id: 158, company_id: 115, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d4f0  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,563 - logic_logger - INFO
....CustomerCompany[113] {Formula outstanding} id: 113, customer_id: 158, company_id: 115, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d4f0  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,563 - logic_logger - INFO
....CustomerCompany[113] {Formula outstanding_ignoring_sales_orders} id: 113, customer_id: 158, company_id: 115, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders:  [0.00-->] 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d4f0  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,563 - logic_logger - INFO
....CustomerCompany[112] {Update - Adjusting Old customer_company} id: 112, customer_id: 157, company_id: 115, ledger_balance:  [300.00-->] 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 300.00, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,563 - logic_logger - INFO
....CustomerCompany[112] {Formula outstanding} id: 112, customer_id: 157, company_id: 115, ledger_balance:  [300.00-->] 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [300.00-->] 0, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,563 - logic_logger - INFO
....CustomerCompany[112] {Formula outstanding_ignoring_sales_orders} id: 112, customer_id: 157, company_id: 115, ledger_balance:  [300.00-->] 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [300.00-->] 0, outstanding_ignoring_sales_orders:  [300.00-->] 0, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,563 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2be0)   										 - 2026-12-15 07:24:24,563 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2be0)   										 - 2026-12-15 07:24:24,564 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Open Sales Order amount follows per billed ✅ (0.04 s)
&emsp;  Scenario: Open Sales Order amount follows per billed  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a submitted Sales Order of 500 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the open_sales_order_amount for "Alice" at "Acme" is 500  
&emsp;&emsp;    When the Sales Order per_billed is changed to 40  
&emsp;&emsp;    Then the open_sales_order_amount for "Alice" at "Acme" is 300  
&emsp;&emsp;    When the Sales Order per_billed is changed to 100  
&emsp;&emsp;    Then the open_sales_order_amount for "Alice" at "Acme" is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Open Sales Order amount follows per billed
```
  CustomerCompany  
    1. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  SalesOrder  
    3. Derive SalesOrder.open_amount as Formula (1): <function>  
    4. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Open Sales Order amount follows per billed (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3240) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,630 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 161, company_id: 117, customer_company_id: None, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x10f5a31b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,630 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 161, company_id: 117, customer_company_id: None, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x10f5a31b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,630 - logic_logger - INFO
..SalesOrder[None] {created CustomerCompany 115 for customer 161 / company 117} id: None, customer_id: 161, company_id: 117, customer_company_id: None, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x10f5a31b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,631 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 500  row: 0x10f5a31b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,631 - logic_logger - INFO
....CustomerCompany[115] {Update - Adjusting customer_company: open_sales_order_amount} id: 115, customer_id: 161, company_id: 117, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,631 - logic_logger - INFO
....CustomerCompany[115] {Formula outstanding} id: 115, customer_id: 161, company_id: 117, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,631 - logic_logger - INFO
....CustomerCompany[115] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 115, customer_id: 161, company_id: 117, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,631 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3240)   										 - 2026-12-15 07:24:24,631 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3240)   										 - 2026-12-15 07:24:24,632 - logic_logger - INFO
..SalesOrder[50] {Commit Constraint} id: 50, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 500  row: 0x10f5a31b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,632 - logic_logger - INFO
..SalesOrder[50] {credit check passed: outstanding 500.00 <= limit 1000.00} id: 50, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 500  row: 0x10f5a31b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,632 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b19d0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,636 - logic_logger - INFO
..SalesOrder[50] {Update - client} id: 50, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total:  [500.00-->] 600, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount: 500.00  row: 0x10f6b2a30  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,636 - logic_logger - INFO
..SalesOrder[50] {Formula open_amount} id: 50, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total:  [500.00-->] 600, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount:  [500.00-->] 600.0000  row: 0x10f6b2a30  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,636 - logic_logger - INFO
....CustomerCompany[115] {Update - Adjusting customer_company: open_sales_order_amount} id: 115, customer_id: 161, company_id: 117, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 600.0000, unbilled_delivery_amount: 0.00, outstanding: 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cb50  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,636 - logic_logger - INFO
....CustomerCompany[115] {Formula outstanding} id: 115, customer_id: 161, company_id: 117, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 600.0000, unbilled_delivery_amount: 0.00, outstanding:  [500.00-->] 600.0000, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cb50  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,636 - logic_logger - INFO
....CustomerCompany[115] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 115, customer_id: 161, company_id: 117, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 600.0000, unbilled_delivery_amount: 0.00, outstanding:  [500.00-->] 600.0000, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cb50  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,636 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b19d0)   										 - 2026-12-15 07:24:24,637 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b19d0)   										 - 2026-12-15 07:24:24,637 - logic_logger - INFO
..SalesOrder[50] {Commit Constraint} id: 50, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total:  [500.00-->] 600, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount:  [500.00-->] 600.0000  row: 0x10f6b2a30  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,637 - logic_logger - INFO
..SalesOrder[50] {credit check passed: outstanding 600.0000 <= limit 1000.00} id: 50, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total:  [500.00-->] 600, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount:  [500.00-->] 600.0000  row: 0x10f6b2a30  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,638 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Open Sales Order amount follows grand total ✅ (0.03 s)
&emsp;  Scenario: Open Sales Order amount follows grand total  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a submitted Sales Order of 500 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And the Sales Order grand_total is changed to 600  
&emsp;&emsp;    Then the open_sales_order_amount for "Alice" at "Acme" is 600  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Open Sales Order amount follows grand total
```
  CustomerCompany  
    1. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  SalesOrder  
    3. Derive SalesOrder.open_amount as Formula (1): <function>  
    4. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Open Sales Order amount follows grand total (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3240) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,630 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 161, company_id: 117, customer_company_id: None, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x10f5a31b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,630 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 161, company_id: 117, customer_company_id: None, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x10f5a31b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,630 - logic_logger - INFO
..SalesOrder[None] {created CustomerCompany 115 for customer 161 / company 117} id: None, customer_id: 161, company_id: 117, customer_company_id: None, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x10f5a31b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,631 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 500  row: 0x10f5a31b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,631 - logic_logger - INFO
....CustomerCompany[115] {Update - Adjusting customer_company: open_sales_order_amount} id: 115, customer_id: 161, company_id: 117, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,631 - logic_logger - INFO
....CustomerCompany[115] {Formula outstanding} id: 115, customer_id: 161, company_id: 117, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,631 - logic_logger - INFO
....CustomerCompany[115] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 115, customer_id: 161, company_id: 117, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,631 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3240)   										 - 2026-12-15 07:24:24,631 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3240)   										 - 2026-12-15 07:24:24,632 - logic_logger - INFO
..SalesOrder[50] {Commit Constraint} id: 50, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 500  row: 0x10f5a31b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,632 - logic_logger - INFO
..SalesOrder[50] {credit check passed: outstanding 500.00 <= limit 1000.00} id: 50, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 500  row: 0x10f5a31b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,632 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b19d0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,636 - logic_logger - INFO
..SalesOrder[50] {Update - client} id: 50, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total:  [500.00-->] 600, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount: 500.00  row: 0x10f6b2a30  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,636 - logic_logger - INFO
..SalesOrder[50] {Formula open_amount} id: 50, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total:  [500.00-->] 600, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount:  [500.00-->] 600.0000  row: 0x10f6b2a30  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,636 - logic_logger - INFO
....CustomerCompany[115] {Update - Adjusting customer_company: open_sales_order_amount} id: 115, customer_id: 161, company_id: 117, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 600.0000, unbilled_delivery_amount: 0.00, outstanding: 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cb50  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,636 - logic_logger - INFO
....CustomerCompany[115] {Formula outstanding} id: 115, customer_id: 161, company_id: 117, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 600.0000, unbilled_delivery_amount: 0.00, outstanding:  [500.00-->] 600.0000, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cb50  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,636 - logic_logger - INFO
....CustomerCompany[115] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 115, customer_id: 161, company_id: 117, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 600.0000, unbilled_delivery_amount: 0.00, outstanding:  [500.00-->] 600.0000, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cb50  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,636 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b19d0)   										 - 2026-12-15 07:24:24,637 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b19d0)   										 - 2026-12-15 07:24:24,637 - logic_logger - INFO
..SalesOrder[50] {Commit Constraint} id: 50, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total:  [500.00-->] 600, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount:  [500.00-->] 600.0000  row: 0x10f6b2a30  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,637 - logic_logger - INFO
..SalesOrder[50] {credit check passed: outstanding 600.0000 <= limit 1000.00} id: 50, customer_id: 161, company_id: 117, customer_company_id: 115, grand_total:  [500.00-->] 600, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount:  [500.00-->] 600.0000  row: 0x10f6b2a30  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,638 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Closed and draft Sales Orders are not open ✅ (0.05 s)
&emsp;  Scenario: Closed and draft Sales Orders are not open  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a draft Sales Order of 500 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the open_sales_order_amount for "Alice" at "Acme" is 0  
&emsp;&emsp;    When the Sales Order is submitted  
&emsp;&emsp;    Then the open_sales_order_amount for "Alice" at "Acme" is 500  
&emsp;&emsp;    When the Sales Order status is changed to "Closed"  
&emsp;&emsp;    Then the open_sales_order_amount for "Alice" at "Acme" is 0  
&emsp;&emsp;    When the Sales Order status is changed to "To Deliver and Bill"  
&emsp;&emsp;    Then the open_sales_order_amount for "Alice" at "Acme" is 500  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Closed and draft Sales Orders are not open
```
  CustomerCompany  
    1. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  SalesOrder  
    3. Derive SalesOrder.open_amount as Formula (1): <function>  
    4. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Closed and draft Sales Orders are not open (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b17b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,659 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 163, company_id: 118, customer_company_id: None, grand_total: 500, per_billed: 0, status: Draft, docstatus: 0, open_amount: None  row: 0x10eb37f70  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,659 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 163, company_id: 118, customer_company_id: None, grand_total: 500, per_billed: 0, status: Draft, docstatus: 0, open_amount: 0  row: 0x10eb37f70  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,659 - logic_logger - INFO
..SalesOrder[None] {created CustomerCompany 116 for customer 163 / company 118} id: None, customer_id: 163, company_id: 118, customer_company_id: None, grand_total: 500, per_billed: 0, status: Draft, docstatus: 0, open_amount: 0  row: 0x10eb37f70  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,660 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b17b0)   										 - 2026-12-15 07:24:24,660 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b17b0)   										 - 2026-12-15 07:24:24,660 - logic_logger - INFO
..SalesOrder[51] {Commit Constraint} id: 51, customer_id: 163, company_id: 118, customer_company_id: 116, grand_total: 500, per_billed: 0, status: Draft, docstatus: 0, open_amount: 0  row: 0x10eb37f70  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,660 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2f10) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,667 - logic_logger - INFO
..SalesOrder[51] {Update - client} id: 51, customer_id: 163, company_id: 118, customer_company_id: 116, grand_total: 500.00, per_billed: 0.0000, status:  [Draft-->] To Deliver and Bill, docstatus:  [0-->] 1, open_amount: 0.00  row: 0x10f6b36b0  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,667 - logic_logger - INFO
..SalesOrder[51] {Formula open_amount} id: 51, customer_id: 163, company_id: 118, customer_company_id: 116, grand_total: 500.00, per_billed: 0.0000, status:  [Draft-->] To Deliver and Bill, docstatus:  [0-->] 1, open_amount:  [0.00-->] 500.000000  row: 0x10f6b36b0  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,667 - logic_logger - INFO
....CustomerCompany[116] {Update - Adjusting customer_company: open_sales_order_amount} id: 116, customer_id: 163, company_id: 118, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.000000, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d4f0  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,667 - logic_logger - INFO
....CustomerCompany[116] {Formula outstanding} id: 116, customer_id: 163, company_id: 118, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.000000, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.000000, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d4f0  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,667 - logic_logger - INFO
....CustomerCompany[116] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 116, customer_id: 163, company_id: 118, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.000000, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.000000, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d4f0  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,667 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2f10)   										 - 2026-12-15 07:24:24,668 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2f10)   										 - 2026-12-15 07:24:24,668 - logic_logger - INFO
..SalesOrder[51] {Commit Constraint} id: 51, customer_id: 163, company_id: 118, customer_company_id: 116, grand_total: 500.00, per_billed: 0.0000, status:  [Draft-->] To Deliver and Bill, docstatus:  [0-->] 1, open_amount:  [0.00-->] 500.000000  row: 0x10f6b36b0  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,668 - logic_logger - INFO
..SalesOrder[51] {credit check passed: outstanding 500.000000 <= limit 1000.00} id: 51, customer_id: 163, company_id: 118, customer_company_id: 116, grand_total: 500.00, per_billed: 0.0000, status:  [Draft-->] To Deliver and Bill, docstatus:  [0-->] 1, open_amount:  [0.00-->] 500.000000  row: 0x10f6b36b0  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,669 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3680) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,675 - logic_logger - INFO
..SalesOrder[51] {Update - client} id: 51, customer_id: 163, company_id: 118, customer_company_id: 116, grand_total: 500.00, per_billed: 0.0000, status:  [To Deliver and Bill-->] Closed, docstatus: 1, open_amount: 500.00  row: 0x10f6b1630  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,675 - logic_logger - INFO
..SalesOrder[51] {Formula open_amount} id: 51, customer_id: 163, company_id: 118, customer_company_id: 116, grand_total: 500.00, per_billed: 0.0000, status:  [To Deliver and Bill-->] Closed, docstatus: 1, open_amount:  [500.00-->] 0  row: 0x10f6b1630  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,675 - logic_logger - INFO
....CustomerCompany[116] {Update - Adjusting customer_company: open_sales_order_amount} id: 116, customer_id: 163, company_id: 118, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 0.00, unbilled_delivery_amount: 0.00, outstanding: 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d650  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,676 - logic_logger - INFO
....CustomerCompany[116] {Formula outstanding} id: 116, customer_id: 163, company_id: 118, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 0.00, unbilled_delivery_amount: 0.00, outstanding:  [500.00-->] 0, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d650  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,676 - logic_logger - INFO
....CustomerCompany[116] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 116, customer_id: 163, company_id: 118, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 0.00, unbilled_delivery_amount: 0.00, outstanding:  [500.00-->] 0, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d650  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,676 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3680)   										 - 2026-12-15 07:24:24,676 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3680)   										 - 2026-12-15 07:24:24,677 - logic_logger - INFO
..SalesOrder[51] {Commit Constraint} id: 51, customer_id: 163, company_id: 118, customer_company_id: 116, grand_total: 500.00, per_billed: 0.0000, status:  [To Deliver and Bill-->] Closed, docstatus: 1, open_amount:  [500.00-->] 0  row: 0x10f6b1630  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,677 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2f10) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,683 - logic_logger - INFO
..SalesOrder[51] {Update - client} id: 51, customer_id: 163, company_id: 118, customer_company_id: 116, grand_total: 500.00, per_billed: 0.0000, status:  [Closed-->] To Deliver and Bill, docstatus: 1, open_amount: 0.00  row: 0x10f5a31b0  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,683 - logic_logger - INFO
..SalesOrder[51] {Formula open_amount} id: 51, customer_id: 163, company_id: 118, customer_company_id: 116, grand_total: 500.00, per_billed: 0.0000, status:  [Closed-->] To Deliver and Bill, docstatus: 1, open_amount:  [0.00-->] 500.000000  row: 0x10f5a31b0  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,683 - logic_logger - INFO
....CustomerCompany[116] {Update - Adjusting customer_company: open_sales_order_amount} id: 116, customer_id: 163, company_id: 118, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.000000, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cb50  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,684 - logic_logger - INFO
....CustomerCompany[116] {Formula outstanding} id: 116, customer_id: 163, company_id: 118, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.000000, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.000000, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cb50  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,684 - logic_logger - INFO
....CustomerCompany[116] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 116, customer_id: 163, company_id: 118, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.000000, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.000000, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cb50  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,684 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2f10)   										 - 2026-12-15 07:24:24,684 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2f10)   										 - 2026-12-15 07:24:24,685 - logic_logger - INFO
..SalesOrder[51] {Commit Constraint} id: 51, customer_id: 163, company_id: 118, customer_company_id: 116, grand_total: 500.00, per_billed: 0.0000, status:  [Closed-->] To Deliver and Bill, docstatus: 1, open_amount:  [0.00-->] 500.000000  row: 0x10f5a31b0  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,685 - logic_logger - INFO
..SalesOrder[51] {credit check passed: outstanding 500.000000 <= limit 1000.00} id: 51, customer_id: 163, company_id: 118, customer_company_id: 116, grand_total: 500.00, per_billed: 0.0000, status:  [Closed-->] To Deliver and Bill, docstatus: 1, open_amount:  [0.00-->] 500.000000  row: 0x10f5a31b0  session: 0x10f5b2f10  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,685 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales Order deleted and moved ✅ (0.04 s)
&emsp;  Scenario: Sales Order deleted and moved  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a submitted Sales Order of 500 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And the Sales Order is moved to customer "Bob"  
&emsp;&emsp;    Then the open_sales_order_amount for "Alice" at "Acme" is 0  
&emsp;&emsp;    And the open_sales_order_amount for "Bob" at "Acme" is 500  
&emsp;&emsp;    When the Sales Order is deleted  
&emsp;&emsp;    Then the open_sales_order_amount for "Bob" at "Acme" is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Sales Order deleted and moved
```
  CustomerCompany  
    1. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  SalesOrder  
    3. Derive SalesOrder.open_amount as Formula (1): <function>  
    4. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Sales Order deleted and moved (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b2ad0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,706 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 165, company_id: 119, customer_company_id: None, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x10f57ac10  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,706 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 165, company_id: 119, customer_company_id: None, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x10f57ac10  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,706 - logic_logger - INFO
..SalesOrder[None] {created CustomerCompany 117 for customer 165 / company 119} id: None, customer_id: 165, company_id: 119, customer_company_id: None, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x10f57ac10  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,707 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 165, company_id: 119, customer_company_id: 117, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 500  row: 0x10f57ac10  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,707 - logic_logger - INFO
....CustomerCompany[117] {Update - Adjusting customer_company: open_sales_order_amount} id: 117, customer_id: 165, company_id: 119, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,707 - logic_logger - INFO
....CustomerCompany[117] {Formula outstanding} id: 117, customer_id: 165, company_id: 119, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,707 - logic_logger - INFO
....CustomerCompany[117] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 117, customer_id: 165, company_id: 119, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,707 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2ad0)   										 - 2026-12-15 07:24:24,707 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2ad0)   										 - 2026-12-15 07:24:24,708 - logic_logger - INFO
..SalesOrder[52] {Commit Constraint} id: 52, customer_id: 165, company_id: 119, customer_company_id: 117, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 500  row: 0x10f57ac10  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,708 - logic_logger - INFO
..SalesOrder[52] {credit check passed: outstanding 500.00 <= limit 1000.00} id: 52, customer_id: 165, company_id: 119, customer_company_id: 117, grand_total: 500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 500  row: 0x10f57ac10  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,708 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2cf0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,712 - logic_logger - INFO
..SalesOrder[52] {Update - client} id: 52, customer_id:  [165-->] 166, company_id: 119, customer_company_id: 117, grand_total: 500.00, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount: 500.00  row: 0x10f5a2710  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,712 - logic_logger - INFO
..SalesOrder[52] {created CustomerCompany 118 for customer 166 / company 119} id: 52, customer_id:  [165-->] 166, company_id: 119, customer_company_id: 117, grand_total: 500.00, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount: 500.00  row: 0x10f5a2710  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,713 - logic_logger - INFO
..SalesOrder[52] {Prune Formula: open_amount [['docstatus', 'status', 'grand_total', 'per_billed']]} id: 52, customer_id:  [165-->] 166, company_id: 119, customer_company_id:  [117-->] 118, grand_total: 500.00, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount: 500.00  row: 0x10f5a2710  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,713 - logic_logger - INFO
....CustomerCompany[118] {Update - Adjusting customer_company: open_sales_order_amount, open_sales_order_amount} id: 118, customer_id: 166, company_id: 119, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,713 - logic_logger - INFO
....CustomerCompany[118] {Formula outstanding} id: 118, customer_id: 166, company_id: 119, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,713 - logic_logger - INFO
....CustomerCompany[118] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 118, customer_id: 166, company_id: 119, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 500.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,713 - logic_logger - INFO
....CustomerCompany[117] {Update - Adjusting Old customer_company} id: 117, customer_id: 165, company_id: 119, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 0.00, unbilled_delivery_amount: 0.00, outstanding: 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d180  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,713 - logic_logger - INFO
....CustomerCompany[117] {Formula outstanding} id: 117, customer_id: 165, company_id: 119, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 0.00, unbilled_delivery_amount: 0.00, outstanding:  [500.00-->] 0, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d180  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,713 - logic_logger - INFO
....CustomerCompany[117] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 117, customer_id: 165, company_id: 119, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 0.00, unbilled_delivery_amount: 0.00, outstanding:  [500.00-->] 0, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d180  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,713 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2cf0)   										 - 2026-12-15 07:24:24,714 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2cf0)   										 - 2026-12-15 07:24:24,714 - logic_logger - INFO
..SalesOrder[52] {Commit Constraint} id: 52, customer_id:  [165-->] 166, company_id: 119, customer_company_id:  [117-->] 118, grand_total: 500.00, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount: 500.00  row: 0x10f5a2710  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,714 - logic_logger - INFO
..SalesOrder[52] {credit check passed: outstanding 500.00 <= limit 1000.00} id: 52, customer_id:  [165-->] 166, company_id: 119, customer_company_id:  [117-->] 118, grand_total: 500.00, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount: 500.00  row: 0x10f5a2710  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,715 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2140) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,724 - logic_logger - INFO
..SalesOrder[52] {Delete - client} id: 52, customer_id: 166, company_id: 119, customer_company_id: 118, grand_total: 500.00, per_billed: 0.0000, status: To Deliver and Bill, docstatus: 1, open_amount: 500.00  row: 0x10f6b2ad0  session: 0x10f5b2140  ins_upd_dlt: dlt, initial: dlt - 2026-12-15 07:24:24,724 - logic_logger - INFO
....CustomerCompany[118] {Update - Adjusting customer_company: open_sales_order_amount} id: 118, customer_id: 166, company_id: 119, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 0.00, unbilled_delivery_amount: 0.00, outstanding: 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b2140  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,724 - logic_logger - INFO
....CustomerCompany[118] {Formula outstanding} id: 118, customer_id: 166, company_id: 119, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 0.00, unbilled_delivery_amount: 0.00, outstanding:  [500.00-->] 0, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b2140  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,724 - logic_logger - INFO
....CustomerCompany[118] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 118, customer_id: 166, company_id: 119, ledger_balance: 0.00, open_sales_order_amount:  [500.00-->] 0.00, unbilled_delivery_amount: 0.00, outstanding:  [500.00-->] 0, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b2140  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,725 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2140)   										 - 2026-12-15 07:24:24,725 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2140)   										 - 2026-12-15 07:24:24,726 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Delivered but not billed amount ✅ (0.04 s)
&emsp;  Scenario: Delivered but not billed amount  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a draft Delivery Note is entered for "Alice" at "Acme" with net total 100 and grand total 110  
&emsp;&emsp;    And a delivery line with qty 10 and net amount 100 is added  
&emsp;&emsp;    Then the unbilled_delivery_amount for "Alice" at "Acme" is 0  
&emsp;&emsp;    When the Delivery Note is submitted  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the unbilled_delivery_amount for "Alice" at "Acme" is 110  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Delivered but not billed amount
```
  CustomerCompany  
    1. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  DeliveryNote  
    4. RowEvent DeliveryNote._link_customer_company()  
    5. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    6. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    7. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    8. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    9. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    10. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    11. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    12. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    13. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
```
**Logic Log** in Scenario: Delivered but not billed amount (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b29c0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,746 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 167, company_id: 120, customer_company_id: None, grand_total: 110, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f6ec8c0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,746 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 167, company_id: 120, customer_company_id: None, grand_total: 110, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f6ec8c0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,746 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 167, company_id: 120, customer_company_id: None, grand_total: 110, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f6ec8c0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,746 - logic_logger - INFO
..DeliveryNote[None] {created CustomerCompany 119 for customer 167 / company 120} id: None, customer_id: 167, company_id: 120, customer_company_id: None, grand_total: 110, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f6ec8c0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,747 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b29c0)   										 - 2026-12-15 07:24:24,747 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b29c0)   										 - 2026-12-15 07:24:24,748 - logic_logger - INFO
..DeliveryNote[31] {Commit Constraint} id: 31, customer_id: 167, company_id: 120, customer_company_id: 119, grand_total: 110, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f6ec8c0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,748 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b19d0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,752 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 31, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70cb50  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,752 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 31, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70cb50  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,752 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 31, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70cb50  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,752 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula grand_total_share} id: None, delivery_note_id: 31, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 110.00  row: 0x10e70cb50  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,753 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula unbilled_amount} id: None, delivery_note_id: 31, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 110.00, grand_total_share: 110.00  row: 0x10e70cb50  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,753 - logic_logger - INFO
....DeliveryNote[31] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count, uninvoiced_share, unbilled_line_total} id: 31, customer_id: 167, company_id: 120, customer_company_id: 119, grand_total: 110.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 110.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f687a70  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,753 - logic_logger - INFO
....DeliveryNote[31] {Formula bypass_extra_amount} id: 31, customer_id: 167, company_id: 120, customer_company_id: 119, grand_total: 110.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 110.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 110.00, bypass_extra_amount:  [0.00-->] 110.00, so_linked_uninvoiced_share: 0.00  row: 0x10f687a70  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,754 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b19d0)   										 - 2026-12-15 07:24:24,754 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b19d0)   										 - 2026-12-15 07:24:24,754 - logic_logger - INFO
....DeliveryNote[31] {Commit Constraint} id: 31, customer_id: 167, company_id: 120, customer_company_id: 119, grand_total: 110.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 110.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 110.00, bypass_extra_amount:  [0.00-->] 110.00, so_linked_uninvoiced_share: 0.00  row: 0x10f687a70  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,754 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b17b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,762 - logic_logger - INFO
..DeliveryNote[31] {Update - client} id: 31, customer_id: 167, company_id: 120, customer_company_id: 119, grand_total: 110.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 110.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 110.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d8230  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,762 - logic_logger - INFO
..DeliveryNote[31] {Formula bypass_extra_amount} id: 31, customer_id: 167, company_id: 120, customer_company_id: 119, grand_total: 110.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 110.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount:  [110.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d8230  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,762 - logic_logger - INFO
..DeliveryNote[31] {Formula unbilled_amount} id: 31, customer_id: 167, company_id: 120, customer_company_id: 119, grand_total: 110.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 110.00, unbilled_amount:  [0.00-->] 110.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount:  [110.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d8230  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,762 - logic_logger - INFO
....CustomerCompany[119] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 119, customer_id: 167, company_id: 120, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 110.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d7b0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,762 - logic_logger - INFO
....CustomerCompany[119] {Formula outstanding} id: 119, customer_id: 167, company_id: 120, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 110.00, outstanding:  [0.00-->] 110.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d7b0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,762 - logic_logger - INFO
....CustomerCompany[119] {Formula outstanding_ignoring_sales_orders} id: 119, customer_id: 167, company_id: 120, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 110.00, outstanding:  [0.00-->] 110.00, outstanding_ignoring_sales_orders:  [0.00-->] 110.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d7b0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,762 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b17b0)   										 - 2026-12-15 07:24:24,763 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b17b0)   										 - 2026-12-15 07:24:24,763 - logic_logger - INFO
..DeliveryNote[31] {Commit Constraint} id: 31, customer_id: 167, company_id: 120, customer_company_id: 119, grand_total: 110.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 110.00, unbilled_amount:  [0.00-->] 110.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount:  [110.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d8230  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,763 - logic_logger - INFO
..DeliveryNote[31] {credit check passed: outstanding 110.00 <= limit 1000.00} id: 31, customer_id: 167, company_id: 120, customer_company_id: 119, grand_total: 110.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 110.00, unbilled_amount:  [0.00-->] 110.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount:  [110.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d8230  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,764 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Billed and returned quantities reduce the unbilled amount ✅ (0.08 s)
&emsp;  Scenario: Billed and returned quantities reduce the unbilled amount  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a draft Delivery Note is entered for "Alice" at "Acme" with net total 100 and grand total 110  
&emsp;&emsp;    And a delivery line with qty 10 and net amount 100 is added  
&emsp;&emsp;    And the Delivery Note is submitted  
&emsp;&emsp;    And a draft Sales Invoice of 0 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And an invoice line with qty 4 billing the delivery line is added  
&emsp;&emsp;    Then the delivery line billed_qty is 0  
&emsp;&emsp;    When the Sales Invoice is submitted  
&emsp;&emsp;    Then the delivery line billed_qty is 4  
&emsp;&emsp;    And the unbilled_delivery_amount for "Alice" at "Acme" is 66  
&emsp;&emsp;    When the delivery line returned_qty is changed to 2  
&emsp;&emsp;    Then the unbilled_delivery_amount for "Alice" at "Acme" is 44  
&emsp;&emsp;    When the invoice line qty is changed to 5  
&emsp;&emsp;    Then the delivery line billed_qty is 5  
&emsp;&emsp;    And the unbilled_delivery_amount for "Alice" at "Acme" is 33  

<details markdown>
<summary>Rules exercised and logic log (8 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Billed and returned quantities reduce the unbilled amount
```
  CustomerCompany  
    1. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    4. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  DeliveryNote  
    5. RowEvent DeliveryNote._link_customer_company()  
    6. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    7. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    8. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    9. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    10. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    11. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    12. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    13. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    14. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
    15. Derive DeliveryNoteItem.billed_qty as Sum(SalesInvoiceItem.qty Where Rule.sum(derive=models.DeliveryNoteItem.billed_qty, as_sum_of=models.SalesInvoiceItem.qty, where=lambda row: row.counts_as_billed == 1))  
  SalesInvoice  
    16. RowEvent SalesInvoice._post_sales_invoice()  
    17. Derive SalesInvoice.unlinked_line_count as Count(SalesInvoiceItem Where Rule.count(derive=models.SalesInvoice.unlinked_line_count, as_count_of=models.SalesInvoiceItem, where=lambda row: row.sales_order_id is None and row.delivery_note_item_id is None))  
  SalesInvoiceItem  
    18. Derive SalesInvoiceItem.counts_as_billed as Formula (1): <function>  
  LedgerEntry  
    19. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    20. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Billed and returned quantities reduce the unbilled amount (8 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3ac0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,785 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 169, company_id: 121, customer_company_id: None, grand_total: 110, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f6edc70  session: 0x10f5b3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,785 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 169, company_id: 121, customer_company_id: None, grand_total: 110, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f6edc70  session: 0x10f5b3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,785 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 169, company_id: 121, customer_company_id: None, grand_total: 110, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f6edc70  session: 0x10f5b3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,785 - logic_logger - INFO
..DeliveryNote[None] {created CustomerCompany 120 for customer 169 / company 121} id: None, customer_id: 169, company_id: 121, customer_company_id: None, grand_total: 110, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f6edc70  session: 0x10f5b3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,786 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3ac0)   										 - 2026-12-15 07:24:24,786 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3ac0)   										 - 2026-12-15 07:24:24,787 - logic_logger - INFO
..DeliveryNote[32] {Commit Constraint} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f6edc70  session: 0x10f5b3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,787 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,790 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 32, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70d230  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,790 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 32, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70d230  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,790 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 32, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70d230  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,790 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula grand_total_share} id: None, delivery_note_id: 32, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 110.00  row: 0x10e70d230  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,791 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula unbilled_amount} id: None, delivery_note_id: 32, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 110.00, grand_total_share: 110.00  row: 0x10e70d230  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,791 - logic_logger - INFO
....DeliveryNote[32] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count, uninvoiced_share, unbilled_line_total} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 110.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d86e0  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,791 - logic_logger - INFO
....DeliveryNote[32] {Formula bypass_extra_amount} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 110.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 110.00, bypass_extra_amount:  [0.00-->] 110.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d86e0  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,791 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:24,791 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:24,792 - logic_logger - INFO
....DeliveryNote[32] {Commit Constraint} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 110.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 110.00, bypass_extra_amount:  [0.00-->] 110.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d86e0  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,792 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1bf0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,796 - logic_logger - INFO
..DeliveryNote[32] {Update - client} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 110.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 110.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d9040  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,796 - logic_logger - INFO
..DeliveryNote[32] {Formula bypass_extra_amount} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 110.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount:  [110.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d9040  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,796 - logic_logger - INFO
..DeliveryNote[32] {Formula unbilled_amount} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 110.00, unbilled_amount:  [0.00-->] 110.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount:  [110.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d9040  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,796 - logic_logger - INFO
....CustomerCompany[120] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 120, customer_id: 169, company_id: 121, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 110.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,796 - logic_logger - INFO
....CustomerCompany[120] {Formula outstanding} id: 120, customer_id: 169, company_id: 121, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 110.00, outstanding:  [0.00-->] 110.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,796 - logic_logger - INFO
....CustomerCompany[120] {Formula outstanding_ignoring_sales_orders} id: 120, customer_id: 169, company_id: 121, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 110.00, outstanding:  [0.00-->] 110.00, outstanding_ignoring_sales_orders:  [0.00-->] 110.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,796 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:24,797 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:24,797 - logic_logger - INFO
..DeliveryNote[32] {Commit Constraint} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 110.00, unbilled_amount:  [0.00-->] 110.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount:  [110.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d9040  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,797 - logic_logger - INFO
..DeliveryNote[32] {credit check passed: outstanding 110.00 <= limit 1000.00} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 110.00, unbilled_amount:  [0.00-->] 110.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount:  [110.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d9040  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,798 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b19d0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,801 - logic_logger - INFO
..SalesInvoice[None] {Insert - client} id: None, customer_id: 169, company_id: 121, grand_total: 0, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: None  row: 0x10f7132f0  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,801 - logic_logger - INFO
..SalesInvoice[None] {server_defaults: unlinked_line_count } id: None, customer_id: 169, company_id: 121, grand_total: 0, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x10f7132f0  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,801 - logic_logger - INFO
..SalesInvoice[None] {server aggregate_defaults: unlinked_line_count } id: None, customer_id: 169, company_id: 121, grand_total: 0, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x10f7132f0  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,801 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b19d0)   										 - 2026-12-15 07:24:24,802 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b19d0)   										 - 2026-12-15 07:24:24,802 - logic_logger - INFO
..SalesInvoice[27] {Commit Constraint} id: 27, customer_id: 169, company_id: 121, grand_total: 0, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x10f7132f0  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,802 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3020) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,806 - logic_logger - INFO
..SalesInvoiceItem[None] {Insert - client} id: None, sales_invoice_id: 27, qty: 4, sales_order_id: None, delivery_note_item_id: 34, counts_as_billed: None  row: 0x10f55d2d0  session: 0x10f5b3020  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,806 - logic_logger - INFO
..SalesInvoiceItem[None] {server_defaults: counts_as_billed } id: None, sales_invoice_id: 27, qty: 4, sales_order_id: None, delivery_note_item_id: 34, counts_as_billed: 0  row: 0x10f55d2d0  session: 0x10f5b3020  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,806 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3020)   										 - 2026-12-15 07:24:24,807 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3020)   										 - 2026-12-15 07:24:24,807 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1ae0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,814 - logic_logger - INFO
..SalesInvoice[27] {Update - client} id: 27, customer_id: 169, company_id: 121, grand_total: 0.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 0  row: 0x118831130  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,814 - logic_logger - INFO
....LedgerEntry[None] {server_defaults: debit credit is_cancelled amount } id: None, customer_id: None, company_id: None, customer_company_id: None, debit: 0, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,814 - logic_logger - INFO
....LedgerEntry[None] {Insert - Sales Invoice submitted} id: None, customer_id: 169, company_id: 121, customer_company_id: None, debit: 0.00, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,814 - logic_logger - INFO
....SalesInvoiceItem[27] {Update - Cascading sales_invoice.docstatus (,...)} id: 27, sales_invoice_id: 27, qty: 4.0000, sales_order_id: None, delivery_note_item_id: 34, counts_as_billed: 0  row: 0x1188061d0  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,815 - logic_logger - INFO
....SalesInvoiceItem[27] {Formula counts_as_billed} id: 27, sales_invoice_id: 27, qty: 4.0000, sales_order_id: None, delivery_note_item_id: 34, counts_as_billed:  [0-->] 1  row: 0x1188061d0  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,815 - logic_logger - INFO
......DeliveryNoteItem[34] {Update - Adjusting delivery_note_item: billed_qty} id: 34, delivery_note_id: 32, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 4.0000, unbilled_amount: 110.00, grand_total_share: 110.00  row: 0x10e70cec0  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,816 - logic_logger - INFO
......DeliveryNoteItem[34] {Prune Formula: grand_total_share [['net_amount', 'delivery_note.net_total', 'delivery_note.grand_total']]} id: 34, delivery_note_id: 32, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 4.0000, unbilled_amount: 110.00, grand_total_share: 110.00  row: 0x10e70cec0  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,816 - logic_logger - INFO
......DeliveryNoteItem[34] {Formula unbilled_amount} id: 34, delivery_note_id: 32, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 4.0000, unbilled_amount:  [110.00-->] 66.000, grand_total_share: 110.00  row: 0x10e70cec0  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,816 - logic_logger - INFO
........DeliveryNote[32] {Update - Adjusting delivery_note: unbilled_line_total} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [110.00-->] 66.000, unbilled_amount: 110.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f686e40  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,816 - logic_logger - INFO
........DeliveryNote[32] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [110.00-->] 66.000, unbilled_amount: 110.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f686e40  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,816 - logic_logger - INFO
........DeliveryNote[32] {Formula unbilled_amount} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [110.00-->] 66.000, unbilled_amount:  [110.00-->] 66.000, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f686e40  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,816 - logic_logger - INFO
..........CustomerCompany[120] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 120, customer_id: 169, company_id: 121, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [110.00-->] 66.000, outstanding: 110.00, outstanding_ignoring_sales_orders: 110.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,816 - logic_logger - INFO
..........CustomerCompany[120] {Formula outstanding} id: 120, customer_id: 169, company_id: 121, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [110.00-->] 66.000, outstanding:  [110.00-->] 66.000, outstanding_ignoring_sales_orders: 110.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,816 - logic_logger - INFO
..........CustomerCompany[120] {Formula outstanding_ignoring_sales_orders} id: 120, customer_id: 169, company_id: 121, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [110.00-->] 66.000, outstanding:  [110.00-->] 66.000, outstanding_ignoring_sales_orders:  [110.00-->] 66.000, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,816 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:24,817 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:24,818 - logic_logger - INFO
..SalesInvoice[27] {Commit Constraint} id: 27, customer_id: 169, company_id: 121, grand_total: 0.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 0  row: 0x118831130  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,818 - logic_logger - INFO
........DeliveryNote[32] {Commit Constraint} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [110.00-->] 66.000, unbilled_amount:  [110.00-->] 66.000, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f686e40  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,819 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3020) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,828 - logic_logger - INFO
..DeliveryNoteItem[34] {Update - client} id: 34, delivery_note_id: 32, qty: 10.0000, returned_qty:  [0.0000-->] 2, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty: 4.0000, unbilled_amount: 66.00, grand_total_share: 110.00  row: 0x10e70d700  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,828 - logic_logger - INFO
..DeliveryNoteItem[34] {Prune Formula: grand_total_share [['net_amount', 'delivery_note.net_total', 'delivery_note.grand_total']]} id: 34, delivery_note_id: 32, qty: 10.0000, returned_qty:  [0.0000-->] 2, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty: 4.0000, unbilled_amount: 66.00, grand_total_share: 110.00  row: 0x10e70d700  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,828 - logic_logger - INFO
..DeliveryNoteItem[34] {Formula unbilled_amount} id: 34, delivery_note_id: 32, qty: 10.0000, returned_qty:  [0.0000-->] 2, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty: 4.0000, unbilled_amount:  [66.00-->] 44.000, grand_total_share: 110.00  row: 0x10e70d700  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,828 - logic_logger - INFO
....DeliveryNote[32] {Update - Adjusting delivery_note: unbilled_line_total} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [66.00-->] 44.000, unbilled_amount: 66.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6856d0  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,828 - logic_logger - INFO
....DeliveryNote[32] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [66.00-->] 44.000, unbilled_amount: 66.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6856d0  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,828 - logic_logger - INFO
....DeliveryNote[32] {Formula unbilled_amount} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [66.00-->] 44.000, unbilled_amount:  [66.00-->] 44.000, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6856d0  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,828 - logic_logger - INFO
......CustomerCompany[120] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 120, customer_id: 169, company_id: 121, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [66.00-->] 44.000, outstanding: 66.00, outstanding_ignoring_sales_orders: 66.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,828 - logic_logger - INFO
......CustomerCompany[120] {Formula outstanding} id: 120, customer_id: 169, company_id: 121, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [66.00-->] 44.000, outstanding:  [66.00-->] 44.000, outstanding_ignoring_sales_orders: 66.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,829 - logic_logger - INFO
......CustomerCompany[120] {Formula outstanding_ignoring_sales_orders} id: 120, customer_id: 169, company_id: 121, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [66.00-->] 44.000, outstanding:  [66.00-->] 44.000, outstanding_ignoring_sales_orders:  [66.00-->] 44.000, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,829 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3020)   										 - 2026-12-15 07:24:24,829 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3020)   										 - 2026-12-15 07:24:24,830 - logic_logger - INFO
....DeliveryNote[32] {Commit Constraint} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [66.00-->] 44.000, unbilled_amount:  [66.00-->] 44.000, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6856d0  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,830 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b17b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,836 - logic_logger - INFO
..SalesInvoiceItem[27] {Update - client} id: 27, sales_invoice_id: 27, qty:  [4.0000-->] 5, sales_order_id: None, delivery_note_item_id: 34, counts_as_billed: 1  row: 0x1188060d0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,836 - logic_logger - INFO
..SalesInvoiceItem[27] {Prune Formula: counts_as_billed [['sales_invoice.docstatus', 'sales_invoice.is_return']]} id: 27, sales_invoice_id: 27, qty:  [4.0000-->] 5, sales_order_id: None, delivery_note_item_id: 34, counts_as_billed: 1  row: 0x1188060d0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,836 - logic_logger - INFO
....DeliveryNoteItem[34] {Update - Adjusting delivery_note_item: billed_qty} id: 34, delivery_note_id: 32, qty: 10.0000, returned_qty: 2.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [4.0000-->] 5.0000, unbilled_amount: 44.00, grand_total_share: 110.00  row: 0x10e70d390  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,837 - logic_logger - INFO
....DeliveryNoteItem[34] {Prune Formula: grand_total_share [['net_amount', 'delivery_note.net_total', 'delivery_note.grand_total']]} id: 34, delivery_note_id: 32, qty: 10.0000, returned_qty: 2.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [4.0000-->] 5.0000, unbilled_amount: 44.00, grand_total_share: 110.00  row: 0x10e70d390  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,837 - logic_logger - INFO
....DeliveryNoteItem[34] {Formula unbilled_amount} id: 34, delivery_note_id: 32, qty: 10.0000, returned_qty: 2.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [4.0000-->] 5.0000, unbilled_amount:  [44.00-->] 33.000, grand_total_share: 110.00  row: 0x10e70d390  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,837 - logic_logger - INFO
......DeliveryNote[32] {Update - Adjusting delivery_note: unbilled_line_total} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [44.00-->] 33.000, unbilled_amount: 44.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66a7b0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,837 - logic_logger - INFO
......DeliveryNote[32] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [44.00-->] 33.000, unbilled_amount: 44.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66a7b0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,837 - logic_logger - INFO
......DeliveryNote[32] {Formula unbilled_amount} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [44.00-->] 33.000, unbilled_amount:  [44.00-->] 33.000, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66a7b0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,837 - logic_logger - INFO
........CustomerCompany[120] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 120, customer_id: 169, company_id: 121, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [44.00-->] 33.000, outstanding: 44.00, outstanding_ignoring_sales_orders: 44.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d2e0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,837 - logic_logger - INFO
........CustomerCompany[120] {Formula outstanding} id: 120, customer_id: 169, company_id: 121, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [44.00-->] 33.000, outstanding:  [44.00-->] 33.000, outstanding_ignoring_sales_orders: 44.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d2e0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,837 - logic_logger - INFO
........CustomerCompany[120] {Formula outstanding_ignoring_sales_orders} id: 120, customer_id: 169, company_id: 121, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [44.00-->] 33.000, outstanding:  [44.00-->] 33.000, outstanding_ignoring_sales_orders:  [44.00-->] 33.000, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d2e0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,837 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b17b0)   										 - 2026-12-15 07:24:24,838 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b17b0)   										 - 2026-12-15 07:24:24,838 - logic_logger - INFO
......DeliveryNote[32] {Commit Constraint} id: 32, customer_id: 169, company_id: 121, customer_company_id: 120, grand_total: 110.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [44.00-->] 33.000, unbilled_amount:  [44.00-->] 33.000, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 110.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66a7b0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,838 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancelled invoice and return invoice do not count as billed ✅ (0.07 s)
&emsp;  Scenario: Cancelled invoice and return invoice do not count as billed  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a draft Delivery Note is entered for "Alice" at "Acme" with net total 100 and grand total 100  
&emsp;&emsp;    And a delivery line with qty 10 and net amount 100 is added  
&emsp;&emsp;    And the Delivery Note is submitted  
&emsp;&emsp;    And a draft return Sales Invoice of 0 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And an invoice line with qty 4 billing the delivery line is added  
&emsp;&emsp;    And the Sales Invoice is submitted  
&emsp;&emsp;    Then the delivery line billed_qty is 0  
&emsp;&emsp;    When a draft Sales Invoice of 0 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And an invoice line with qty 4 billing the delivery line is added  
&emsp;&emsp;    And the Sales Invoice is submitted  
&emsp;&emsp;    Then the delivery line billed_qty is 4  
&emsp;&emsp;    When the Sales Invoice is cancelled  
&emsp;&emsp;    Then the delivery line billed_qty is 0  
&emsp;&emsp;    And the unbilled_delivery_amount for "Alice" at "Acme" is 100  

<details markdown>
<summary>Rules exercised and logic log (10 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Cancelled invoice and return invoice do not count as billed
```
  CustomerCompany  
    1. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    4. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  DeliveryNote  
    5. RowEvent DeliveryNote._link_customer_company()  
    6. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    7. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    8. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    9. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    10. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    11. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    12. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    13. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    14. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
    15. Derive DeliveryNoteItem.billed_qty as Sum(SalesInvoiceItem.qty Where Rule.sum(derive=models.DeliveryNoteItem.billed_qty, as_sum_of=models.SalesInvoiceItem.qty, where=lambda row: row.counts_as_billed == 1))  
  SalesInvoice  
    16. RowEvent SalesInvoice._post_sales_invoice()  
    17. Derive SalesInvoice.unlinked_line_count as Count(SalesInvoiceItem Where Rule.count(derive=models.SalesInvoice.unlinked_line_count, as_count_of=models.SalesInvoiceItem, where=lambda row: row.sales_order_id is None and row.delivery_note_item_id is None))  
  SalesInvoiceItem  
    18. Derive SalesInvoiceItem.counts_as_billed as Formula (1): <function>  
  LedgerEntry  
    19. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    20. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Cancelled invoice and return invoice do not count as billed (10 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b28b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,861 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 171, company_id: 122, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f66ba70  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,861 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 171, company_id: 122, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66ba70  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,861 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 171, company_id: 122, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66ba70  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,861 - logic_logger - INFO
..DeliveryNote[None] {created CustomerCompany 121 for customer 171 / company 122} id: None, customer_id: 171, company_id: 122, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66ba70  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,862 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b28b0)   										 - 2026-12-15 07:24:24,862 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b28b0)   										 - 2026-12-15 07:24:24,863 - logic_logger - INFO
..DeliveryNote[33] {Commit Constraint} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66ba70  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,863 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b39b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,866 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 33, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70cb50  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,866 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 33, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70cb50  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,866 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 33, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70cb50  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,866 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula grand_total_share} id: None, delivery_note_id: 33, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 100.00  row: 0x10e70cb50  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,866 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula unbilled_amount} id: None, delivery_note_id: 33, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70cb50  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,866 - logic_logger - INFO
....DeliveryNote[33] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count, uninvoiced_share, unbilled_line_total} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668500  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,867 - logic_logger - INFO
....DeliveryNote[33] {Formula bypass_extra_amount} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668500  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,867 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b39b0)   										 - 2026-12-15 07:24:24,867 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b39b0)   										 - 2026-12-15 07:24:24,867 - logic_logger - INFO
....DeliveryNote[33] {Commit Constraint} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668500  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,867 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1d00) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,871 - logic_logger - INFO
..DeliveryNote[33] {Update - client} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b200  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,871 - logic_logger - INFO
..DeliveryNote[33] {Formula bypass_extra_amount} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [100.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b200  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,872 - logic_logger - INFO
..DeliveryNote[33] {Formula unbilled_amount} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount:  [0.00-->] 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [100.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b200  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,872 - logic_logger - INFO
....CustomerCompany[121] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 121, customer_id: 171, company_id: 122, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 100.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,872 - logic_logger - INFO
....CustomerCompany[121] {Formula outstanding} id: 121, customer_id: 171, company_id: 122, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 100.00, outstanding:  [0.00-->] 100.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,872 - logic_logger - INFO
....CustomerCompany[121] {Formula outstanding_ignoring_sales_orders} id: 121, customer_id: 171, company_id: 122, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 100.00, outstanding:  [0.00-->] 100.00, outstanding_ignoring_sales_orders:  [0.00-->] 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,872 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1d00)   										 - 2026-12-15 07:24:24,872 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1d00)   										 - 2026-12-15 07:24:24,873 - logic_logger - INFO
..DeliveryNote[33] {Commit Constraint} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount:  [0.00-->] 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [100.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b200  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,873 - logic_logger - INFO
..DeliveryNote[33] {credit check passed: outstanding 100.00 <= limit 1000.00} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount:  [0.00-->] 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [100.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b200  session: 0x10f5b1d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,873 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3350) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,877 - logic_logger - INFO
..SalesInvoice[None] {Insert - client} id: None, customer_id: 171, company_id: 122, grand_total: 0, is_return: 1, is_opening: 0, docstatus: 0, unlinked_line_count: None  row: 0x11885d450  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,877 - logic_logger - INFO
..SalesInvoice[None] {server_defaults: unlinked_line_count } id: None, customer_id: 171, company_id: 122, grand_total: 0, is_return: 1, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x11885d450  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,877 - logic_logger - INFO
..SalesInvoice[None] {server aggregate_defaults: unlinked_line_count } id: None, customer_id: 171, company_id: 122, grand_total: 0, is_return: 1, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x11885d450  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,877 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3350)   										 - 2026-12-15 07:24:24,877 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3350)   										 - 2026-12-15 07:24:24,878 - logic_logger - INFO
..SalesInvoice[28] {Commit Constraint} id: 28, customer_id: 171, company_id: 122, grand_total: 0, is_return: 1, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x11885d450  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,878 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2580) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,881 - logic_logger - INFO
..SalesInvoiceItem[None] {Insert - client} id: None, sales_invoice_id: 28, qty: 4, sales_order_id: None, delivery_note_item_id: 35, counts_as_billed: None  row: 0x10f55d6d0  session: 0x10f5b2580  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,881 - logic_logger - INFO
..SalesInvoiceItem[None] {server_defaults: counts_as_billed } id: None, sales_invoice_id: 28, qty: 4, sales_order_id: None, delivery_note_item_id: 35, counts_as_billed: 0  row: 0x10f55d6d0  session: 0x10f5b2580  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,881 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2580)   										 - 2026-12-15 07:24:24,881 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2580)   										 - 2026-12-15 07:24:24,881 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3240) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,884 - logic_logger - INFO
..SalesInvoice[28] {Update - client} id: 28, customer_id: 171, company_id: 122, grand_total: 0.00, is_return: 1, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 0  row: 0x11885edf0  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,885 - logic_logger - INFO
....LedgerEntry[None] {server_defaults: debit credit is_cancelled amount } id: None, customer_id: None, company_id: None, customer_company_id: None, debit: 0, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70cec0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,885 - logic_logger - INFO
....LedgerEntry[None] {Insert - Sales Invoice submitted} id: None, customer_id: 171, company_id: 122, customer_company_id: None, debit: 0, credit: 0.00, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70cec0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,885 - logic_logger - INFO
....SalesInvoiceItem[28] {Update - Cascading sales_invoice.docstatus (,...)} id: 28, sales_invoice_id: 28, qty: 4.0000, sales_order_id: None, delivery_note_item_id: 35, counts_as_billed: 0  row: 0x1188437d0  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,886 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3240)   										 - 2026-12-15 07:24:24,886 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3240)   										 - 2026-12-15 07:24:24,887 - logic_logger - INFO
..SalesInvoice[28] {Commit Constraint} id: 28, customer_id: 171, company_id: 122, grand_total: 0.00, is_return: 1, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 0  row: 0x11885edf0  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,887 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b38a0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,892 - logic_logger - INFO
..SalesInvoice[None] {Insert - client} id: None, customer_id: 171, company_id: 122, grand_total: 0, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: None  row: 0x11885f250  session: 0x10f5b38a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,892 - logic_logger - INFO
..SalesInvoice[None] {server_defaults: unlinked_line_count } id: None, customer_id: 171, company_id: 122, grand_total: 0, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x11885f250  session: 0x10f5b38a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,892 - logic_logger - INFO
..SalesInvoice[None] {server aggregate_defaults: unlinked_line_count } id: None, customer_id: 171, company_id: 122, grand_total: 0, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x11885f250  session: 0x10f5b38a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,892 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b38a0)   										 - 2026-12-15 07:24:24,893 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b38a0)   										 - 2026-12-15 07:24:24,893 - logic_logger - INFO
..SalesInvoice[29] {Commit Constraint} id: 29, customer_id: 171, company_id: 122, grand_total: 0, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x11885f250  session: 0x10f5b38a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,893 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3680) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,896 - logic_logger - INFO
..SalesInvoiceItem[None] {Insert - client} id: None, sales_invoice_id: 29, qty: 4, sales_order_id: None, delivery_note_item_id: 35, counts_as_billed: None  row: 0x10f65ed50  session: 0x10f5b3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,896 - logic_logger - INFO
..SalesInvoiceItem[None] {server_defaults: counts_as_billed } id: None, sales_invoice_id: 29, qty: 4, sales_order_id: None, delivery_note_item_id: 35, counts_as_billed: 0  row: 0x10f65ed50  session: 0x10f5b3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,896 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3680)   										 - 2026-12-15 07:24:24,897 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3680)   										 - 2026-12-15 07:24:24,897 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2ad0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,900 - logic_logger - INFO
..SalesInvoice[29] {Update - client} id: 29, customer_id: 171, company_id: 122, grand_total: 0.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 0  row: 0x10f6b0f50  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,900 - logic_logger - INFO
....LedgerEntry[None] {server_defaults: debit credit is_cancelled amount } id: None, customer_id: None, company_id: None, customer_company_id: None, debit: 0, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,900 - logic_logger - INFO
....LedgerEntry[None] {Insert - Sales Invoice submitted} id: None, customer_id: 171, company_id: 122, customer_company_id: None, debit: 0.00, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,900 - logic_logger - INFO
....SalesInvoiceItem[29] {Update - Cascading sales_invoice.docstatus (,...)} id: 29, sales_invoice_id: 29, qty: 4.0000, sales_order_id: None, delivery_note_item_id: 35, counts_as_billed: 0  row: 0x10eb3b250  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,901 - logic_logger - INFO
....SalesInvoiceItem[29] {Formula counts_as_billed} id: 29, sales_invoice_id: 29, qty: 4.0000, sales_order_id: None, delivery_note_item_id: 35, counts_as_billed:  [0-->] 1  row: 0x10eb3b250  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,901 - logic_logger - INFO
......DeliveryNoteItem[35] {Update - Adjusting delivery_note_item: billed_qty} id: 35, delivery_note_id: 33, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 4.0000, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70cb50  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,902 - logic_logger - INFO
......DeliveryNoteItem[35] {Prune Formula: grand_total_share [['net_amount', 'delivery_note.net_total', 'delivery_note.grand_total']]} id: 35, delivery_note_id: 33, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 4.0000, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70cb50  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,902 - logic_logger - INFO
......DeliveryNoteItem[35] {Formula unbilled_amount} id: 35, delivery_note_id: 33, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 4.0000, unbilled_amount:  [100.00-->] 60.000, grand_total_share: 100.00  row: 0x10e70cb50  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,902 - logic_logger - INFO
........DeliveryNote[33] {Update - Adjusting delivery_note: unbilled_line_total} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [100.00-->] 60.000, unbilled_amount: 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b200  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,902 - logic_logger - INFO
........DeliveryNote[33] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [100.00-->] 60.000, unbilled_amount: 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b200  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,902 - logic_logger - INFO
........DeliveryNote[33] {Formula unbilled_amount} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [100.00-->] 60.000, unbilled_amount:  [100.00-->] 60.000, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b200  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,902 - logic_logger - INFO
..........CustomerCompany[121] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 121, customer_id: 171, company_id: 122, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [100.00-->] 60.000, outstanding: 100.00, outstanding_ignoring_sales_orders: 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,902 - logic_logger - INFO
..........CustomerCompany[121] {Formula outstanding} id: 121, customer_id: 171, company_id: 122, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [100.00-->] 60.000, outstanding:  [100.00-->] 60.000, outstanding_ignoring_sales_orders: 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,902 - logic_logger - INFO
..........CustomerCompany[121] {Formula outstanding_ignoring_sales_orders} id: 121, customer_id: 171, company_id: 122, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [100.00-->] 60.000, outstanding:  [100.00-->] 60.000, outstanding_ignoring_sales_orders:  [100.00-->] 60.000, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,902 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2ad0)   										 - 2026-12-15 07:24:24,903 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2ad0)   										 - 2026-12-15 07:24:24,904 - logic_logger - INFO
..SalesInvoice[29] {Commit Constraint} id: 29, customer_id: 171, company_id: 122, grand_total: 0.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 0  row: 0x10f6b0f50  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,904 - logic_logger - INFO
........DeliveryNote[33] {Commit Constraint} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [100.00-->] 60.000, unbilled_amount:  [100.00-->] 60.000, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b200  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,904 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3350) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,910 - logic_logger - INFO
..SalesInvoice[29] {Update - client} id: 29, customer_id: 171, company_id: 122, grand_total: 0.00, is_return: 0, is_opening: 0, docstatus:  [1-->] 2, unlinked_line_count: 0  row: 0x1188331b0  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,910 - logic_logger - INFO
....LedgerEntry[69] {Update - Sales Invoice cancelled} id: 69, customer_id: 171, company_id: 122, customer_company_id: 121, debit: 0.00, credit: 0.00, is_cancelled:  [0-->] 1, amount: 0.00, sales_invoice_id: 29, journal_entry_account_id: None  row: 0x10e70d650  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,910 - logic_logger - INFO
....LedgerEntry[69] {Prune Formula: amount [['debit', 'credit']]} id: 69, customer_id: 171, company_id: 122, customer_company_id: 121, debit: 0.00, credit: 0.00, is_cancelled:  [0-->] 1, amount: 0.00, sales_invoice_id: 29, journal_entry_account_id: None  row: 0x10e70d650  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,910 - logic_logger - INFO
....SalesInvoiceItem[29] {Update - Cascading sales_invoice.docstatus (,...)} id: 29, sales_invoice_id: 29, qty: 4.0000, sales_order_id: None, delivery_note_item_id: 35, counts_as_billed: 1  row: 0x10e9dba50  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,911 - logic_logger - INFO
....SalesInvoiceItem[29] {Formula counts_as_billed} id: 29, sales_invoice_id: 29, qty: 4.0000, sales_order_id: None, delivery_note_item_id: 35, counts_as_billed:  [1-->] 0  row: 0x10e9dba50  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,911 - logic_logger - INFO
......DeliveryNoteItem[35] {Update - Adjusting delivery_note_item: billed_qty} id: 35, delivery_note_id: 33, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [4.0000-->] 0.0000, unbilled_amount: 60.00, grand_total_share: 100.00  row: 0x10e70d390  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,911 - logic_logger - INFO
......DeliveryNoteItem[35] {Prune Formula: grand_total_share [['net_amount', 'delivery_note.net_total', 'delivery_note.grand_total']]} id: 35, delivery_note_id: 33, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [4.0000-->] 0.0000, unbilled_amount: 60.00, grand_total_share: 100.00  row: 0x10e70d390  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,911 - logic_logger - INFO
......DeliveryNoteItem[35] {Formula unbilled_amount} id: 35, delivery_note_id: 33, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [4.0000-->] 0.0000, unbilled_amount:  [60.00-->] 100.00, grand_total_share: 100.00  row: 0x10e70d390  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,911 - logic_logger - INFO
........DeliveryNote[33] {Update - Adjusting delivery_note: unbilled_line_total} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [60.00-->] 100.00, unbilled_amount: 60.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66a8a0  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,911 - logic_logger - INFO
........DeliveryNote[33] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [60.00-->] 100.00, unbilled_amount: 60.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66a8a0  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,911 - logic_logger - INFO
........DeliveryNote[33] {Formula unbilled_amount} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [60.00-->] 100.00, unbilled_amount:  [60.00-->] 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66a8a0  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,912 - logic_logger - INFO
..........CustomerCompany[121] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 121, customer_id: 171, company_id: 122, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [60.00-->] 100.00, outstanding: 60.00, outstanding_ignoring_sales_orders: 60.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,912 - logic_logger - INFO
..........CustomerCompany[121] {Formula outstanding} id: 121, customer_id: 171, company_id: 122, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [60.00-->] 100.00, outstanding:  [60.00-->] 100.00, outstanding_ignoring_sales_orders: 60.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,912 - logic_logger - INFO
..........CustomerCompany[121] {Formula outstanding_ignoring_sales_orders} id: 121, customer_id: 171, company_id: 122, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [60.00-->] 100.00, outstanding:  [60.00-->] 100.00, outstanding_ignoring_sales_orders:  [60.00-->] 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,912 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3350)   										 - 2026-12-15 07:24:24,912 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3350)   										 - 2026-12-15 07:24:24,913 - logic_logger - INFO
..SalesInvoice[29] {Commit Constraint} id: 29, customer_id: 171, company_id: 122, grand_total: 0.00, is_return: 0, is_opening: 0, docstatus:  [1-->] 2, unlinked_line_count: 0  row: 0x1188331b0  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,913 - logic_logger - INFO
........DeliveryNote[33] {Commit Constraint} id: 33, customer_id: 171, company_id: 122, customer_company_id: 121, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [60.00-->] 100.00, unbilled_amount:  [60.00-->] 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66a8a0  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,913 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Invoice line deleted or moved to another delivery line ✅ (0.07 s)
&emsp;  Scenario: Invoice line deleted or moved to another delivery line  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a draft Delivery Note is entered for "Alice" at "Acme" with net total 200 and grand total 200  
&emsp;&emsp;    And a delivery line with qty 10 and net amount 100 is added  
&emsp;&emsp;    And a second delivery line with qty 10 and net amount 100 is added  
&emsp;&emsp;    And the Delivery Note is submitted  
&emsp;&emsp;    And a draft Sales Invoice of 0 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And an invoice line with qty 4 billing the delivery line is added  
&emsp;&emsp;    And the Sales Invoice is submitted  
&emsp;&emsp;    When the invoice line is moved to the second delivery line  
&emsp;&emsp;    Then the delivery line billed_qty is 0  
&emsp;&emsp;    And the second delivery line billed_qty is 4  
&emsp;&emsp;    When the invoice line is deleted  
&emsp;&emsp;    Then the second delivery line billed_qty is 0  

<details markdown>
<summary>Rules exercised and logic log (9 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Invoice line deleted or moved to another delivery line
```
  CustomerCompany  
    1. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    4. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  DeliveryNote  
    5. RowEvent DeliveryNote._link_customer_company()  
    6. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    7. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    8. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    9. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    10. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    11. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    12. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    13. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    14. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
    15. Derive DeliveryNoteItem.billed_qty as Sum(SalesInvoiceItem.qty Where Rule.sum(derive=models.DeliveryNoteItem.billed_qty, as_sum_of=models.SalesInvoiceItem.qty, where=lambda row: row.counts_as_billed == 1))  
  SalesInvoice  
    16. RowEvent SalesInvoice._post_sales_invoice()  
    17. Derive SalesInvoice.unlinked_line_count as Count(SalesInvoiceItem Where Rule.count(derive=models.SalesInvoice.unlinked_line_count, as_count_of=models.SalesInvoiceItem, where=lambda row: row.sales_order_id is None and row.delivery_note_item_id is None))  
  SalesInvoiceItem  
    18. Derive SalesInvoiceItem.counts_as_billed as Formula (1): <function>  
  LedgerEntry  
    19. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    20. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Invoice line deleted or moved to another delivery line (9 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b39b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,935 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 173, company_id: 123, customer_company_id: None, grand_total: 200, net_total: 200, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f66af30  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,935 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 173, company_id: 123, customer_company_id: None, grand_total: 200, net_total: 200, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66af30  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,936 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 173, company_id: 123, customer_company_id: None, grand_total: 200, net_total: 200, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66af30  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,936 - logic_logger - INFO
..DeliveryNote[None] {created CustomerCompany 122 for customer 173 / company 123} id: None, customer_id: 173, company_id: 123, customer_company_id: None, grand_total: 200, net_total: 200, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66af30  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,937 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b39b0)   										 - 2026-12-15 07:24:24,937 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b39b0)   										 - 2026-12-15 07:24:24,937 - logic_logger - INFO
..DeliveryNote[34] {Commit Constraint} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200, net_total: 200, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66af30  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,937 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,940 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 34, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70cf70  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,940 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 34, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70cf70  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,940 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 34, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70cf70  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,940 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula grand_total_share} id: None, delivery_note_id: 34, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 100.000  row: 0x10e70cf70  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,941 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula unbilled_amount} id: None, delivery_note_id: 34, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 100.000, grand_total_share: 100.000  row: 0x10e70cf70  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,941 - logic_logger - INFO
....DeliveryNote[34] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count, uninvoiced_share, unbilled_line_total} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.000, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.000, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b110  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,941 - logic_logger - INFO
....DeliveryNote[34] {Formula bypass_extra_amount} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.000, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.000, bypass_extra_amount:  [0.00-->] 100.000, so_linked_uninvoiced_share: 0.00  row: 0x10f66b110  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,941 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:24,941 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:24,942 - logic_logger - INFO
....DeliveryNote[34] {Commit Constraint} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.000, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.000, bypass_extra_amount:  [0.00-->] 100.000, so_linked_uninvoiced_share: 0.00  row: 0x10f66b110  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,942 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1bf0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,945 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 34, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70cb50  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,945 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 34, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70cb50  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,945 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 34, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70cb50  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,945 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula grand_total_share} id: None, delivery_note_id: 34, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 100.000  row: 0x10e70cb50  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,946 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula unbilled_amount} id: None, delivery_note_id: 34, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 100.000, grand_total_share: 100.000  row: 0x10e70cb50  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,946 - logic_logger - INFO
....DeliveryNote[34] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count, uninvoiced_share, unbilled_line_total} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [100.00-->] 200.000, unbilled_amount: 0.00, unlinked_line_count:  [1-->] 2, no_invoice_line_count:  [1-->] 2, uninvoiced_share:  [100.00-->] 200.000, bypass_extra_amount: 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6696d0  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,946 - logic_logger - INFO
....DeliveryNote[34] {Formula bypass_extra_amount} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [100.00-->] 200.000, unbilled_amount: 0.00, unlinked_line_count:  [1-->] 2, no_invoice_line_count:  [1-->] 2, uninvoiced_share:  [100.00-->] 200.000, bypass_extra_amount:  [100.00-->] 200.000, so_linked_uninvoiced_share: 0.00  row: 0x10f6696d0  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,946 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:24,946 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:24,947 - logic_logger - INFO
....DeliveryNote[34] {Commit Constraint} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [100.00-->] 200.000, unbilled_amount: 0.00, unlinked_line_count:  [1-->] 2, no_invoice_line_count:  [1-->] 2, uninvoiced_share:  [100.00-->] 200.000, bypass_extra_amount:  [100.00-->] 200.000, so_linked_uninvoiced_share: 0.00  row: 0x10f6696d0  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,947 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3020) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,950 - logic_logger - INFO
..DeliveryNote[34] {Update - client} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 200.00, unbilled_amount: 0.00, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 200.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66ae40  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,950 - logic_logger - INFO
..DeliveryNote[34] {Formula bypass_extra_amount} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 200.00, unbilled_amount: 0.00, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount:  [200.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66ae40  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,951 - logic_logger - INFO
..DeliveryNote[34] {Formula unbilled_amount} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 200.00, unbilled_amount:  [0.00-->] 200.00, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount:  [200.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66ae40  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,951 - logic_logger - INFO
....CustomerCompany[122] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 200.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,951 - logic_logger - INFO
....CustomerCompany[122] {Formula outstanding} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 200.00, outstanding:  [0.00-->] 200.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,951 - logic_logger - INFO
....CustomerCompany[122] {Formula outstanding_ignoring_sales_orders} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 200.00, outstanding:  [0.00-->] 200.00, outstanding_ignoring_sales_orders:  [0.00-->] 200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,951 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3020)   										 - 2026-12-15 07:24:24,951 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3020)   										 - 2026-12-15 07:24:24,952 - logic_logger - INFO
..DeliveryNote[34] {Commit Constraint} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 200.00, unbilled_amount:  [0.00-->] 200.00, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount:  [200.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66ae40  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,952 - logic_logger - INFO
..DeliveryNote[34] {credit check passed: outstanding 200.00 <= limit 1000.00} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 200.00, unbilled_amount:  [0.00-->] 200.00, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount:  [200.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66ae40  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,953 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b19d0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,956 - logic_logger - INFO
..SalesInvoice[None] {Insert - client} id: None, customer_id: 173, company_id: 123, grand_total: 0, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: None  row: 0x11885e3f0  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,956 - logic_logger - INFO
..SalesInvoice[None] {server_defaults: unlinked_line_count } id: None, customer_id: 173, company_id: 123, grand_total: 0, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x11885e3f0  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,956 - logic_logger - INFO
..SalesInvoice[None] {server aggregate_defaults: unlinked_line_count } id: None, customer_id: 173, company_id: 123, grand_total: 0, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x11885e3f0  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,956 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b19d0)   										 - 2026-12-15 07:24:24,956 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b19d0)   										 - 2026-12-15 07:24:24,957 - logic_logger - INFO
..SalesInvoice[30] {Commit Constraint} id: 30, customer_id: 173, company_id: 123, grand_total: 0, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x11885e3f0  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,957 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b17b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,960 - logic_logger - INFO
..SalesInvoiceItem[None] {Insert - client} id: None, sales_invoice_id: 30, qty: 4, sales_order_id: None, delivery_note_item_id: 36, counts_as_billed: None  row: 0x10e3faed0  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,960 - logic_logger - INFO
..SalesInvoiceItem[None] {server_defaults: counts_as_billed } id: None, sales_invoice_id: 30, qty: 4, sales_order_id: None, delivery_note_item_id: 36, counts_as_billed: 0  row: 0x10e3faed0  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,960 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b17b0)   										 - 2026-12-15 07:24:24,960 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b17b0)   										 - 2026-12-15 07:24:24,960 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2470) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,964 - logic_logger - INFO
..SalesInvoice[30] {Update - client} id: 30, customer_id: 173, company_id: 123, grand_total: 0.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 0  row: 0x11885c2d0  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,964 - logic_logger - INFO
....LedgerEntry[None] {server_defaults: debit credit is_cancelled amount } id: None, customer_id: None, company_id: None, customer_company_id: None, debit: 0, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b2470  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,964 - logic_logger - INFO
....LedgerEntry[None] {Insert - Sales Invoice submitted} id: None, customer_id: 173, company_id: 123, customer_company_id: None, debit: 0.00, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d230  session: 0x10f5b2470  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:24,964 - logic_logger - INFO
....SalesInvoiceItem[30] {Update - Cascading sales_invoice.docstatus (,...)} id: 30, sales_invoice_id: 30, qty: 4.0000, sales_order_id: None, delivery_note_item_id: 36, counts_as_billed: 0  row: 0x11887cb50  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,965 - logic_logger - INFO
....SalesInvoiceItem[30] {Formula counts_as_billed} id: 30, sales_invoice_id: 30, qty: 4.0000, sales_order_id: None, delivery_note_item_id: 36, counts_as_billed:  [0-->] 1  row: 0x11887cb50  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,965 - logic_logger - INFO
......DeliveryNoteItem[36] {Update - Adjusting delivery_note_item: billed_qty} id: 36, delivery_note_id: 34, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 4.0000, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70d7b0  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,965 - logic_logger - INFO
......DeliveryNoteItem[36] {Prune Formula: grand_total_share [['net_amount', 'delivery_note.net_total', 'delivery_note.grand_total']]} id: 36, delivery_note_id: 34, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 4.0000, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70d7b0  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,965 - logic_logger - INFO
......DeliveryNoteItem[36] {Formula unbilled_amount} id: 36, delivery_note_id: 34, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 4.0000, unbilled_amount:  [100.00-->] 60.000, grand_total_share: 100.00  row: 0x10e70d7b0  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,965 - logic_logger - INFO
........DeliveryNote[34] {Update - Adjusting delivery_note: unbilled_line_total} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [200.00-->] 160.000, unbilled_amount: 200.00, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668320  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,965 - logic_logger - INFO
........DeliveryNote[34] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [200.00-->] 160.000, unbilled_amount: 200.00, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668320  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,965 - logic_logger - INFO
........DeliveryNote[34] {Formula unbilled_amount} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [200.00-->] 160.000, unbilled_amount:  [200.00-->] 160.000, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668320  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,966 - logic_logger - INFO
..........CustomerCompany[122] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [200.00-->] 160.000, outstanding: 200.00, outstanding_ignoring_sales_orders: 200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d650  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,966 - logic_logger - INFO
..........CustomerCompany[122] {Formula outstanding} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [200.00-->] 160.000, outstanding:  [200.00-->] 160.000, outstanding_ignoring_sales_orders: 200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d650  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,966 - logic_logger - INFO
..........CustomerCompany[122] {Formula outstanding_ignoring_sales_orders} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [200.00-->] 160.000, outstanding:  [200.00-->] 160.000, outstanding_ignoring_sales_orders:  [200.00-->] 160.000, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d650  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,966 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2470)   										 - 2026-12-15 07:24:24,966 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2470)   										 - 2026-12-15 07:24:24,968 - logic_logger - INFO
..SalesInvoice[30] {Commit Constraint} id: 30, customer_id: 173, company_id: 123, grand_total: 0.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 0  row: 0x11885c2d0  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,968 - logic_logger - INFO
........DeliveryNote[34] {Commit Constraint} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [200.00-->] 160.000, unbilled_amount:  [200.00-->] 160.000, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668320  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,968 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b17b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,972 - logic_logger - INFO
..SalesInvoiceItem[30] {Update - client} id: 30, sales_invoice_id: 30, qty: 4.0000, sales_order_id: None, delivery_note_item_id:  [36-->] 37, counts_as_billed: 1  row: 0x10eb46bd0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,972 - logic_logger - INFO
..SalesInvoiceItem[30] {Prune Formula: counts_as_billed [['sales_invoice.docstatus', 'sales_invoice.is_return']]} id: 30, sales_invoice_id: 30, qty: 4.0000, sales_order_id: None, delivery_note_item_id:  [36-->] 37, counts_as_billed: 1  row: 0x10eb46bd0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,972 - logic_logger - INFO
....DeliveryNoteItem[37] {Update - Adjusting delivery_note_item: billed_qty, billed_qty} id: 37, delivery_note_id: 34, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 4.0000, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70cb50  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,973 - logic_logger - INFO
....DeliveryNoteItem[37] {Prune Formula: grand_total_share [['net_amount', 'delivery_note.net_total', 'delivery_note.grand_total']]} id: 37, delivery_note_id: 34, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 4.0000, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70cb50  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,973 - logic_logger - INFO
....DeliveryNoteItem[37] {Formula unbilled_amount} id: 37, delivery_note_id: 34, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 4.0000, unbilled_amount:  [100.00-->] 60.000, grand_total_share: 100.00  row: 0x10e70cb50  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,973 - logic_logger - INFO
......DeliveryNote[34] {Update - Adjusting delivery_note: unbilled_line_total} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [160.00-->] 120.000, unbilled_amount: 160.00, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b110  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,973 - logic_logger - INFO
......DeliveryNote[34] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [160.00-->] 120.000, unbilled_amount: 160.00, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b110  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,973 - logic_logger - INFO
......DeliveryNote[34] {Formula unbilled_amount} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [160.00-->] 120.000, unbilled_amount:  [160.00-->] 120.000, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b110  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,973 - logic_logger - INFO
........CustomerCompany[122] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [160.00-->] 120.000, outstanding: 160.00, outstanding_ignoring_sales_orders: 160.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,973 - logic_logger - INFO
........CustomerCompany[122] {Formula outstanding} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [160.00-->] 120.000, outstanding:  [160.00-->] 120.000, outstanding_ignoring_sales_orders: 160.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,973 - logic_logger - INFO
........CustomerCompany[122] {Formula outstanding_ignoring_sales_orders} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [160.00-->] 120.000, outstanding:  [160.00-->] 120.000, outstanding_ignoring_sales_orders:  [160.00-->] 120.000, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,973 - logic_logger - INFO
....DeliveryNoteItem[36] {Update - Adjusting Old delivery_note_item} id: 36, delivery_note_id: 34, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [4.0000-->] 0.0000, unbilled_amount: 60.00, grand_total_share: 100.00  row: 0x10e70d390  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,974 - logic_logger - INFO
....DeliveryNoteItem[36] {Prune Formula: grand_total_share [['net_amount', 'delivery_note.net_total', 'delivery_note.grand_total']]} id: 36, delivery_note_id: 34, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [4.0000-->] 0.0000, unbilled_amount: 60.00, grand_total_share: 100.00  row: 0x10e70d390  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,974 - logic_logger - INFO
....DeliveryNoteItem[36] {Formula unbilled_amount} id: 36, delivery_note_id: 34, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [4.0000-->] 0.0000, unbilled_amount:  [60.00-->] 100.000, grand_total_share: 100.00  row: 0x10e70d390  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,974 - logic_logger - INFO
......DeliveryNote[34] {Update - Adjusting delivery_note: unbilled_line_total} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [120.000-->] 160.000, unbilled_amount: 120.000, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b110  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,974 - logic_logger - INFO
......DeliveryNote[34] {Event nesting suppressed: _link_customer_company} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [120.000-->] 160.000, unbilled_amount: 120.000, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b110  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,974 - logic_logger - INFO
......DeliveryNote[34] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [120.000-->] 160.000, unbilled_amount: 120.000, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b110  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,974 - logic_logger - INFO
......DeliveryNote[34] {Formula unbilled_amount} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [120.000-->] 160.000, unbilled_amount:  [120.000-->] 160.000, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b110  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,974 - logic_logger - INFO
........CustomerCompany[122] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [120.000-->] 160.000, outstanding: 120.000, outstanding_ignoring_sales_orders: 120.000, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,974 - logic_logger - INFO
........CustomerCompany[122] {Formula outstanding} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [120.000-->] 160.000, outstanding:  [120.000-->] 160.000, outstanding_ignoring_sales_orders: 120.000, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,974 - logic_logger - INFO
........CustomerCompany[122] {Formula outstanding_ignoring_sales_orders} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [120.000-->] 160.000, outstanding:  [120.000-->] 160.000, outstanding_ignoring_sales_orders:  [120.000-->] 160.000, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,974 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b17b0)   										 - 2026-12-15 07:24:24,975 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b17b0)   										 - 2026-12-15 07:24:24,975 - logic_logger - INFO
......DeliveryNote[34] {Commit Constraint} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total: 160.000, unbilled_amount: 160.000, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b110  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,975 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1ae0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:24,983 - logic_logger - INFO
..SalesInvoiceItem[30] {Delete - client} id: 30, sales_invoice_id: 30, qty: 4.0000, sales_order_id: None, delivery_note_item_id: 37, counts_as_billed: 1  row: 0x10e98d850  session: 0x10f5b1ae0  ins_upd_dlt: dlt, initial: dlt - 2026-12-15 07:24:24,983 - logic_logger - INFO
....DeliveryNoteItem[37] {Update - Adjusting delivery_note_item: billed_qty} id: 37, delivery_note_id: 34, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [4.0000-->] 0.0000, unbilled_amount: 60.00, grand_total_share: 100.00  row: 0x10e70db20  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,983 - logic_logger - INFO
....DeliveryNoteItem[37] {Prune Formula: grand_total_share [['net_amount', 'delivery_note.net_total', 'delivery_note.grand_total']]} id: 37, delivery_note_id: 34, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [4.0000-->] 0.0000, unbilled_amount: 60.00, grand_total_share: 100.00  row: 0x10e70db20  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,983 - logic_logger - INFO
....DeliveryNoteItem[37] {Formula unbilled_amount} id: 37, delivery_note_id: 34, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [4.0000-->] 0.0000, unbilled_amount:  [60.00-->] 100.000, grand_total_share: 100.00  row: 0x10e70db20  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,983 - logic_logger - INFO
......DeliveryNote[34] {Update - Adjusting delivery_note: unbilled_line_total} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [160.00-->] 200.000, unbilled_amount: 160.00, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66af30  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,984 - logic_logger - INFO
......DeliveryNote[34] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [160.00-->] 200.000, unbilled_amount: 160.00, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66af30  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,984 - logic_logger - INFO
......DeliveryNote[34] {Formula unbilled_amount} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [160.00-->] 200.000, unbilled_amount:  [160.00-->] 200.000, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66af30  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,984 - logic_logger - INFO
........CustomerCompany[122] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [160.00-->] 200.000, outstanding: 160.00, outstanding_ignoring_sales_orders: 160.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,984 - logic_logger - INFO
........CustomerCompany[122] {Formula outstanding} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [160.00-->] 200.000, outstanding:  [160.00-->] 200.000, outstanding_ignoring_sales_orders: 160.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,984 - logic_logger - INFO
........CustomerCompany[122] {Formula outstanding_ignoring_sales_orders} id: 122, customer_id: 173, company_id: 123, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [160.00-->] 200.000, outstanding:  [160.00-->] 200.000, outstanding_ignoring_sales_orders:  [160.00-->] 200.000, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,984 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:24,984 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:24,985 - logic_logger - INFO
......DeliveryNote[34] {Commit Constraint} id: 34, customer_id: 173, company_id: 123, customer_company_id: 122, grand_total: 200.00, net_total: 200.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [160.00-->] 200.000, unbilled_amount:  [160.00-->] 200.000, unlinked_line_count: 2, no_invoice_line_count: 2, uninvoiced_share: 200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66af30  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:24,985 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Delivery lines linked to a Sales Order or Invoice are not unbilled ✅ (0.05 s)
&emsp;  Scenario: Delivery lines linked to a Sales Order or Invoice are not unbilled  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a submitted Sales Order of 100 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And a draft Delivery Note is entered for "Alice" at "Acme" with net total 100 and grand total 100  
&emsp;&emsp;    And a delivery line with qty 10 and net amount 100 is added  
&emsp;&emsp;    And the Delivery Note is submitted  
&emsp;&emsp;    Then the unbilled_delivery_amount for "Alice" at "Acme" is 100  
&emsp;&emsp;    When the delivery line is linked to the Sales Order  
&emsp;&emsp;    Then the unbilled_delivery_amount for "Alice" at "Acme" is 0  
&emsp;&emsp;    And the Delivery Note unlinked_line_count is 0  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Delivery lines linked to a Sales Order or Invoice are not unbilled
```
  CustomerCompany  
    1. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
    4. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  SalesOrder  
    5. Derive SalesOrder.open_amount as Formula (1): <function>  
    6. RowEvent SalesOrder._link_customer_company()  
  DeliveryNote  
    7. RowEvent DeliveryNote._link_customer_company()  
    8. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    9. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    10. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    11. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    12. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    13. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    14. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    15. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    16. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
```
**Logic Log** in Scenario: Delivery lines linked to a Sales Order or Invoice are not unbilled (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3680) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,004 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 175, company_id: 124, customer_company_id: None, grand_total: 100, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x11885e2b0  session: 0x10f5b3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,004 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 175, company_id: 124, customer_company_id: None, grand_total: 100, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x11885e2b0  session: 0x10f5b3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,004 - logic_logger - INFO
..SalesOrder[None] {created CustomerCompany 123 for customer 175 / company 124} id: None, customer_id: 175, company_id: 124, customer_company_id: None, grand_total: 100, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x11885e2b0  session: 0x10f5b3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,005 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 100  row: 0x11885e2b0  session: 0x10f5b3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,005 - logic_logger - INFO
....CustomerCompany[123] {Update - Adjusting customer_company: open_sales_order_amount} id: 123, customer_id: 175, company_id: 124, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 100.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,005 - logic_logger - INFO
....CustomerCompany[123] {Formula outstanding} id: 123, customer_id: 175, company_id: 124, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 100.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 100.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,005 - logic_logger - INFO
....CustomerCompany[123] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 123, customer_id: 175, company_id: 124, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 100.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 100.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,005 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3680)   										 - 2026-12-15 07:24:25,005 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3680)   										 - 2026-12-15 07:24:25,006 - logic_logger - INFO
..SalesOrder[53] {Commit Constraint} id: 53, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 100  row: 0x11885e2b0  session: 0x10f5b3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,006 - logic_logger - INFO
..SalesOrder[53] {credit check passed: outstanding 100.00 <= limit 1000.00} id: 53, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 100  row: 0x11885e2b0  session: 0x10f5b3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,006 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2ad0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,009 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 175, company_id: 124, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f66ae40  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,009 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 175, company_id: 124, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66ae40  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,009 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 175, company_id: 124, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66ae40  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,010 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2ad0)   										 - 2026-12-15 07:24:25,010 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2ad0)   										 - 2026-12-15 07:24:25,011 - logic_logger - INFO
..DeliveryNote[35] {Commit Constraint} id: 35, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66ae40  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,011 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2140) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,014 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 35, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70de90  session: 0x10f5b2140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,014 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 35, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70de90  session: 0x10f5b2140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,014 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 35, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70de90  session: 0x10f5b2140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,014 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula grand_total_share} id: None, delivery_note_id: 35, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 100.00  row: 0x10e70de90  session: 0x10f5b2140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,015 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula unbilled_amount} id: None, delivery_note_id: 35, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70de90  session: 0x10f5b2140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,015 - logic_logger - INFO
....DeliveryNote[35] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count, uninvoiced_share, unbilled_line_total} id: 35, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66bc50  session: 0x10f5b2140  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,015 - logic_logger - INFO
....DeliveryNote[35] {Formula bypass_extra_amount} id: 35, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66bc50  session: 0x10f5b2140  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,015 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2140)   										 - 2026-12-15 07:24:25,015 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2140)   										 - 2026-12-15 07:24:25,016 - logic_logger - INFO
....DeliveryNote[35] {Commit Constraint} id: 35, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66bc50  session: 0x10f5b2140  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,016 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3bd0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,020 - logic_logger - INFO
..DeliveryNote[35] {Update - client} id: 35, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b020  session: 0x10f5b3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,020 - logic_logger - INFO
..DeliveryNote[35] {Formula bypass_extra_amount} id: 35, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [100.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b020  session: 0x10f5b3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,020 - logic_logger - INFO
..DeliveryNote[35] {Formula unbilled_amount} id: 35, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount:  [0.00-->] 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [100.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b020  session: 0x10f5b3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,020 - logic_logger - INFO
....CustomerCompany[123] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 123, customer_id: 175, company_id: 124, ledger_balance: 0.00, open_sales_order_amount: 100.00, unbilled_delivery_amount:  [0.00-->] 100.00, outstanding: 100.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70de90  session: 0x10f5b3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,020 - logic_logger - INFO
....CustomerCompany[123] {Formula outstanding} id: 123, customer_id: 175, company_id: 124, ledger_balance: 0.00, open_sales_order_amount: 100.00, unbilled_delivery_amount:  [0.00-->] 100.00, outstanding:  [100.00-->] 200.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70de90  session: 0x10f5b3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,020 - logic_logger - INFO
....CustomerCompany[123] {Formula outstanding_ignoring_sales_orders} id: 123, customer_id: 175, company_id: 124, ledger_balance: 0.00, open_sales_order_amount: 100.00, unbilled_delivery_amount:  [0.00-->] 100.00, outstanding:  [100.00-->] 200.00, outstanding_ignoring_sales_orders:  [0.00-->] 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70de90  session: 0x10f5b3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,020 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3bd0)   										 - 2026-12-15 07:24:25,021 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3bd0)   										 - 2026-12-15 07:24:25,021 - logic_logger - INFO
..DeliveryNote[35] {Commit Constraint} id: 35, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount:  [0.00-->] 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [100.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b020  session: 0x10f5b3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,021 - logic_logger - INFO
..DeliveryNote[35] {credit check passed: outstanding 200.00 <= limit 1000.00} id: 35, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount:  [0.00-->] 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [100.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b020  session: 0x10f5b3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,022 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3350) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,029 - logic_logger - INFO
..DeliveryNoteItem[38] {Update - client} id: 38, delivery_note_id: 35, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id:  [None-->] 53, sales_invoice_id: None, billed_qty: 0.0000, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70df40  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,029 - logic_logger - INFO
..DeliveryNoteItem[38] {Prune Formula: grand_total_share [['net_amount', 'delivery_note.net_total', 'delivery_note.grand_total']]} id: 38, delivery_note_id: 35, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id:  [None-->] 53, sales_invoice_id: None, billed_qty: 0.0000, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70df40  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,029 - logic_logger - INFO
..DeliveryNoteItem[38] {Formula unbilled_amount} id: 38, delivery_note_id: 35, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id:  [None-->] 53, sales_invoice_id: None, billed_qty: 0.0000, unbilled_amount:  [100.00-->] 0, grand_total_share: 100.00  row: 0x10e70df40  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,029 - logic_logger - INFO
....DeliveryNote[35] {Update - Adjusting delivery_note: unlinked_line_count, so_linked_uninvoiced_share, unbilled_line_total} id: 35, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [100.00-->] 0.00, unbilled_amount: 100.00, unlinked_line_count:  [1-->] 0, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share:  [0.00-->] 100.00  row: 0x10f607b60  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,029 - logic_logger - INFO
....DeliveryNote[35] {Formula bypass_extra_amount} id: 35, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [100.00-->] 0.00, unbilled_amount: 100.00, unlinked_line_count:  [1-->] 0, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share:  [0.00-->] 100.00  row: 0x10f607b60  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,029 - logic_logger - INFO
....DeliveryNote[35] {Formula unbilled_amount} id: 35, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [100.00-->] 0.00, unbilled_amount:  [100.00-->] 0.00, unlinked_line_count:  [1-->] 0, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share:  [0.00-->] 100.00  row: 0x10f607b60  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,029 - logic_logger - INFO
......CustomerCompany[123] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 123, customer_id: 175, company_id: 124, ledger_balance: 0.00, open_sales_order_amount: 100.00, unbilled_delivery_amount:  [100.00-->] 0.00, outstanding: 200.00, outstanding_ignoring_sales_orders: 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70db20  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,029 - logic_logger - INFO
......CustomerCompany[123] {Formula outstanding} id: 123, customer_id: 175, company_id: 124, ledger_balance: 0.00, open_sales_order_amount: 100.00, unbilled_delivery_amount:  [100.00-->] 0.00, outstanding:  [200.00-->] 100.00, outstanding_ignoring_sales_orders: 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70db20  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,029 - logic_logger - INFO
......CustomerCompany[123] {Formula outstanding_ignoring_sales_orders} id: 123, customer_id: 175, company_id: 124, ledger_balance: 0.00, open_sales_order_amount: 100.00, unbilled_delivery_amount:  [100.00-->] 0.00, outstanding:  [200.00-->] 100.00, outstanding_ignoring_sales_orders:  [100.00-->] 0, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70db20  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,030 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3350)   										 - 2026-12-15 07:24:25,030 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3350)   										 - 2026-12-15 07:24:25,031 - logic_logger - INFO
....DeliveryNote[35] {Commit Constraint} id: 35, customer_id: 175, company_id: 124, customer_company_id: 123, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [100.00-->] 0.00, unbilled_amount:  [100.00-->] 0.00, unlinked_line_count:  [1-->] 0, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share:  [0.00-->] 100.00  row: 0x10f607b60  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,031 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Closed Delivery Note and moved Delivery Note ✅ (0.07 s)
&emsp;  Scenario: Closed Delivery Note and moved Delivery Note  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a draft Delivery Note is entered for "Alice" at "Acme" with net total 100 and grand total 100  
&emsp;&emsp;    And a delivery line with qty 10 and net amount 100 is added  
&emsp;&emsp;    And the Delivery Note is submitted  
&emsp;&emsp;    And the Delivery Note is moved to customer "Bob"  
&emsp;&emsp;    Then the unbilled_delivery_amount for "Alice" at "Acme" is 0  
&emsp;&emsp;    And the unbilled_delivery_amount for "Bob" at "Acme" is 100  
&emsp;&emsp;    When the Delivery Note status is changed to "Closed"  
&emsp;&emsp;    Then the unbilled_delivery_amount for "Bob" at "Acme" is 0  
&emsp;&emsp;    When the delivery line is deleted  
&emsp;&emsp;    And the Delivery Note status is changed to "Submitted"  
&emsp;&emsp;    Then the unbilled_delivery_amount for "Bob" at "Acme" is 0  

<details markdown>
<summary>Rules exercised and logic log (7 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Closed Delivery Note and moved Delivery Note
```
  CustomerCompany  
    1. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  DeliveryNote  
    4. RowEvent DeliveryNote._link_customer_company()  
    5. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    6. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    7. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    8. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    9. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    10. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    11. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    12. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    13. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
```
**Logic Log** in Scenario: Closed Delivery Note and moved Delivery Note (7 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,057 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 177, company_id: 125, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f686e40  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,057 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 177, company_id: 125, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f686e40  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,057 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 177, company_id: 125, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f686e40  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,057 - logic_logger - INFO
..DeliveryNote[None] {created CustomerCompany 124 for customer 177 / company 125} id: None, customer_id: 177, company_id: 125, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f686e40  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,058 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,059 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,059 - logic_logger - INFO
..DeliveryNote[36] {Commit Constraint} id: 36, customer_id: 177, company_id: 125, customer_company_id: 124, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f686e40  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,059 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2cf0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,063 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 36, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70db20  session: 0x10f5b2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,063 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 36, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70db20  session: 0x10f5b2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,063 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 36, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70db20  session: 0x10f5b2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,063 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula grand_total_share} id: None, delivery_note_id: 36, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 100.00  row: 0x10e70db20  session: 0x10f5b2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,063 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula unbilled_amount} id: None, delivery_note_id: 36, qty: 10, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70db20  session: 0x10f5b2cf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,063 - logic_logger - INFO
....DeliveryNote[36] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count, uninvoiced_share, unbilled_line_total} id: 36, customer_id: 177, company_id: 125, customer_company_id: 124, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6854f0  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,063 - logic_logger - INFO
....DeliveryNote[36] {Formula bypass_extra_amount} id: 36, customer_id: 177, company_id: 125, customer_company_id: 124, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6854f0  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,064 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2cf0)   										 - 2026-12-15 07:24:25,064 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2cf0)   										 - 2026-12-15 07:24:25,064 - logic_logger - INFO
....DeliveryNote[36] {Commit Constraint} id: 36, customer_id: 177, company_id: 125, customer_company_id: 124, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6854f0  session: 0x10f5b2cf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,064 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1ae0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,068 - logic_logger - INFO
..DeliveryNote[36] {Update - client} id: 36, customer_id: 177, company_id: 125, customer_company_id: 124, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f684050  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,068 - logic_logger - INFO
..DeliveryNote[36] {Formula bypass_extra_amount} id: 36, customer_id: 177, company_id: 125, customer_company_id: 124, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [100.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f684050  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,069 - logic_logger - INFO
..DeliveryNote[36] {Formula unbilled_amount} id: 36, customer_id: 177, company_id: 125, customer_company_id: 124, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount:  [0.00-->] 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [100.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f684050  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,069 - logic_logger - INFO
....CustomerCompany[124] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 124, customer_id: 177, company_id: 125, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 100.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70df40  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,069 - logic_logger - INFO
....CustomerCompany[124] {Formula outstanding} id: 124, customer_id: 177, company_id: 125, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 100.00, outstanding:  [0.00-->] 100.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70df40  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,069 - logic_logger - INFO
....CustomerCompany[124] {Formula outstanding_ignoring_sales_orders} id: 124, customer_id: 177, company_id: 125, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 100.00, outstanding:  [0.00-->] 100.00, outstanding_ignoring_sales_orders:  [0.00-->] 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70df40  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,069 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:25,069 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:25,070 - logic_logger - INFO
..DeliveryNote[36] {Commit Constraint} id: 36, customer_id: 177, company_id: 125, customer_company_id: 124, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount:  [0.00-->] 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [100.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f684050  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,070 - logic_logger - INFO
..DeliveryNote[36] {credit check passed: outstanding 100.00 <= limit 1000.00} id: 36, customer_id: 177, company_id: 125, customer_company_id: 124, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 100.00, unbilled_amount:  [0.00-->] 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount:  [100.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f684050  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,070 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b17b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,074 - logic_logger - INFO
..DeliveryNote[36] {Update - client} id: 36, customer_id:  [177-->] 178, company_id: 125, customer_company_id: 124, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total: 100.00, unbilled_amount: 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6856d0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,074 - logic_logger - INFO
..DeliveryNote[36] {created CustomerCompany 125 for customer 178 / company 125} id: 36, customer_id:  [177-->] 178, company_id: 125, customer_company_id: 124, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total: 100.00, unbilled_amount: 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6856d0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,075 - logic_logger - INFO
..DeliveryNote[36] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 36, customer_id:  [177-->] 178, company_id: 125, customer_company_id:  [124-->] 125, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total: 100.00, unbilled_amount: 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6856d0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,075 - logic_logger - INFO
..DeliveryNote[36] {Prune Formula: unbilled_amount [['docstatus', 'status', 'net_total', 'unbilled_line_total']]} id: 36, customer_id:  [177-->] 178, company_id: 125, customer_company_id:  [124-->] 125, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total: 100.00, unbilled_amount: 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6856d0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,075 - logic_logger - INFO
....CustomerCompany[125] {Update - Adjusting customer_company: unbilled_delivery_amount, unbilled_delivery_amount} id: 125, customer_id: 178, company_id: 125, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 100.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,075 - logic_logger - INFO
....CustomerCompany[125] {Formula outstanding} id: 125, customer_id: 178, company_id: 125, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 100.00, outstanding:  [0.00-->] 100.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,075 - logic_logger - INFO
....CustomerCompany[125] {Formula outstanding_ignoring_sales_orders} id: 125, customer_id: 178, company_id: 125, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 100.00, outstanding:  [0.00-->] 100.00, outstanding_ignoring_sales_orders:  [0.00-->] 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,075 - logic_logger - INFO
....CustomerCompany[124] {Update - Adjusting Old customer_company} id: 124, customer_id: 177, company_id: 125, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [100.00-->] 0.00, outstanding: 100.00, outstanding_ignoring_sales_orders: 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,076 - logic_logger - INFO
....CustomerCompany[124] {Formula outstanding} id: 124, customer_id: 177, company_id: 125, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [100.00-->] 0.00, outstanding:  [100.00-->] 0, outstanding_ignoring_sales_orders: 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,076 - logic_logger - INFO
....CustomerCompany[124] {Formula outstanding_ignoring_sales_orders} id: 124, customer_id: 177, company_id: 125, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [100.00-->] 0.00, outstanding:  [100.00-->] 0, outstanding_ignoring_sales_orders:  [100.00-->] 0, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,076 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b17b0)   										 - 2026-12-15 07:24:25,076 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b17b0)   										 - 2026-12-15 07:24:25,077 - logic_logger - INFO
..DeliveryNote[36] {Commit Constraint} id: 36, customer_id:  [177-->] 178, company_id: 125, customer_company_id:  [124-->] 125, grand_total: 100.00, net_total: 100.00, status: Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total: 100.00, unbilled_amount: 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6856d0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,077 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b19d0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,087 - logic_logger - INFO
..DeliveryNote[36] {Update - client} id: 36, customer_id: 178, company_id: 125, customer_company_id: 125, grand_total: 100.00, net_total: 100.00, status:  [Submitted-->] Closed, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total: 100.00, unbilled_amount: 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669b80  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,087 - logic_logger - INFO
..DeliveryNote[36] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 36, customer_id: 178, company_id: 125, customer_company_id: 125, grand_total: 100.00, net_total: 100.00, status:  [Submitted-->] Closed, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total: 100.00, unbilled_amount: 100.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669b80  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,087 - logic_logger - INFO
..DeliveryNote[36] {Formula unbilled_amount} id: 36, customer_id: 178, company_id: 125, customer_company_id: 125, grand_total: 100.00, net_total: 100.00, status:  [Submitted-->] Closed, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total: 100.00, unbilled_amount:  [100.00-->] 0, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669b80  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,087 - logic_logger - INFO
....CustomerCompany[125] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 125, customer_id: 178, company_id: 125, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [100.00-->] 0.00, outstanding: 100.00, outstanding_ignoring_sales_orders: 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,087 - logic_logger - INFO
....CustomerCompany[125] {Formula outstanding} id: 125, customer_id: 178, company_id: 125, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [100.00-->] 0.00, outstanding:  [100.00-->] 0, outstanding_ignoring_sales_orders: 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,087 - logic_logger - INFO
....CustomerCompany[125] {Formula outstanding_ignoring_sales_orders} id: 125, customer_id: 178, company_id: 125, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [100.00-->] 0.00, outstanding:  [100.00-->] 0, outstanding_ignoring_sales_orders:  [100.00-->] 0, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,087 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b19d0)   										 - 2026-12-15 07:24:25,088 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b19d0)   										 - 2026-12-15 07:24:25,088 - logic_logger - INFO
..DeliveryNote[36] {Commit Constraint} id: 36, customer_id: 178, company_id: 125, customer_company_id: 125, grand_total: 100.00, net_total: 100.00, status:  [Submitted-->] Closed, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total: 100.00, unbilled_amount:  [100.00-->] 0, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669b80  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,088 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3020) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,095 - logic_logger - INFO
..DeliveryNoteItem[39] {Delete - client} id: 39, delivery_note_id: 36, qty: 10.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty: 0.0000, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70dc80  session: 0x10f5b3020  ins_upd_dlt: dlt, initial: dlt - 2026-12-15 07:24:25,095 - logic_logger - INFO
....DeliveryNote[36] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count, uninvoiced_share, unbilled_line_total} id: 36, customer_id: 178, company_id: 125, customer_company_id: 125, grand_total: 100.00, net_total: 100.00, status: Closed, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [100.00-->] 0.00, unbilled_amount: 0.00, unlinked_line_count:  [1-->] 0, no_invoice_line_count:  [1-->] 0, uninvoiced_share:  [100.00-->] 0.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6dbb60  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,096 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3020)   										 - 2026-12-15 07:24:25,096 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3020)   										 - 2026-12-15 07:24:25,097 - logic_logger - INFO
....DeliveryNote[36] {Commit Constraint} id: 36, customer_id: 178, company_id: 125, customer_company_id: 125, grand_total: 100.00, net_total: 100.00, status: Closed, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total:  [100.00-->] 0.00, unbilled_amount: 0.00, unlinked_line_count:  [1-->] 0, no_invoice_line_count:  [1-->] 0, uninvoiced_share:  [100.00-->] 0.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6dbb60  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,097 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3ce0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,100 - logic_logger - INFO
..DeliveryNote[36] {Update - client} id: 36, customer_id: 178, company_id: 125, customer_company_id: 125, grand_total: 100.00, net_total: 100.00, status:  [Closed-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b7a0  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,100 - logic_logger - INFO
..DeliveryNote[36] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 36, customer_id: 178, company_id: 125, customer_company_id: 125, grand_total: 100.00, net_total: 100.00, status:  [Closed-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b7a0  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,100 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:25,100 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:25,101 - logic_logger - INFO
..DeliveryNote[36] {Commit Constraint} id: 36, customer_id: 178, company_id: 125, customer_company_id: 125, grand_total: 100.00, net_total: 100.00, status:  [Closed-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus: 1, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b7a0  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,101 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Outstanding is the sum of the three parts ✅ (0.05 s)
&emsp;  Scenario: Outstanding is the sum of the three parts  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a ledger entry with debit 100 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And a submitted Sales Order of 200 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And a draft Delivery Note is entered for "Alice" at "Acme" with net total 300 and grand total 300  
&emsp;&emsp;    And a delivery line with qty 1 and net amount 300 is added  
&emsp;&emsp;    And the Delivery Note is submitted  
&emsp;&emsp;    Then the outstanding for "Alice" at "Acme" is 600  
&emsp;&emsp;    And the outstanding_ignoring_sales_orders for "Alice" at "Acme" is 400  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Outstanding is the sum of the three parts
```
  CustomerCompany  
    1. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    2. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
    4. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    5. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
  LedgerEntry  
    6. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    7. RowEvent LedgerEntry._link_customer_company()  
  SalesOrder  
    8. Derive SalesOrder.open_amount as Formula (1): <function>  
    9. RowEvent SalesOrder._link_customer_company()  
  DeliveryNote  
    10. RowEvent DeliveryNote._link_customer_company()  
    11. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    12. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    13. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    14. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    15. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    16. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    17. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    18. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    19. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
```
**Logic Log** in Scenario: Outstanding is the sum of the three parts (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3240) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,121 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 179, company_id: 126, customer_company_id: None, debit: 100, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d5a0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,121 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 179, company_id: 126, customer_company_id: None, debit: 100, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d5a0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,121 - logic_logger - INFO
..LedgerEntry[None] {created CustomerCompany 126 for customer 179 / company 126} id: None, customer_id: 179, company_id: 126, customer_company_id: None, debit: 100, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d5a0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,122 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 179, company_id: 126, customer_company_id: 126, debit: 100, credit: 0, is_cancelled: 0, amount: 100, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d5a0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,122 - logic_logger - INFO
....CustomerCompany[126] {Update - Adjusting customer_company: ledger_balance} id: 126, customer_id: 179, company_id: 126, ledger_balance:  [0.00-->] 100.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dd30  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,122 - logic_logger - INFO
....CustomerCompany[126] {Formula outstanding} id: 126, customer_id: 179, company_id: 126, ledger_balance:  [0.00-->] 100.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 100.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dd30  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,123 - logic_logger - INFO
....CustomerCompany[126] {Formula outstanding_ignoring_sales_orders} id: 126, customer_id: 179, company_id: 126, ledger_balance:  [0.00-->] 100.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 100.00, outstanding_ignoring_sales_orders:  [0.00-->] 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dd30  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,123 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3240)   										 - 2026-12-15 07:24:25,123 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3240)   										 - 2026-12-15 07:24:25,123 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2140) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,127 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 179, company_id: 126, customer_company_id: None, grand_total: 200, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x11885e030  session: 0x10f5b2140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,127 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 179, company_id: 126, customer_company_id: None, grand_total: 200, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x11885e030  session: 0x10f5b2140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,127 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 179, company_id: 126, customer_company_id: 126, grand_total: 200, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 200  row: 0x11885e030  session: 0x10f5b2140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,127 - logic_logger - INFO
....CustomerCompany[126] {Update - Adjusting customer_company: open_sales_order_amount} id: 126, customer_id: 179, company_id: 126, ledger_balance: 100.00, open_sales_order_amount:  [0.00-->] 200.00, unbilled_delivery_amount: 0.00, outstanding: 100.00, outstanding_ignoring_sales_orders: 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b2140  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,127 - logic_logger - INFO
....CustomerCompany[126] {Formula outstanding} id: 126, customer_id: 179, company_id: 126, ledger_balance: 100.00, open_sales_order_amount:  [0.00-->] 200.00, unbilled_delivery_amount: 0.00, outstanding:  [100.00-->] 300.00, outstanding_ignoring_sales_orders: 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b2140  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,128 - logic_logger - INFO
....CustomerCompany[126] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 126, customer_id: 179, company_id: 126, ledger_balance: 100.00, open_sales_order_amount:  [0.00-->] 200.00, unbilled_delivery_amount: 0.00, outstanding:  [100.00-->] 300.00, outstanding_ignoring_sales_orders: 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b2140  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,128 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2140)   										 - 2026-12-15 07:24:25,128 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2140)   										 - 2026-12-15 07:24:25,128 - logic_logger - INFO
..SalesOrder[54] {Commit Constraint} id: 54, customer_id: 179, company_id: 126, customer_company_id: 126, grand_total: 200, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 200  row: 0x11885e030  session: 0x10f5b2140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,128 - logic_logger - INFO
..SalesOrder[54] {credit check passed: outstanding 300.00 <= limit 1000.00} id: 54, customer_id: 179, company_id: 126, customer_company_id: 126, grand_total: 200, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 200  row: 0x11885e030  session: 0x10f5b2140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,129 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3240) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,132 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 179, company_id: 126, customer_company_id: None, grand_total: 300, net_total: 300, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f6696d0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,132 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 179, company_id: 126, customer_company_id: None, grand_total: 300, net_total: 300, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f6696d0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,132 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 179, company_id: 126, customer_company_id: None, grand_total: 300, net_total: 300, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f6696d0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,133 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3240)   										 - 2026-12-15 07:24:25,133 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3240)   										 - 2026-12-15 07:24:25,134 - logic_logger - INFO
..DeliveryNote[37] {Commit Constraint} id: 37, customer_id: 179, company_id: 126, customer_company_id: 126, grand_total: 300, net_total: 300, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f6696d0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,134 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b28b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,137 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 37, qty: 1, returned_qty: 0, net_amount: 300, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70d5a0  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,137 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 37, qty: 1, returned_qty: 0, net_amount: 300, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70d5a0  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,137 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 37, qty: 1, returned_qty: 0, net_amount: 300, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70d5a0  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,137 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula grand_total_share} id: None, delivery_note_id: 37, qty: 1, returned_qty: 0, net_amount: 300, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 300.00  row: 0x10e70d5a0  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,137 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula unbilled_amount} id: None, delivery_note_id: 37, qty: 1, returned_qty: 0, net_amount: 300, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 300.00, grand_total_share: 300.00  row: 0x10e70d5a0  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,137 - logic_logger - INFO
....DeliveryNote[37] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count, uninvoiced_share, unbilled_line_total} id: 37, customer_id: 179, company_id: 126, customer_company_id: 126, grand_total: 300.00, net_total: 300.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 300.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 300.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6698b0  session: 0x10f5b28b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,138 - logic_logger - INFO
....DeliveryNote[37] {Formula bypass_extra_amount} id: 37, customer_id: 179, company_id: 126, customer_company_id: 126, grand_total: 300.00, net_total: 300.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 300.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 300.00, bypass_extra_amount:  [0.00-->] 300.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6698b0  session: 0x10f5b28b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,138 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b28b0)   										 - 2026-12-15 07:24:25,138 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b28b0)   										 - 2026-12-15 07:24:25,138 - logic_logger - INFO
....DeliveryNote[37] {Commit Constraint} id: 37, customer_id: 179, company_id: 126, customer_company_id: 126, grand_total: 300.00, net_total: 300.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 300.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 300.00, bypass_extra_amount:  [0.00-->] 300.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6698b0  session: 0x10f5b28b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,138 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2ad0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,143 - logic_logger - INFO
..DeliveryNote[37] {Update - client} id: 37, customer_id: 179, company_id: 126, customer_company_id: 126, grand_total: 300.00, net_total: 300.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 300.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 300.00, bypass_extra_amount: 300.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66ba70  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,143 - logic_logger - INFO
..DeliveryNote[37] {Formula bypass_extra_amount} id: 37, customer_id: 179, company_id: 126, customer_company_id: 126, grand_total: 300.00, net_total: 300.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 300.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 300.00, bypass_extra_amount:  [300.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66ba70  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,143 - logic_logger - INFO
..DeliveryNote[37] {Formula unbilled_amount} id: 37, customer_id: 179, company_id: 126, customer_company_id: 126, grand_total: 300.00, net_total: 300.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 300.00, unbilled_amount:  [0.00-->] 300.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 300.00, bypass_extra_amount:  [300.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66ba70  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,143 - logic_logger - INFO
....CustomerCompany[126] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 126, customer_id: 179, company_id: 126, ledger_balance: 100.00, open_sales_order_amount: 200.00, unbilled_delivery_amount:  [0.00-->] 300.00, outstanding: 300.00, outstanding_ignoring_sales_orders: 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,143 - logic_logger - INFO
....CustomerCompany[126] {Formula outstanding} id: 126, customer_id: 179, company_id: 126, ledger_balance: 100.00, open_sales_order_amount: 200.00, unbilled_delivery_amount:  [0.00-->] 300.00, outstanding:  [300.00-->] 600.00, outstanding_ignoring_sales_orders: 100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,143 - logic_logger - INFO
....CustomerCompany[126] {Formula outstanding_ignoring_sales_orders} id: 126, customer_id: 179, company_id: 126, ledger_balance: 100.00, open_sales_order_amount: 200.00, unbilled_delivery_amount:  [0.00-->] 300.00, outstanding:  [300.00-->] 600.00, outstanding_ignoring_sales_orders:  [100.00-->] 400.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,143 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2ad0)   										 - 2026-12-15 07:24:25,144 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2ad0)   										 - 2026-12-15 07:24:25,144 - logic_logger - INFO
..DeliveryNote[37] {Commit Constraint} id: 37, customer_id: 179, company_id: 126, customer_company_id: 126, grand_total: 300.00, net_total: 300.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 300.00, unbilled_amount:  [0.00-->] 300.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 300.00, bypass_extra_amount:  [300.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66ba70  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,144 - logic_logger - INFO
..DeliveryNote[37] {credit check passed: outstanding 600.00 <= limit 1000.00} id: 37, customer_id: 179, company_id: 126, customer_company_id: 126, grand_total: 300.00, net_total: 300.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 300.00, unbilled_amount:  [0.00-->] 300.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 300.00, bypass_extra_amount:  [300.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66ba70  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,145 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Outstanding equal to the limit is allowed ✅ (0.02 s)
&emsp;  Scenario: Outstanding equal to the limit is allowed  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a submitted Sales Order of 1000 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the logic log shows "credit check passed"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Outstanding equal to the limit is allowed
```
  CustomerCompany  
    1. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  SalesOrder  
    3. Derive SalesOrder.open_amount as Formula (1): <function>  
    4. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Outstanding equal to the limit is allowed (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b1bf0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,173 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 181, company_id: 127, customer_company_id: None, grand_total: 1000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x11885e350  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,173 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 181, company_id: 127, customer_company_id: None, grand_total: 1000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x11885e350  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,173 - logic_logger - INFO
..SalesOrder[None] {created CustomerCompany 127 for customer 181 / company 127} id: None, customer_id: 181, company_id: 127, customer_company_id: None, grand_total: 1000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x11885e350  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,174 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 181, company_id: 127, customer_company_id: 127, grand_total: 1000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 1000  row: 0x11885e350  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,174 - logic_logger - INFO
....CustomerCompany[127] {Update - Adjusting customer_company: open_sales_order_amount} id: 127, customer_id: 181, company_id: 127, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 1000.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,174 - logic_logger - INFO
....CustomerCompany[127] {Formula outstanding} id: 127, customer_id: 181, company_id: 127, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 1000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,174 - logic_logger - INFO
....CustomerCompany[127] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 127, customer_id: 181, company_id: 127, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 1000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,174 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:25,174 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:25,175 - logic_logger - INFO
..SalesOrder[55] {Commit Constraint} id: 55, customer_id: 181, company_id: 127, customer_company_id: 127, grand_total: 1000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 1000  row: 0x11885e350  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,175 - logic_logger - INFO
..SalesOrder[55] {credit check passed: outstanding 1000.00 <= limit 1000.00} id: 55, customer_id: 181, company_id: 127, customer_company_id: 127, grand_total: 1000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 1000  row: 0x11885e350  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,175 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Outstanding above the limit is rejected ✅ (0.04 s)
&emsp;  Scenario: Outstanding above the limit is rejected  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    When a ledger entry with debit 600 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And a submitted Sales Order of 401 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is rejected with "Credit limit has been crossed for customer"  
&emsp;&emsp;    And the open_sales_order_amount for "Alice" at "Acme" is 0  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Outstanding above the limit is rejected
```
  CustomerCompany  
    1. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    2. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  LedgerEntry  
    4. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    5. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Outstanding above the limit is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x1188a4490) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,196 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 183, company_id: 128, customer_company_id: None, debit: 600, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d5a0  session: 0x1188a4490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,196 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 183, company_id: 128, customer_company_id: None, debit: 600, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d5a0  session: 0x1188a4490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,196 - logic_logger - INFO
..LedgerEntry[None] {created CustomerCompany 128 for customer 183 / company 128} id: None, customer_id: 183, company_id: 128, customer_company_id: None, debit: 600, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d5a0  session: 0x1188a4490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,197 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 183, company_id: 128, customer_company_id: 128, debit: 600, credit: 0, is_cancelled: 0, amount: 600, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d5a0  session: 0x1188a4490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,197 - logic_logger - INFO
....CustomerCompany[128] {Update - Adjusting customer_company: ledger_balance} id: 128, customer_id: 183, company_id: 128, ledger_balance:  [0.00-->] 600.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70df40  session: 0x1188a4490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,197 - logic_logger - INFO
....CustomerCompany[128] {Formula outstanding} id: 128, customer_id: 183, company_id: 128, ledger_balance:  [0.00-->] 600.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 600.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70df40  session: 0x1188a4490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,197 - logic_logger - INFO
....CustomerCompany[128] {Formula outstanding_ignoring_sales_orders} id: 128, customer_id: 183, company_id: 128, ledger_balance:  [0.00-->] 600.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 600.00, outstanding_ignoring_sales_orders:  [0.00-->] 600.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70df40  session: 0x1188a4490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,197 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1188a4490)   										 - 2026-12-15 07:24:25,198 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1188a4490)   										 - 2026-12-15 07:24:25,198 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Credit controller is not rejected ✅ (0.04 s)
&emsp;  Scenario: Credit controller is not rejected  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    Given the user is "sam"  
&emsp;&emsp;    When a submitted Sales Order of 1500 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the logic log shows "allowed for credit controller role"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Credit controller is not rejected
```
  CustomerCompany  
    1. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  SalesOrder  
    3. Derive SalesOrder.open_amount as Formula (1): <function>  
    4. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Credit controller is not rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b39b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,255 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 185, company_id: 129, customer_company_id: None, grand_total: 1500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x1188882d0  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,255 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 185, company_id: 129, customer_company_id: None, grand_total: 1500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x1188882d0  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,255 - logic_logger - INFO
..SalesOrder[None] {created CustomerCompany 129 for customer 185 / company 129} id: None, customer_id: 185, company_id: 129, customer_company_id: None, grand_total: 1500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x1188882d0  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,256 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 185, company_id: 129, customer_company_id: 129, grand_total: 1500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 1500  row: 0x1188882d0  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,256 - logic_logger - INFO
....CustomerCompany[129] {Update - Adjusting customer_company: open_sales_order_amount} id: 129, customer_id: 185, company_id: 129, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 1500.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,256 - logic_logger - INFO
....CustomerCompany[129] {Formula outstanding} id: 129, customer_id: 185, company_id: 129, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 1500.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,256 - logic_logger - INFO
....CustomerCompany[129] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 129, customer_id: 185, company_id: 129, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 1500.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d700  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,256 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b39b0)   										 - 2026-12-15 07:24:25,257 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b39b0)   										 - 2026-12-15 07:24:25,257 - logic_logger - INFO
..SalesOrder[56] {Commit Constraint} id: 56, customer_id: 185, company_id: 129, customer_company_id: 129, grand_total: 1500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 1500  row: 0x1188882d0  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,257 - logic_logger - INFO
..SalesOrder[56] {credit limit crossed (1500.00 > 1000.00) - allowed for credit controller role} id: 56, customer_id: 185, company_id: 129, customer_company_id: 129, grand_total: 1500, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 1500  row: 0x1188882d0  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,258 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Admin is not a credit controller ✅ (0.02 s)
&emsp;  Scenario: Admin is not a credit controller  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    Given the user is "admin"  
&emsp;&emsp;    When a submitted Sales Order of 1500 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is rejected with "(1500.00/1000.00)"  

_No rules fired in this scenario's logic log._

&nbsp;
&nbsp;

#### Scenario: No credit controller role set excuses nobody ✅ (0.03 s)
&emsp;  Scenario: No credit controller role set excuses nobody  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    And a customer "Bob" in group "Commercial"  
&emsp;&emsp;    Given the user is "sam"  
&emsp;&emsp;    When a submitted Sales Order of 1500 is entered for "Alice" at "Acme" with no credit controller role set  
&emsp;&emsp;    Then the transaction is rejected with "(1500.00/1000.00)"  

_No rules fired in this scenario's logic log._

&nbsp;
&nbsp;

### Feature: Credit Check On Documents  
  Background:   # features/credit_check_on_documents.feature:3  

&nbsp;
&nbsp;

#### Scenario: Sales Order with the bypass flag is not checked ✅ (0.02 s)
&emsp;  Scenario: Sales Order with the bypass flag is not checked  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given customer "Alice" has a credit limit of 1000 at "Acme" bypassing the Sales Order check  
&emsp;&emsp;    When a submitted Sales Order of 5000 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the logic log shows "credit check bypassed at Sales Order"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Sales Order with the bypass flag is not checked
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
    3. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    4. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  CustomerCreditLimit  
    5. RowEvent CustomerCreditLimit._link_customer_company()  
  SalesOrder  
    6. Derive SalesOrder.open_amount as Formula (1): <function>  
    7. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Sales Order with the bypass flag is not checked (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b2ad0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,331 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 191, company_id: 132, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 1  row: 0x10eb47550  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,331 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 130 for customer 191 / company 132} id: None, customer_id: 191, company_id: 132, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 1  row: 0x10eb47550  session: 0x10f5b2ad0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,332 - logic_logger - INFO
....CustomerCompany[130] {Update - Adjusting customer_company: customer_credit_limit, bypass_credit_limit_check} id: 130, customer_id: 191, company_id: 132, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70df40  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,332 - logic_logger - INFO
....CustomerCompany[130] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 130, customer_id: 191, company_id: 132, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70df40  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,332 - logic_logger - INFO
....CustomerCompany[130] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 130, customer_id: 191, company_id: 132, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70df40  session: 0x10f5b2ad0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,332 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2ad0)   										 - 2026-12-15 07:24:25,333 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2ad0)   										 - 2026-12-15 07:24:25,334 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3350) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,338 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 191, company_id: 132, customer_company_id: None, grand_total: 5000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x118888d70  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,338 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 191, company_id: 132, customer_company_id: None, grand_total: 5000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x118888d70  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,338 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 191, company_id: 132, customer_company_id: 130, grand_total: 5000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 5000  row: 0x118888d70  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,339 - logic_logger - INFO
....CustomerCompany[130] {Update - Adjusting customer_company: open_sales_order_amount} id: 130, customer_id: 191, company_id: 132, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 5000.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 1000.00, bypass_credit_limit_check: 1  row: 0x10e70f1d0  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,339 - logic_logger - INFO
....CustomerCompany[130] {Formula outstanding} id: 130, customer_id: 191, company_id: 132, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 5000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 5000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 1000.00, bypass_credit_limit_check: 1  row: 0x10e70f1d0  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,339 - logic_logger - INFO
....CustomerCompany[130] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 130, customer_id: 191, company_id: 132, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 5000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 5000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 1000.00, bypass_credit_limit_check: 1  row: 0x10e70f1d0  session: 0x10f5b3350  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,339 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3350)   										 - 2026-12-15 07:24:25,339 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3350)   										 - 2026-12-15 07:24:25,340 - logic_logger - INFO
..SalesOrder[57] {Commit Constraint} id: 57, customer_id: 191, company_id: 132, customer_company_id: 130, grand_total: 5000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 5000  row: 0x118888d70  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,340 - logic_logger - INFO
..SalesOrder[57] {credit check bypassed at Sales Order (customer credit-limit row flag)} id: 57, customer_id: 191, company_id: 132, customer_company_id: 130, grand_total: 5000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 5000  row: 0x118888d70  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,340 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Draft Sales Order is checked on submit ✅ (0.02 s)
&emsp;  Scenario: Draft Sales Order is checked on submit  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    When a draft Sales Order of 1500 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    When the Sales Order is submitted  
&emsp;&emsp;    Then the transaction is rejected with "(1500.00/1000.00)"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Draft Sales Order is checked on submit
```
  CustomerCompany  
    1. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
  SalesOrder  
    2. Derive SalesOrder.open_amount as Formula (1): <function>  
    3. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Draft Sales Order is checked on submit (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b2be0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,356 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 192, company_id: 133, customer_company_id: None, grand_total: 1500, per_billed: 0, status: Draft, docstatus: 0, open_amount: None  row: 0x10eb03cf0  session: 0x10f5b2be0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,356 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 192, company_id: 133, customer_company_id: None, grand_total: 1500, per_billed: 0, status: Draft, docstatus: 0, open_amount: 0  row: 0x10eb03cf0  session: 0x10f5b2be0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,356 - logic_logger - INFO
..SalesOrder[None] {created CustomerCompany 131 for customer 192 / company 133} id: None, customer_id: 192, company_id: 133, customer_company_id: None, grand_total: 1500, per_billed: 0, status: Draft, docstatus: 0, open_amount: 0  row: 0x10eb03cf0  session: 0x10f5b2be0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,357 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2be0)   										 - 2026-12-15 07:24:25,357 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2be0)   										 - 2026-12-15 07:24:25,358 - logic_logger - INFO
..SalesOrder[58] {Commit Constraint} id: 58, customer_id: 192, company_id: 133, customer_company_id: 131, grand_total: 1500, per_billed: 0, status: Draft, docstatus: 0, open_amount: 0  row: 0x10eb03cf0  session: 0x10f5b2be0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,358 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales Order is checked on update after submit ✅ (0.03 s)
&emsp;  Scenario: Sales Order is checked on update after submit  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    When a submitted Sales Order of 900 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And the Sales Order grand_total is changed to 1100  
&emsp;&emsp;    Then the transaction is rejected with "(1100.00/1000.00)"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Sales Order is checked on update after submit
```
  CustomerCompany  
    1. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  SalesOrder  
    3. Derive SalesOrder.open_amount as Formula (1): <function>  
    4. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Sales Order is checked on update after submit (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b19d0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,380 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 193, company_id: 134, customer_company_id: None, grand_total: 900, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x118a10050  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,380 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 193, company_id: 134, customer_company_id: None, grand_total: 900, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x118a10050  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,380 - logic_logger - INFO
..SalesOrder[None] {created CustomerCompany 132 for customer 193 / company 134} id: None, customer_id: 193, company_id: 134, customer_company_id: None, grand_total: 900, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x118a10050  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,381 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 193, company_id: 134, customer_company_id: 132, grand_total: 900, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 900  row: 0x118a10050  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,381 - logic_logger - INFO
....CustomerCompany[132] {Update - Adjusting customer_company: open_sales_order_amount} id: 132, customer_id: 193, company_id: 134, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 900.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dd30  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,381 - logic_logger - INFO
....CustomerCompany[132] {Formula outstanding} id: 132, customer_id: 193, company_id: 134, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 900.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 900.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dd30  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,381 - logic_logger - INFO
....CustomerCompany[132] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 132, customer_id: 193, company_id: 134, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 900.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 900.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dd30  session: 0x10f5b19d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,381 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b19d0)   										 - 2026-12-15 07:24:25,382 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b19d0)   										 - 2026-12-15 07:24:25,382 - logic_logger - INFO
..SalesOrder[59] {Commit Constraint} id: 59, customer_id: 193, company_id: 134, customer_company_id: 132, grand_total: 900, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 900  row: 0x118a10050  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,382 - logic_logger - INFO
..SalesOrder[59] {credit check passed: outstanding 900.00 <= limit 1000.00} id: 59, customer_id: 193, company_id: 134, customer_company_id: 132, grand_total: 900, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 900  row: 0x118a10050  session: 0x10f5b19d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,383 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales Order is checked when reopened from Closed ✅ (0.04 s)
&emsp;  Scenario: Sales Order is checked when reopened from Closed  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    When a submitted Sales Order of 900 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And the Sales Order status is changed to "Closed"  
&emsp;&emsp;    And a ledger entry with debit 500 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    When the Sales Order status is changed to "To Deliver and Bill"  
&emsp;&emsp;    Then the transaction is rejected with "(1400.00/1000.00)"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Sales Order is checked when reopened from Closed
```
  CustomerCompany  
    1. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    4. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  SalesOrder  
    5. Derive SalesOrder.open_amount as Formula (1): <function>  
    6. RowEvent SalesOrder._link_customer_company()  
  LedgerEntry  
    7. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    8. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Sales Order is checked when reopened from Closed (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b2470) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,406 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 194, company_id: 135, customer_company_id: None, grand_total: 900, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x10f66f250  session: 0x10f5b2470  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,406 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 194, company_id: 135, customer_company_id: None, grand_total: 900, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x10f66f250  session: 0x10f5b2470  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,406 - logic_logger - INFO
..SalesOrder[None] {created CustomerCompany 133 for customer 194 / company 135} id: None, customer_id: 194, company_id: 135, customer_company_id: None, grand_total: 900, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x10f66f250  session: 0x10f5b2470  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,407 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 194, company_id: 135, customer_company_id: 133, grand_total: 900, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 900  row: 0x10f66f250  session: 0x10f5b2470  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,407 - logic_logger - INFO
....CustomerCompany[133] {Update - Adjusting customer_company: open_sales_order_amount} id: 133, customer_id: 194, company_id: 135, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 900.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70db20  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,407 - logic_logger - INFO
....CustomerCompany[133] {Formula outstanding} id: 133, customer_id: 194, company_id: 135, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 900.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 900.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70db20  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,407 - logic_logger - INFO
....CustomerCompany[133] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 133, customer_id: 194, company_id: 135, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 900.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 900.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70db20  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,407 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2470)   										 - 2026-12-15 07:24:25,408 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2470)   										 - 2026-12-15 07:24:25,408 - logic_logger - INFO
..SalesOrder[60] {Commit Constraint} id: 60, customer_id: 194, company_id: 135, customer_company_id: 133, grand_total: 900, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 900  row: 0x10f66f250  session: 0x10f5b2470  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,408 - logic_logger - INFO
..SalesOrder[60] {credit check passed: outstanding 900.00 <= limit 1000.00} id: 60, customer_id: 194, company_id: 135, customer_company_id: 133, grand_total: 900, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 900  row: 0x10f66f250  session: 0x10f5b2470  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,409 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3460) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,413 - logic_logger - INFO
..SalesOrder[60] {Update - client} id: 60, customer_id: 194, company_id: 135, customer_company_id: 133, grand_total: 900.00, per_billed: 0.0000, status:  [To Deliver and Bill-->] Closed, docstatus: 1, open_amount: 900.00  row: 0x118888d70  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,413 - logic_logger - INFO
..SalesOrder[60] {Formula open_amount} id: 60, customer_id: 194, company_id: 135, customer_company_id: 133, grand_total: 900.00, per_billed: 0.0000, status:  [To Deliver and Bill-->] Closed, docstatus: 1, open_amount:  [900.00-->] 0  row: 0x118888d70  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,413 - logic_logger - INFO
....CustomerCompany[133] {Update - Adjusting customer_company: open_sales_order_amount} id: 133, customer_id: 194, company_id: 135, ledger_balance: 0.00, open_sales_order_amount:  [900.00-->] 0.00, unbilled_delivery_amount: 0.00, outstanding: 900.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,413 - logic_logger - INFO
....CustomerCompany[133] {Formula outstanding} id: 133, customer_id: 194, company_id: 135, ledger_balance: 0.00, open_sales_order_amount:  [900.00-->] 0.00, unbilled_delivery_amount: 0.00, outstanding:  [900.00-->] 0, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,413 - logic_logger - INFO
....CustomerCompany[133] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 133, customer_id: 194, company_id: 135, ledger_balance: 0.00, open_sales_order_amount:  [900.00-->] 0.00, unbilled_delivery_amount: 0.00, outstanding:  [900.00-->] 0, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,413 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3460)   										 - 2026-12-15 07:24:25,414 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3460)   										 - 2026-12-15 07:24:25,414 - logic_logger - INFO
..SalesOrder[60] {Commit Constraint} id: 60, customer_id: 194, company_id: 135, customer_company_id: 133, grand_total: 900.00, per_billed: 0.0000, status:  [To Deliver and Bill-->] Closed, docstatus: 1, open_amount:  [900.00-->] 0  row: 0x118888d70  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,414 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b17b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,418 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 194, company_id: 135, customer_company_id: None, debit: 500, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70de90  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,418 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 194, company_id: 135, customer_company_id: None, debit: 500, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70de90  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,418 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 194, company_id: 135, customer_company_id: 133, debit: 500, credit: 0, is_cancelled: 0, amount: 500, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70de90  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,419 - logic_logger - INFO
....CustomerCompany[133] {Update - Adjusting customer_company: ledger_balance} id: 133, customer_id: 194, company_id: 135, ledger_balance:  [0.00-->] 500.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d650  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,419 - logic_logger - INFO
....CustomerCompany[133] {Formula outstanding} id: 133, customer_id: 194, company_id: 135, ledger_balance:  [0.00-->] 500.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d650  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,419 - logic_logger - INFO
....CustomerCompany[133] {Formula outstanding_ignoring_sales_orders} id: 133, customer_id: 194, company_id: 135, ledger_balance:  [0.00-->] 500.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 500.00, outstanding_ignoring_sales_orders:  [0.00-->] 500.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d650  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,419 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b17b0)   										 - 2026-12-15 07:24:25,419 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b17b0)   										 - 2026-12-15 07:24:25,420 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Delivery Note without the flag is checked when a line is unlinked ✅ (0.03 s)
&emsp;  Scenario: Delivery Note without the flag is checked when a line is unlinked  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    When a draft Delivery Note is entered for "Alice" at "Acme" with net total 1200 and grand total 1200  
&emsp;&emsp;    And a delivery line with qty 1 and net amount 1200 is added  
&emsp;&emsp;    And the Delivery Note is submitted  
&emsp;&emsp;    Then the transaction is rejected with "(1200.00/1000.00)"  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Delivery Note without the flag is checked when a line is unlinked
```
  CustomerCompany  
    1. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    2. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
    4. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    5. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
  LedgerEntry  
    6. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    7. RowEvent LedgerEntry._link_customer_company()  
  SalesOrder  
    8. Derive SalesOrder.open_amount as Formula (1): <function>  
    9. RowEvent SalesOrder._link_customer_company()  
  DeliveryNote  
    10. RowEvent DeliveryNote._link_customer_company()  
    11. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    12. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    13. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    14. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    15. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    16. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    17. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    18. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    19. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
```
**Logic Log** in Scenario: Delivery Note without the flag is checked when a line is unlinked (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b28b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,471 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 196, company_id: 137, customer_company_id: None, debit: 1200, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d650  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,471 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 196, company_id: 137, customer_company_id: None, debit: 1200, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d650  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,471 - logic_logger - INFO
..LedgerEntry[None] {created CustomerCompany 135 for customer 196 / company 137} id: None, customer_id: 196, company_id: 137, customer_company_id: None, debit: 1200, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d650  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,472 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 196, company_id: 137, customer_company_id: 135, debit: 1200, credit: 0, is_cancelled: 0, amount: 1200, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d650  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,472 - logic_logger - INFO
....CustomerCompany[135] {Update - Adjusting customer_company: ledger_balance} id: 135, customer_id: 196, company_id: 137, ledger_balance:  [0.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b28b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,472 - logic_logger - INFO
....CustomerCompany[135] {Formula outstanding} id: 135, customer_id: 196, company_id: 137, ledger_balance:  [0.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1200.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b28b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,472 - logic_logger - INFO
....CustomerCompany[135] {Formula outstanding_ignoring_sales_orders} id: 135, customer_id: 196, company_id: 137, ledger_balance:  [0.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1200.00, outstanding_ignoring_sales_orders:  [0.00-->] 1200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b28b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,472 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b28b0)   										 - 2026-12-15 07:24:25,472 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b28b0)   										 - 2026-12-15 07:24:25,473 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1d00) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,476 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 196, company_id: 137, customer_company_id: None, grand_total: 0, per_billed: 0, status: Draft, docstatus: 0, open_amount: None  row: 0x10f7125d0  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,476 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 196, company_id: 137, customer_company_id: None, grand_total: 0, per_billed: 0, status: Draft, docstatus: 0, open_amount: 0  row: 0x10f7125d0  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,476 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1d00)   										 - 2026-12-15 07:24:25,477 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1d00)   										 - 2026-12-15 07:24:25,478 - logic_logger - INFO
..SalesOrder[61] {Commit Constraint} id: 61, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 0, per_billed: 0, status: Draft, docstatus: 0, open_amount: 0  row: 0x10f7125d0  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,478 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,481 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 196, company_id: 137, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f668140  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,481 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 196, company_id: 137, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668140  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,481 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 196, company_id: 137, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668140  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,482 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,482 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,483 - logic_logger - INFO
..DeliveryNote[39] {Commit Constraint} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668140  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,483 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b39b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,486 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 39, qty: 1, returned_qty: 0, net_amount: 100, sales_order_id: 61, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70f750  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,486 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 39, qty: 1, returned_qty: 0, net_amount: 100, sales_order_id: 61, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70f750  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,487 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 39, qty: 1, returned_qty: 0, net_amount: 100, sales_order_id: 61, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70f750  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,487 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula grand_total_share} id: None, delivery_note_id: 39, qty: 1, returned_qty: 0, net_amount: 100, sales_order_id: 61, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 100.00  row: 0x10e70f750  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,488 - logic_logger - INFO
....DeliveryNote[39] {Update - Adjusting delivery_note: no_invoice_line_count, uninvoiced_share, so_linked_uninvoiced_share} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share:  [0.00-->] 100.00  row: 0x10f6697c0  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,488 - logic_logger - INFO
....DeliveryNote[39] {Formula bypass_extra_amount} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share:  [0.00-->] 100.00  row: 0x10f6697c0  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,488 - logic_logger - INFO
....DeliveryNote[39] {Prune Formula: unbilled_amount [['docstatus', 'status', 'net_total', 'unbilled_line_total']]} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share:  [0.00-->] 100.00  row: 0x10f6697c0  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,488 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b39b0)   										 - 2026-12-15 07:24:25,488 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b39b0)   										 - 2026-12-15 07:24:25,489 - logic_logger - INFO
....DeliveryNote[39] {Commit Constraint} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share:  [0.00-->] 100.00  row: 0x10f6697c0  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,489 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1ae0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,493 - logic_logger - INFO
..DeliveryNote[39] {Update - client} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 100.00, so_linked_uninvoiced_share: 100.00  row: 0x10f668140  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,493 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:25,493 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:25,494 - logic_logger - INFO
..DeliveryNote[39] {Commit Constraint} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 100.00, so_linked_uninvoiced_share: 100.00  row: 0x10f668140  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,494 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Delivery Note without the flag and with only linked lines is not checked ✅ (0.04 s)
&emsp;  Scenario: Delivery Note without the flag and with only linked lines is not checked  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    When a ledger entry with debit 1200 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And a draft Sales Order of 0 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And a draft Delivery Note is entered for "Alice" at "Acme" with net total 100 and grand total 100  
&emsp;&emsp;    And a delivery line with qty 1 and net amount 100 linked to the Sales Order is added  
&emsp;&emsp;    And the Delivery Note is submitted  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the Delivery Note unlinked_line_count is 0  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Delivery Note without the flag and with only linked lines is not checked
```
  CustomerCompany  
    1. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    2. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
    4. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    5. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
  LedgerEntry  
    6. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    7. RowEvent LedgerEntry._link_customer_company()  
  SalesOrder  
    8. Derive SalesOrder.open_amount as Formula (1): <function>  
    9. RowEvent SalesOrder._link_customer_company()  
  DeliveryNote  
    10. RowEvent DeliveryNote._link_customer_company()  
    11. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    12. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    13. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    14. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    15. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    16. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    17. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    18. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    19. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
```
**Logic Log** in Scenario: Delivery Note without the flag and with only linked lines is not checked (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b28b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,471 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 196, company_id: 137, customer_company_id: None, debit: 1200, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d650  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,471 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 196, company_id: 137, customer_company_id: None, debit: 1200, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d650  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,471 - logic_logger - INFO
..LedgerEntry[None] {created CustomerCompany 135 for customer 196 / company 137} id: None, customer_id: 196, company_id: 137, customer_company_id: None, debit: 1200, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d650  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,472 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 196, company_id: 137, customer_company_id: 135, debit: 1200, credit: 0, is_cancelled: 0, amount: 1200, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d650  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,472 - logic_logger - INFO
....CustomerCompany[135] {Update - Adjusting customer_company: ledger_balance} id: 135, customer_id: 196, company_id: 137, ledger_balance:  [0.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b28b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,472 - logic_logger - INFO
....CustomerCompany[135] {Formula outstanding} id: 135, customer_id: 196, company_id: 137, ledger_balance:  [0.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1200.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b28b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,472 - logic_logger - INFO
....CustomerCompany[135] {Formula outstanding_ignoring_sales_orders} id: 135, customer_id: 196, company_id: 137, ledger_balance:  [0.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1200.00, outstanding_ignoring_sales_orders:  [0.00-->] 1200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cec0  session: 0x10f5b28b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,472 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b28b0)   										 - 2026-12-15 07:24:25,472 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b28b0)   										 - 2026-12-15 07:24:25,473 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1d00) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,476 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 196, company_id: 137, customer_company_id: None, grand_total: 0, per_billed: 0, status: Draft, docstatus: 0, open_amount: None  row: 0x10f7125d0  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,476 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 196, company_id: 137, customer_company_id: None, grand_total: 0, per_billed: 0, status: Draft, docstatus: 0, open_amount: 0  row: 0x10f7125d0  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,476 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1d00)   										 - 2026-12-15 07:24:25,477 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1d00)   										 - 2026-12-15 07:24:25,478 - logic_logger - INFO
..SalesOrder[61] {Commit Constraint} id: 61, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 0, per_billed: 0, status: Draft, docstatus: 0, open_amount: 0  row: 0x10f7125d0  session: 0x10f5b1d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,478 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,481 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 196, company_id: 137, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f668140  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,481 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 196, company_id: 137, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668140  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,481 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 196, company_id: 137, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668140  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,482 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,482 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,483 - logic_logger - INFO
..DeliveryNote[39] {Commit Constraint} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668140  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,483 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b39b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,486 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 39, qty: 1, returned_qty: 0, net_amount: 100, sales_order_id: 61, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70f750  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,486 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 39, qty: 1, returned_qty: 0, net_amount: 100, sales_order_id: 61, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70f750  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,487 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 39, qty: 1, returned_qty: 0, net_amount: 100, sales_order_id: 61, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70f750  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,487 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula grand_total_share} id: None, delivery_note_id: 39, qty: 1, returned_qty: 0, net_amount: 100, sales_order_id: 61, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 100.00  row: 0x10e70f750  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,488 - logic_logger - INFO
....DeliveryNote[39] {Update - Adjusting delivery_note: no_invoice_line_count, uninvoiced_share, so_linked_uninvoiced_share} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share:  [0.00-->] 100.00  row: 0x10f6697c0  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,488 - logic_logger - INFO
....DeliveryNote[39] {Formula bypass_extra_amount} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share:  [0.00-->] 100.00  row: 0x10f6697c0  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,488 - logic_logger - INFO
....DeliveryNote[39] {Prune Formula: unbilled_amount [['docstatus', 'status', 'net_total', 'unbilled_line_total']]} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share:  [0.00-->] 100.00  row: 0x10f6697c0  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,488 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b39b0)   										 - 2026-12-15 07:24:25,488 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b39b0)   										 - 2026-12-15 07:24:25,489 - logic_logger - INFO
....DeliveryNote[39] {Commit Constraint} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share:  [0.00-->] 100.00  row: 0x10f6697c0  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,489 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1ae0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,493 - logic_logger - INFO
..DeliveryNote[39] {Update - client} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 100.00, so_linked_uninvoiced_share: 100.00  row: 0x10f668140  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,493 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:25,493 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:25,494 - logic_logger - INFO
..DeliveryNote[39] {Commit Constraint} id: 39, customer_id: 196, company_id: 137, customer_company_id: 135, grand_total: 100.00, net_total: 100.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count: 0, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 100.00, so_linked_uninvoiced_share: 100.00  row: 0x10f668140  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,494 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Delivery Note with the flag adds Sales Order linked lines as extra ✅ (0.04 s)
&emsp;  Scenario: Delivery Note with the flag adds Sales Order linked lines as extra  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given customer "Alice" has a credit limit of 1000 at "Acme" bypassing the Sales Order check  
&emsp;&emsp;    When a submitted Sales Order of 900 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And a draft Delivery Note is entered for "Alice" at "Acme" with net total 900 and grand total 900  
&emsp;&emsp;    And a delivery line with qty 1 and net amount 900 linked to the Sales Order is added  
&emsp;&emsp;    Then the Delivery Note so_linked_uninvoiced_share is 900  
&emsp;&emsp;    When the Delivery Note is submitted  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the Delivery Note bypass_extra_amount is 900  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Delivery Note with the flag adds Sales Order linked lines as extra
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
    3. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
  CustomerCreditLimit  
    4. RowEvent CustomerCreditLimit._link_customer_company()  
  DeliveryNote  
    5. RowEvent DeliveryNote._link_customer_company()  
    6. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    7. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    8. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    9. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    10. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    11. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    12. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    13. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    14. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
```
**Logic Log** in Scenario: Delivery Note with the flag adds Sales Order linked lines as extra (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b1bf0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,596 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 199, company_id: 140, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 1  row: 0x10f633dd0  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,596 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 138 for customer 199 / company 140} id: None, customer_id: 199, company_id: 140, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 1  row: 0x10f633dd0  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,597 - logic_logger - INFO
....CustomerCompany[138] {Update - Adjusting customer_company: customer_credit_limit, bypass_credit_limit_check} id: 138, customer_id: 199, company_id: 140, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,597 - logic_logger - INFO
....CustomerCompany[138] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 138, customer_id: 199, company_id: 140, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,597 - logic_logger - INFO
....CustomerCompany[138] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 138, customer_id: 199, company_id: 140, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,597 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:25,597 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:25,598 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3df0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,601 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 199, company_id: 140, customer_company_id: None, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,601 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 199, company_id: 140, customer_company_id: None, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,601 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 199, company_id: 140, customer_company_id: None, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,601 - logic_logger - INFO
..DeliveryNote[None] {Formula bypass_extra_amount} id: None, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 1100, so_linked_uninvoiced_share: 0  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,602 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3df0)   										 - 2026-12-15 07:24:25,602 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3df0)   										 - 2026-12-15 07:24:25,603 - logic_logger - INFO
..DeliveryNote[42] {Commit Constraint} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 1100, so_linked_uninvoiced_share: 0  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,603 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,606 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 42, qty: 1, returned_qty: 0, net_amount: 0, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,606 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 42, qty: 1, returned_qty: 0, net_amount: 0, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,606 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 42, qty: 1, returned_qty: 0, net_amount: 0, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,606 - logic_logger - INFO
....DeliveryNote[42] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100.00, net_total: 0.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share: 0.00, bypass_extra_amount: 1100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669f40  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,606 - logic_logger - INFO
....DeliveryNote[42] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100.00, net_total: 0.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share: 0.00, bypass_extra_amount: 1100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669f40  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,607 - logic_logger - INFO
....DeliveryNote[42] {Prune Formula: unbilled_amount [['docstatus', 'status', 'net_total', 'unbilled_line_total']]} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100.00, net_total: 0.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share: 0.00, bypass_extra_amount: 1100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669f40  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,607 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,607 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,607 - logic_logger - INFO
....DeliveryNote[42] {Commit Constraint} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100.00, net_total: 0.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share: 0.00, bypass_extra_amount: 1100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669f40  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,607 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Delivery Note with the flag is rejected when ledger plus extra exceeds the limit ✅ (0.04 s)
&emsp;  Scenario: Delivery Note with the flag is rejected when ledger plus extra exceeds the limit  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given customer "Alice" has a credit limit of 1000 at "Acme" bypassing the Sales Order check  
&emsp;&emsp;    When a ledger entry with debit 200 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And a submitted Sales Order of 900 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And a draft Delivery Note is entered for "Alice" at "Acme" with net total 900 and grand total 900  
&emsp;&emsp;    And a delivery line with qty 1 and net amount 900 linked to the Sales Order is added  
&emsp;&emsp;    And the Delivery Note is submitted  
&emsp;&emsp;    Then the transaction is rejected with "(1100.00/1000.00)"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Delivery Note with the flag is rejected when ledger plus extra exceeds the limit
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
    3. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
  CustomerCreditLimit  
    4. RowEvent CustomerCreditLimit._link_customer_company()  
  DeliveryNote  
    5. RowEvent DeliveryNote._link_customer_company()  
    6. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    7. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    8. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    9. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    10. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    11. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    12. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    13. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    14. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
```
**Logic Log** in Scenario: Delivery Note with the flag is rejected when ledger plus extra exceeds the limit (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b1bf0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,596 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 199, company_id: 140, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 1  row: 0x10f633dd0  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,596 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 138 for customer 199 / company 140} id: None, customer_id: 199, company_id: 140, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 1  row: 0x10f633dd0  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,597 - logic_logger - INFO
....CustomerCompany[138] {Update - Adjusting customer_company: customer_credit_limit, bypass_credit_limit_check} id: 138, customer_id: 199, company_id: 140, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,597 - logic_logger - INFO
....CustomerCompany[138] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 138, customer_id: 199, company_id: 140, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,597 - logic_logger - INFO
....CustomerCompany[138] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 138, customer_id: 199, company_id: 140, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,597 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:25,597 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:25,598 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3df0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,601 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 199, company_id: 140, customer_company_id: None, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,601 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 199, company_id: 140, customer_company_id: None, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,601 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 199, company_id: 140, customer_company_id: None, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,601 - logic_logger - INFO
..DeliveryNote[None] {Formula bypass_extra_amount} id: None, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 1100, so_linked_uninvoiced_share: 0  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,602 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3df0)   										 - 2026-12-15 07:24:25,602 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3df0)   										 - 2026-12-15 07:24:25,603 - logic_logger - INFO
..DeliveryNote[42] {Commit Constraint} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 1100, so_linked_uninvoiced_share: 0  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,603 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,606 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 42, qty: 1, returned_qty: 0, net_amount: 0, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,606 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 42, qty: 1, returned_qty: 0, net_amount: 0, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,606 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 42, qty: 1, returned_qty: 0, net_amount: 0, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,606 - logic_logger - INFO
....DeliveryNote[42] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100.00, net_total: 0.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share: 0.00, bypass_extra_amount: 1100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669f40  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,606 - logic_logger - INFO
....DeliveryNote[42] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100.00, net_total: 0.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share: 0.00, bypass_extra_amount: 1100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669f40  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,607 - logic_logger - INFO
....DeliveryNote[42] {Prune Formula: unbilled_amount [['docstatus', 'status', 'net_total', 'unbilled_line_total']]} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100.00, net_total: 0.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share: 0.00, bypass_extra_amount: 1100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669f40  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,607 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,607 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,607 - logic_logger - INFO
....DeliveryNote[42] {Commit Constraint} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100.00, net_total: 0.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share: 0.00, bypass_extra_amount: 1100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669f40  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,607 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Delivery Note with the flag and zero net total uses the grand total as extra ✅ (0.03 s)
&emsp;  Scenario: Delivery Note with the flag and zero net total uses the grand total as extra  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given customer "Alice" has a credit limit of 1000 at "Acme" bypassing the Sales Order check  
&emsp;&emsp;    When a draft Delivery Note is entered for "Alice" at "Acme" with net total 0 and grand total 1100  
&emsp;&emsp;    And a delivery line with qty 1 and net amount 0 is added  
&emsp;&emsp;    Then the Delivery Note bypass_extra_amount is 1100  
&emsp;&emsp;    When the Delivery Note is submitted  
&emsp;&emsp;    Then the transaction is rejected with "(1100.00/1000.00)"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Delivery Note with the flag and zero net total uses the grand total as extra
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
    3. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
  CustomerCreditLimit  
    4. RowEvent CustomerCreditLimit._link_customer_company()  
  DeliveryNote  
    5. RowEvent DeliveryNote._link_customer_company()  
    6. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    7. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    8. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    9. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    10. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    11. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    12. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    13. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    14. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
```
**Logic Log** in Scenario: Delivery Note with the flag and zero net total uses the grand total as extra (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b1bf0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,596 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 199, company_id: 140, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 1  row: 0x10f633dd0  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,596 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 138 for customer 199 / company 140} id: None, customer_id: 199, company_id: 140, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 1  row: 0x10f633dd0  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,597 - logic_logger - INFO
....CustomerCompany[138] {Update - Adjusting customer_company: customer_credit_limit, bypass_credit_limit_check} id: 138, customer_id: 199, company_id: 140, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,597 - logic_logger - INFO
....CustomerCompany[138] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 138, customer_id: 199, company_id: 140, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,597 - logic_logger - INFO
....CustomerCompany[138] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 138, customer_id: 199, company_id: 140, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70db20  session: 0x10f5b1bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,597 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:25,597 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:25,598 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3df0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,601 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 199, company_id: 140, customer_company_id: None, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,601 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 199, company_id: 140, customer_company_id: None, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,601 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 199, company_id: 140, customer_company_id: None, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,601 - logic_logger - INFO
..DeliveryNote[None] {Formula bypass_extra_amount} id: None, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 1100, so_linked_uninvoiced_share: 0  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,602 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3df0)   										 - 2026-12-15 07:24:25,602 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3df0)   										 - 2026-12-15 07:24:25,603 - logic_logger - INFO
..DeliveryNote[42] {Commit Constraint} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100, net_total: 0, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 1100, so_linked_uninvoiced_share: 0  row: 0x10f668230  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,603 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,606 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 42, qty: 1, returned_qty: 0, net_amount: 0, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,606 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 42, qty: 1, returned_qty: 0, net_amount: 0, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,606 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 42, qty: 1, returned_qty: 0, net_amount: 0, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,606 - logic_logger - INFO
....DeliveryNote[42] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100.00, net_total: 0.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share: 0.00, bypass_extra_amount: 1100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669f40  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,606 - logic_logger - INFO
....DeliveryNote[42] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100.00, net_total: 0.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share: 0.00, bypass_extra_amount: 1100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669f40  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,607 - logic_logger - INFO
....DeliveryNote[42] {Prune Formula: unbilled_amount [['docstatus', 'status', 'net_total', 'unbilled_line_total']]} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100.00, net_total: 0.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share: 0.00, bypass_extra_amount: 1100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669f40  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,607 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,607 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,607 - logic_logger - INFO
....DeliveryNote[42] {Commit Constraint} id: 42, customer_id: 199, company_id: 140, customer_company_id: 138, grand_total: 1100.00, net_total: 0.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total: 0.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share: 0.00, bypass_extra_amount: 1100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f669f40  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,607 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Return and fully billed Delivery Notes are not checked ✅ (0.04 s)
&emsp;  Scenario: Return and fully billed Delivery Notes are not checked  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    When a draft return Delivery Note is entered for "Alice" at "Acme" with net total 1200 and grand total 1200  
&emsp;&emsp;    And a delivery line with qty 1 and net amount 1200 is added  
&emsp;&emsp;    And the Delivery Note is submitted  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    When a draft Delivery Note billed 100 percent is entered for "Alice" at "Acme" with net total 300 and grand total 300  
&emsp;&emsp;    And a delivery line with qty 1 and net amount 300 is added  
&emsp;&emsp;    And the Delivery Note is submitted  
&emsp;&emsp;    Then the transaction is accepted  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Return and fully billed Delivery Notes are not checked
```
  CustomerCompany  
    1. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  DeliveryNote  
    4. RowEvent DeliveryNote._link_customer_company()  
    5. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    6. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    7. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    8. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    9. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    10. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    11. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    12. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    13. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
```
**Logic Log** in Scenario: Return and fully billed Delivery Notes are not checked (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3350) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,629 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 200, company_id: 141, customer_company_id: None, grand_total: 1200, net_total: 1200, status: Draft, is_return: 1, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f66a7b0  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,629 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 200, company_id: 141, customer_company_id: None, grand_total: 1200, net_total: 1200, status: Draft, is_return: 1, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66a7b0  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,629 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 200, company_id: 141, customer_company_id: None, grand_total: 1200, net_total: 1200, status: Draft, is_return: 1, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66a7b0  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,629 - logic_logger - INFO
..DeliveryNote[None] {created CustomerCompany 139 for customer 200 / company 141} id: None, customer_id: 200, company_id: 141, customer_company_id: None, grand_total: 1200, net_total: 1200, status: Draft, is_return: 1, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66a7b0  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,630 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3350)   										 - 2026-12-15 07:24:25,630 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3350)   										 - 2026-12-15 07:24:25,630 - logic_logger - INFO
..DeliveryNote[43] {Commit Constraint} id: 43, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 1200, net_total: 1200, status: Draft, is_return: 1, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f66a7b0  session: 0x10f5b3350  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,630 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b17b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,633 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 43, qty: 1, returned_qty: 0, net_amount: 1200, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70cf70  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,633 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 43, qty: 1, returned_qty: 0, net_amount: 1200, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70cf70  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,633 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 43, qty: 1, returned_qty: 0, net_amount: 1200, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70cf70  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,634 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula grand_total_share} id: None, delivery_note_id: 43, qty: 1, returned_qty: 0, net_amount: 1200, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 1200.00  row: 0x10e70cf70  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,634 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula unbilled_amount} id: None, delivery_note_id: 43, qty: 1, returned_qty: 0, net_amount: 1200, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 1200.00, grand_total_share: 1200.00  row: 0x10e70cf70  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,634 - logic_logger - INFO
....DeliveryNote[43] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count, uninvoiced_share, unbilled_line_total} id: 43, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 1200.00, net_total: 1200.00, status: Draft, is_return: 1, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 1200.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 1200.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b4d0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,634 - logic_logger - INFO
....DeliveryNote[43] {Formula bypass_extra_amount} id: 43, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 1200.00, net_total: 1200.00, status: Draft, is_return: 1, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 1200.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 1200.00, bypass_extra_amount:  [0.00-->] 1200.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b4d0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,634 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b17b0)   										 - 2026-12-15 07:24:25,634 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b17b0)   										 - 2026-12-15 07:24:25,635 - logic_logger - INFO
....DeliveryNote[43] {Commit Constraint} id: 43, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 1200.00, net_total: 1200.00, status: Draft, is_return: 1, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 1200.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 1200.00, bypass_extra_amount:  [0.00-->] 1200.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b4d0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,635 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x1188a4f30) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,639 - logic_logger - INFO
..DeliveryNote[43] {Update - client} id: 43, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 1200.00, net_total: 1200.00, status:  [Draft-->] Submitted, is_return: 1, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 1200.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 1200.00, bypass_extra_amount: 1200.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b3e0  session: 0x1188a4f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,639 - logic_logger - INFO
..DeliveryNote[43] {Formula bypass_extra_amount} id: 43, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 1200.00, net_total: 1200.00, status:  [Draft-->] Submitted, is_return: 1, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 1200.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 1200.00, bypass_extra_amount:  [1200.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b3e0  session: 0x1188a4f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,639 - logic_logger - INFO
..DeliveryNote[43] {Formula unbilled_amount} id: 43, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 1200.00, net_total: 1200.00, status:  [Draft-->] Submitted, is_return: 1, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 1200.00, unbilled_amount:  [0.00-->] 1200.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 1200.00, bypass_extra_amount:  [1200.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b3e0  session: 0x1188a4f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,639 - logic_logger - INFO
....CustomerCompany[139] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 139, customer_id: 200, company_id: 141, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 1200.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e69a830  session: 0x1188a4f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,639 - logic_logger - INFO
....CustomerCompany[139] {Formula outstanding} id: 139, customer_id: 200, company_id: 141, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 1200.00, outstanding:  [0.00-->] 1200.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e69a830  session: 0x1188a4f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,639 - logic_logger - INFO
....CustomerCompany[139] {Formula outstanding_ignoring_sales_orders} id: 139, customer_id: 200, company_id: 141, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [0.00-->] 1200.00, outstanding:  [0.00-->] 1200.00, outstanding_ignoring_sales_orders:  [0.00-->] 1200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e69a830  session: 0x1188a4f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,639 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1188a4f30)   										 - 2026-12-15 07:24:25,640 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1188a4f30)   										 - 2026-12-15 07:24:25,640 - logic_logger - INFO
..DeliveryNote[43] {Commit Constraint} id: 43, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 1200.00, net_total: 1200.00, status:  [Draft-->] Submitted, is_return: 1, per_billed: 0.0000, docstatus:  [0-->] 1, unbilled_line_total: 1200.00, unbilled_amount:  [0.00-->] 1200.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 1200.00, bypass_extra_amount:  [1200.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f66b3e0  session: 0x1188a4f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,640 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3bd0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,644 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 200, company_id: 141, customer_company_id: None, grand_total: 300, net_total: 300, status: Draft, is_return: 0, per_billed: 100, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f668320  session: 0x10f5b3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,644 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 200, company_id: 141, customer_company_id: None, grand_total: 300, net_total: 300, status: Draft, is_return: 0, per_billed: 100, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668320  session: 0x10f5b3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,644 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 200, company_id: 141, customer_company_id: None, grand_total: 300, net_total: 300, status: Draft, is_return: 0, per_billed: 100, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668320  session: 0x10f5b3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,644 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3bd0)   										 - 2026-12-15 07:24:25,645 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3bd0)   										 - 2026-12-15 07:24:25,645 - logic_logger - INFO
..DeliveryNote[44] {Commit Constraint} id: 44, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 300, net_total: 300, status: Draft, is_return: 0, per_billed: 100, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f668320  session: 0x10f5b3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,645 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3570) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,648 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 44, qty: 1, returned_qty: 0, net_amount: 300, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70cf70  session: 0x10f5b3570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,648 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 44, qty: 1, returned_qty: 0, net_amount: 300, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70cf70  session: 0x10f5b3570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,648 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 44, qty: 1, returned_qty: 0, net_amount: 300, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70cf70  session: 0x10f5b3570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,648 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula grand_total_share} id: None, delivery_note_id: 44, qty: 1, returned_qty: 0, net_amount: 300, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 300.00  row: 0x10e70cf70  session: 0x10f5b3570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,649 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula unbilled_amount} id: None, delivery_note_id: 44, qty: 1, returned_qty: 0, net_amount: 300, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 300.00, grand_total_share: 300.00  row: 0x10e70cf70  session: 0x10f5b3570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,649 - logic_logger - INFO
....DeliveryNote[44] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count, uninvoiced_share, unbilled_line_total} id: 44, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 300.00, net_total: 300.00, status: Draft, is_return: 0, per_billed: 100.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 300.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 300.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668aa0  session: 0x10f5b3570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,649 - logic_logger - INFO
....DeliveryNote[44] {Formula bypass_extra_amount} id: 44, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 300.00, net_total: 300.00, status: Draft, is_return: 0, per_billed: 100.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 300.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 300.00, bypass_extra_amount:  [0.00-->] 300.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668aa0  session: 0x10f5b3570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,649 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3570)   										 - 2026-12-15 07:24:25,649 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3570)   										 - 2026-12-15 07:24:25,650 - logic_logger - INFO
....DeliveryNote[44] {Commit Constraint} id: 44, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 300.00, net_total: 300.00, status: Draft, is_return: 0, per_billed: 100.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 300.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 300.00, bypass_extra_amount:  [0.00-->] 300.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668aa0  session: 0x10f5b3570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,650 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2580) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,655 - logic_logger - INFO
..DeliveryNote[44] {Update - client} id: 44, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 300.00, net_total: 300.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 100.0000, docstatus:  [0-->] 1, unbilled_line_total: 300.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 300.00, bypass_extra_amount: 300.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668140  session: 0x10f5b2580  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,655 - logic_logger - INFO
..DeliveryNote[44] {Formula bypass_extra_amount} id: 44, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 300.00, net_total: 300.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 100.0000, docstatus:  [0-->] 1, unbilled_line_total: 300.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 300.00, bypass_extra_amount:  [300.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668140  session: 0x10f5b2580  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,655 - logic_logger - INFO
..DeliveryNote[44] {Formula unbilled_amount} id: 44, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 300.00, net_total: 300.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 100.0000, docstatus:  [0-->] 1, unbilled_line_total: 300.00, unbilled_amount:  [0.00-->] 300.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 300.00, bypass_extra_amount:  [300.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668140  session: 0x10f5b2580  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,655 - logic_logger - INFO
....CustomerCompany[139] {Update - Adjusting customer_company: unbilled_delivery_amount} id: 139, customer_id: 200, company_id: 141, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [1200.00-->] 1500.00, outstanding: 1200.00, outstanding_ignoring_sales_orders: 1200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d7b0  session: 0x10f5b2580  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,656 - logic_logger - INFO
....CustomerCompany[139] {Formula outstanding} id: 139, customer_id: 200, company_id: 141, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [1200.00-->] 1500.00, outstanding:  [1200.00-->] 1500.00, outstanding_ignoring_sales_orders: 1200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d7b0  session: 0x10f5b2580  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,656 - logic_logger - INFO
....CustomerCompany[139] {Formula outstanding_ignoring_sales_orders} id: 139, customer_id: 200, company_id: 141, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount:  [1200.00-->] 1500.00, outstanding:  [1200.00-->] 1500.00, outstanding_ignoring_sales_orders:  [1200.00-->] 1500.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d7b0  session: 0x10f5b2580  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,656 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2580)   										 - 2026-12-15 07:24:25,656 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2580)   										 - 2026-12-15 07:24:25,657 - logic_logger - INFO
..DeliveryNote[44] {Commit Constraint} id: 44, customer_id: 200, company_id: 141, customer_company_id: 139, grand_total: 300.00, net_total: 300.00, status:  [Draft-->] Submitted, is_return: 0, per_billed: 100.0000, docstatus:  [0-->] 1, unbilled_line_total: 300.00, unbilled_amount:  [0.00-->] 300.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 300.00, bypass_extra_amount:  [300.00-->] 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f668140  session: 0x10f5b2580  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,657 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales Invoice submit posts a debit and is checked ✅ (0.06 s)
&emsp;  Scenario: Sales Invoice submit posts a debit and is checked  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    When a draft Sales Invoice of 600 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And an invoice line with qty 1 is added  
&emsp;&emsp;    And the Sales Invoice is submitted  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the ledger_balance for "Alice" at "Acme" is 600  
&emsp;&emsp;    When a draft Sales Invoice of 401 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And an invoice line with qty 1 is added  
&emsp;&emsp;    And the Sales Invoice is submitted  
&emsp;&emsp;    Then the transaction is rejected with "(1001.00/1000.00)"  
&emsp;&emsp;    And the ledger_balance for "Alice" at "Acme" is 600  

<details markdown>
<summary>Rules exercised and logic log (5 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Sales Invoice submit posts a debit and is checked
```
  SalesInvoice  
    1. RowEvent SalesInvoice._post_sales_invoice()  
    2. Derive SalesInvoice.unlinked_line_count as Count(SalesInvoiceItem Where Rule.count(derive=models.SalesInvoice.unlinked_line_count, as_count_of=models.SalesInvoiceItem, where=lambda row: row.sales_order_id is None and row.delivery_note_item_id is None))  
  DeliveryNoteItem  
    3. Derive DeliveryNoteItem.billed_qty as Sum(SalesInvoiceItem.qty Where Rule.sum(derive=models.DeliveryNoteItem.billed_qty, as_sum_of=models.SalesInvoiceItem.qty, where=lambda row: row.counts_as_billed == 1))  
  SalesInvoiceItem  
    4. Derive SalesInvoiceItem.counts_as_billed as Formula (1): <function>  
  CustomerCompany  
    5. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    6. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    7. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  LedgerEntry  
    8. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    9. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Sales Invoice submit posts a debit and is checked (5 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3ce0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,675 - logic_logger - INFO
..SalesInvoice[None] {Insert - client} id: None, customer_id: 201, company_id: 142, grand_total: 600, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: None  row: 0x118a12d50  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,675 - logic_logger - INFO
..SalesInvoice[None] {server_defaults: unlinked_line_count } id: None, customer_id: 201, company_id: 142, grand_total: 600, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a12d50  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,675 - logic_logger - INFO
..SalesInvoice[None] {server aggregate_defaults: unlinked_line_count } id: None, customer_id: 201, company_id: 142, grand_total: 600, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a12d50  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,675 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:25,676 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:25,676 - logic_logger - INFO
..SalesInvoice[31] {Commit Constraint} id: 31, customer_id: 201, company_id: 142, grand_total: 600, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a12d50  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,676 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,680 - logic_logger - INFO
..SalesInvoiceItem[None] {Insert - client} id: None, sales_invoice_id: 31, qty: 1, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: None  row: 0x10eb468d0  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,680 - logic_logger - INFO
..SalesInvoiceItem[None] {server_defaults: counts_as_billed } id: None, sales_invoice_id: 31, qty: 1, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: 0  row: 0x10eb468d0  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,680 - logic_logger - INFO
....SalesInvoice[31] {Update - Adjusting sales_invoice: unlinked_line_count} id: 31, customer_id: 201, company_id: 142, grand_total: 600.00, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count:  [0-->] 1  row: 0x118889d10  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,681 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,681 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,682 - logic_logger - INFO
....SalesInvoice[31] {Commit Constraint} id: 31, customer_id: 201, company_id: 142, grand_total: 600.00, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count:  [0-->] 1  row: 0x118889d10  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,682 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3df0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,686 - logic_logger - INFO
..SalesInvoice[31] {Update - client} id: 31, customer_id: 201, company_id: 142, grand_total: 600.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 1  row: 0x118889310  session: 0x10f5b3df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,686 - logic_logger - INFO
....LedgerEntry[None] {server_defaults: debit credit is_cancelled amount } id: None, customer_id: None, company_id: None, customer_company_id: None, debit: 0, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f5f0  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,686 - logic_logger - INFO
....LedgerEntry[None] {Insert - Sales Invoice submitted} id: None, customer_id: 201, company_id: 142, customer_company_id: None, debit: 600.00, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f5f0  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,686 - logic_logger - INFO
....LedgerEntry[None] {created CustomerCompany 140 for customer 201 / company 142} id: None, customer_id: 201, company_id: 142, customer_company_id: None, debit: 600.00, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f5f0  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,687 - logic_logger - INFO
....LedgerEntry[None] {Formula amount} id: None, customer_id: 201, company_id: 142, customer_company_id: 140, debit: 600.00, credit: 0, is_cancelled: 0, amount: 600.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f5f0  session: 0x10f5b3df0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,688 - logic_logger - INFO
......CustomerCompany[140] {Update - Adjusting customer_company: ledger_balance} id: 140, customer_id: 201, company_id: 142, ledger_balance:  [0.00-->] 600.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b3df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,688 - logic_logger - INFO
......CustomerCompany[140] {Formula outstanding} id: 140, customer_id: 201, company_id: 142, ledger_balance:  [0.00-->] 600.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 600.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b3df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,688 - logic_logger - INFO
......CustomerCompany[140] {Formula outstanding_ignoring_sales_orders} id: 140, customer_id: 201, company_id: 142, ledger_balance:  [0.00-->] 600.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 600.00, outstanding_ignoring_sales_orders:  [0.00-->] 600.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b3df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,688 - logic_logger - INFO
....SalesInvoiceItem[31] {Update - Cascading sales_invoice.docstatus (,...)} id: 31, sales_invoice_id: 31, qty: 1.0000, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: 0  row: 0x118a3cd50  session: 0x10f5b3df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,689 - logic_logger - INFO
....SalesInvoiceItem[31] {Formula counts_as_billed} id: 31, sales_invoice_id: 31, qty: 1.0000, sales_order_id: None, delivery_note_item_id: None, counts_as_billed:  [0-->] 1  row: 0x118a3cd50  session: 0x10f5b3df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,689 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3df0)   										 - 2026-12-15 07:24:25,689 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3df0)   										 - 2026-12-15 07:24:25,690 - logic_logger - INFO
..SalesInvoice[31] {Commit Constraint} id: 31, customer_id: 201, company_id: 142, grand_total: 600.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 1  row: 0x118889310  session: 0x10f5b3df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,690 - logic_logger - INFO
..SalesInvoice[31] {credit check passed: outstanding 600.00 <= limit 1000.00} id: 31, customer_id: 201, company_id: 142, grand_total: 600.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 1  row: 0x118889310  session: 0x10f5b3df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,690 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1ae0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,698 - logic_logger - INFO
..SalesInvoice[None] {Insert - client} id: None, customer_id: 201, company_id: 142, grand_total: 401, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: None  row: 0x1188331b0  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,698 - logic_logger - INFO
..SalesInvoice[None] {server_defaults: unlinked_line_count } id: None, customer_id: 201, company_id: 142, grand_total: 401, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x1188331b0  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,698 - logic_logger - INFO
..SalesInvoice[None] {server aggregate_defaults: unlinked_line_count } id: None, customer_id: 201, company_id: 142, grand_total: 401, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x1188331b0  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,698 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:25,698 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:25,699 - logic_logger - INFO
..SalesInvoice[32] {Commit Constraint} id: 32, customer_id: 201, company_id: 142, grand_total: 401, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x1188331b0  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,699 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b28b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,702 - logic_logger - INFO
..SalesInvoiceItem[None] {Insert - client} id: None, sales_invoice_id: 32, qty: 1, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: None  row: 0x118805e50  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,702 - logic_logger - INFO
..SalesInvoiceItem[None] {server_defaults: counts_as_billed } id: None, sales_invoice_id: 32, qty: 1, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: 0  row: 0x118805e50  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,702 - logic_logger - INFO
....SalesInvoice[32] {Update - Adjusting sales_invoice: unlinked_line_count} id: 32, customer_id: 201, company_id: 142, grand_total: 401.00, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count:  [0-->] 1  row: 0x118a119f0  session: 0x10f5b28b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,702 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b28b0)   										 - 2026-12-15 07:24:25,703 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b28b0)   										 - 2026-12-15 07:24:25,703 - logic_logger - INFO
....SalesInvoice[32] {Commit Constraint} id: 32, customer_id: 201, company_id: 142, grand_total: 401.00, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count:  [0-->] 1  row: 0x118a119f0  session: 0x10f5b28b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,703 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales Invoice billing a delivery line without the flag is not checked ✅ (0.04 s)
&emsp;  Scenario: Sales Invoice billing a delivery line without the flag is not checked  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    When a ledger entry with debit 1200 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And a draft Delivery Note is entered for "Alice" at "Acme" with net total 100 and grand total 100  
&emsp;&emsp;    And a delivery line with qty 1 and net amount 100 is added  
&emsp;&emsp;    And a draft Sales Invoice of 100 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And an invoice line with qty 1 billing the delivery line is added  
&emsp;&emsp;    And the Sales Invoice is submitted  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the ledger_balance for "Alice" at "Acme" is 1300  

<details markdown>
<summary>Rules exercised and logic log (6 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Sales Invoice billing a delivery line without the flag is not checked
```
  CustomerCompany  
    1. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    2. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
    4. Derive CustomerCompany.unbilled_delivery_amount as Sum(DeliveryNote.unbilled_amount Where  - None)  
  LedgerEntry  
    5. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    6. RowEvent LedgerEntry._link_customer_company()  
  DeliveryNote  
    7. RowEvent DeliveryNote._link_customer_company()  
    8. Derive DeliveryNote.bypass_extra_amount as Formula (1): <function>  
    9. Derive DeliveryNote.unbilled_amount as Formula (2): <function>  
    10. Derive DeliveryNote.so_linked_uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.so_linked_uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None and row.sales_order_id is not None))  
    11. Derive DeliveryNote.unbilled_line_total as Sum(DeliveryNoteItem.unbilled_amount Where  - None)  
    12. Derive DeliveryNote.unlinked_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.unlinked_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_order_id is None and row.sales_invoice_id is None))  
    13. Derive DeliveryNote.uninvoiced_share as Sum(DeliveryNoteItem.grand_total_share Where Rule.sum(derive=models.DeliveryNote.uninvoiced_share, as_sum_of=models.DeliveryNoteItem.grand_total_share, where=lambda row: row.sales_invoice_id is None))  
    14. Derive DeliveryNote.no_invoice_line_count as Count(DeliveryNoteItem Where Rule.count(derive=models.DeliveryNote.no_invoice_line_count, as_count_of=models.DeliveryNoteItem, where=lambda row: row.sales_invoice_id is None))  
  DeliveryNoteItem  
    15. Derive DeliveryNoteItem.grand_total_share as Formula (1): <function>  
    16. Derive DeliveryNoteItem.unbilled_amount as Formula (2): <function>  
    17. Derive DeliveryNoteItem.billed_qty as Sum(SalesInvoiceItem.qty Where Rule.sum(derive=models.DeliveryNoteItem.billed_qty, as_sum_of=models.SalesInvoiceItem.qty, where=lambda row: row.counts_as_billed == 1))  
  SalesInvoice  
    18. RowEvent SalesInvoice._post_sales_invoice()  
    19. Derive SalesInvoice.unlinked_line_count as Count(SalesInvoiceItem Where Rule.count(derive=models.SalesInvoice.unlinked_line_count, as_count_of=models.SalesInvoiceItem, where=lambda row: row.sales_order_id is None and row.delivery_note_item_id is None))  
  SalesInvoiceItem  
    20. Derive SalesInvoiceItem.counts_as_billed as Formula (1): <function>  
```
**Logic Log** in Scenario: Sales Invoice billing a delivery line without the flag is not checked (6 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b29c0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,727 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 202, company_id: 143, customer_company_id: None, debit: 1200, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f6a0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,727 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 202, company_id: 143, customer_company_id: None, debit: 1200, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f6a0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,728 - logic_logger - INFO
..LedgerEntry[None] {created CustomerCompany 141 for customer 202 / company 143} id: None, customer_id: 202, company_id: 143, customer_company_id: None, debit: 1200, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f6a0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,728 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 202, company_id: 143, customer_company_id: 141, debit: 1200, credit: 0, is_cancelled: 0, amount: 1200, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f6a0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,728 - logic_logger - INFO
....CustomerCompany[141] {Update - Adjusting customer_company: ledger_balance} id: 141, customer_id: 202, company_id: 143, ledger_balance:  [0.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,729 - logic_logger - INFO
....CustomerCompany[141] {Formula outstanding} id: 141, customer_id: 202, company_id: 143, ledger_balance:  [0.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1200.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,729 - logic_logger - INFO
....CustomerCompany[141] {Formula outstanding_ignoring_sales_orders} id: 141, customer_id: 202, company_id: 143, ledger_balance:  [0.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1200.00, outstanding_ignoring_sales_orders:  [0.00-->] 1200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d230  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,729 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b29c0)   										 - 2026-12-15 07:24:25,729 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b29c0)   										 - 2026-12-15 07:24:25,729 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3ce0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,733 - logic_logger - INFO
..DeliveryNote[None] {Insert - client} id: None, customer_id: 202, company_id: 143, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: None, unbilled_amount: None, unlinked_line_count: None, no_invoice_line_count: None, uninvoiced_share: None, bypass_extra_amount: None, so_linked_uninvoiced_share: None  row: 0x10f669b80  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,733 - logic_logger - INFO
..DeliveryNote[None] {server_defaults: unbilled_line_total unbilled_amount unlinked_line_count no_invoice_line_count uninvoiced_share bypass_extra_amount so_linked_uninvoiced_share } id: None, customer_id: 202, company_id: 143, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f669b80  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,733 - logic_logger - INFO
..DeliveryNote[None] {server aggregate_defaults: unbilled_line_total unlinked_line_count no_invoice_line_count uninvoiced_share so_linked_uninvoiced_share } id: None, customer_id: 202, company_id: 143, customer_company_id: None, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f669b80  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,733 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:25,734 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:25,734 - logic_logger - INFO
..DeliveryNote[45] {Commit Constraint} id: 45, customer_id: 202, company_id: 143, customer_company_id: 141, grand_total: 100, net_total: 100, status: Draft, is_return: 0, per_billed: 0, docstatus: 0, unbilled_line_total: 0, unbilled_amount: 0, unlinked_line_count: 0, no_invoice_line_count: 0, uninvoiced_share: 0, bypass_extra_amount: 0, so_linked_uninvoiced_share: 0  row: 0x10f669b80  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,734 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,738 - logic_logger - INFO
..DeliveryNoteItem[None] {Insert - client} id: None, delivery_note_id: 45, qty: 1, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: None, unbilled_amount: None, grand_total_share: None  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,738 - logic_logger - INFO
..DeliveryNoteItem[None] {server_defaults: billed_qty unbilled_amount grand_total_share } id: None, delivery_note_id: 45, qty: 1, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,738 - logic_logger - INFO
..DeliveryNoteItem[None] {server aggregate_defaults: billed_qty } id: None, delivery_note_id: 45, qty: 1, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 0  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,738 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula grand_total_share} id: None, delivery_note_id: 45, qty: 1, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 0, grand_total_share: 100.00  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,738 - logic_logger - INFO
..DeliveryNoteItem[None] {Formula unbilled_amount} id: None, delivery_note_id: 45, qty: 1, returned_qty: 0, net_amount: 100, sales_order_id: None, sales_invoice_id: None, billed_qty: 0, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70f540  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,738 - logic_logger - INFO
....DeliveryNote[45] {Update - Adjusting delivery_note: unlinked_line_count, no_invoice_line_count, uninvoiced_share, unbilled_line_total} id: 45, customer_id: 202, company_id: 143, customer_company_id: 141, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount: 0.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6da6c0  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,738 - logic_logger - INFO
....DeliveryNote[45] {Formula bypass_extra_amount} id: 45, customer_id: 202, company_id: 143, customer_company_id: 141, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6da6c0  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,739 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,739 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,739 - logic_logger - INFO
....DeliveryNote[45] {Commit Constraint} id: 45, customer_id: 202, company_id: 143, customer_company_id: 141, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [0.00-->] 100.00, unbilled_amount: 0.00, unlinked_line_count:  [0-->] 1, no_invoice_line_count:  [0-->] 1, uninvoiced_share:  [0.00-->] 100.00, bypass_extra_amount:  [0.00-->] 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6da6c0  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,739 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3460) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,742 - logic_logger - INFO
..SalesInvoice[None] {Insert - client} id: None, customer_id: 202, company_id: 143, grand_total: 100, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: None  row: 0x118a11bd0  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,742 - logic_logger - INFO
..SalesInvoice[None] {server_defaults: unlinked_line_count } id: None, customer_id: 202, company_id: 143, grand_total: 100, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a11bd0  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,742 - logic_logger - INFO
..SalesInvoice[None] {server aggregate_defaults: unlinked_line_count } id: None, customer_id: 202, company_id: 143, grand_total: 100, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a11bd0  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,743 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3460)   										 - 2026-12-15 07:24:25,743 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3460)   										 - 2026-12-15 07:24:25,743 - logic_logger - INFO
..SalesInvoice[33] {Commit Constraint} id: 33, customer_id: 202, company_id: 143, grand_total: 100, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a11bd0  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,743 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3f00) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,746 - logic_logger - INFO
..SalesInvoiceItem[None] {Insert - client} id: None, sales_invoice_id: 33, qty: 1, sales_order_id: None, delivery_note_item_id: 48, counts_as_billed: None  row: 0x118807ed0  session: 0x10f5b3f00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,746 - logic_logger - INFO
..SalesInvoiceItem[None] {server_defaults: counts_as_billed } id: None, sales_invoice_id: 33, qty: 1, sales_order_id: None, delivery_note_item_id: 48, counts_as_billed: 0  row: 0x118807ed0  session: 0x10f5b3f00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,746 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3f00)   										 - 2026-12-15 07:24:25,747 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3f00)   										 - 2026-12-15 07:24:25,747 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3240) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,750 - logic_logger - INFO
..SalesInvoice[33] {Update - client} id: 33, customer_id: 202, company_id: 143, grand_total: 100.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 0  row: 0x118889c70  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,750 - logic_logger - INFO
....LedgerEntry[None] {server_defaults: debit credit is_cancelled amount } id: None, customer_id: None, company_id: None, customer_company_id: None, debit: 0, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d7b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,750 - logic_logger - INFO
....LedgerEntry[None] {Insert - Sales Invoice submitted} id: None, customer_id: 202, company_id: 143, customer_company_id: None, debit: 100.00, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d7b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,750 - logic_logger - INFO
....LedgerEntry[None] {Formula amount} id: None, customer_id: 202, company_id: 143, customer_company_id: 141, debit: 100.00, credit: 0, is_cancelled: 0, amount: 100.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d7b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,751 - logic_logger - INFO
......CustomerCompany[141] {Update - Adjusting customer_company: ledger_balance} id: 141, customer_id: 202, company_id: 143, ledger_balance:  [1200.00-->] 1300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 1200.00, outstanding_ignoring_sales_orders: 1200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,751 - logic_logger - INFO
......CustomerCompany[141] {Formula outstanding} id: 141, customer_id: 202, company_id: 143, ledger_balance:  [1200.00-->] 1300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [1200.00-->] 1300.00, outstanding_ignoring_sales_orders: 1200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,751 - logic_logger - INFO
......CustomerCompany[141] {Formula outstanding_ignoring_sales_orders} id: 141, customer_id: 202, company_id: 143, ledger_balance:  [1200.00-->] 1300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [1200.00-->] 1300.00, outstanding_ignoring_sales_orders:  [1200.00-->] 1300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,751 - logic_logger - INFO
....SalesInvoiceItem[33] {Update - Cascading sales_invoice.docstatus (,...)} id: 33, sales_invoice_id: 33, qty: 1.0000, sales_order_id: None, delivery_note_item_id: 48, counts_as_billed: 0  row: 0x1189fecd0  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,752 - logic_logger - INFO
....SalesInvoiceItem[33] {Formula counts_as_billed} id: 33, sales_invoice_id: 33, qty: 1.0000, sales_order_id: None, delivery_note_item_id: 48, counts_as_billed:  [0-->] 1  row: 0x1189fecd0  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,752 - logic_logger - INFO
......DeliveryNoteItem[48] {Update - Adjusting delivery_note_item: billed_qty} id: 48, delivery_note_id: 45, qty: 1.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 1.0000, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70d700  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,752 - logic_logger - INFO
......DeliveryNoteItem[48] {Prune Formula: grand_total_share [['net_amount', 'delivery_note.net_total', 'delivery_note.grand_total']]} id: 48, delivery_note_id: 45, qty: 1.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 1.0000, unbilled_amount: 100.00, grand_total_share: 100.00  row: 0x10e70d700  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,752 - logic_logger - INFO
......DeliveryNoteItem[48] {Formula unbilled_amount} id: 48, delivery_note_id: 45, qty: 1.0000, returned_qty: 0.0000, net_amount: 100.00, sales_order_id: None, sales_invoice_id: None, billed_qty:  [0.0000-->] 1.0000, unbilled_amount:  [100.00-->] 0, grand_total_share: 100.00  row: 0x10e70d700  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,752 - logic_logger - INFO
........DeliveryNote[45] {Update - Adjusting delivery_note: unbilled_line_total} id: 45, customer_id: 202, company_id: 143, customer_company_id: 141, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [100.00-->] 0.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d86e0  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,752 - logic_logger - INFO
........DeliveryNote[45] {Prune Formula: bypass_extra_amount [['docstatus', 'net_total', 'grand_total', 'uninvoiced_share', 'so_linked_uninvoiced_share']]} id: 45, customer_id: 202, company_id: 143, customer_company_id: 141, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [100.00-->] 0.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d86e0  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,752 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3240)   										 - 2026-12-15 07:24:25,753 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3240)   										 - 2026-12-15 07:24:25,754 - logic_logger - INFO
..SalesInvoice[33] {Commit Constraint} id: 33, customer_id: 202, company_id: 143, grand_total: 100.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 0  row: 0x118889c70  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,754 - logic_logger - INFO
........DeliveryNote[45] {Commit Constraint} id: 45, customer_id: 202, company_id: 143, customer_company_id: 141, grand_total: 100.00, net_total: 100.00, status: Draft, is_return: 0, per_billed: 0.0000, docstatus: 0, unbilled_line_total:  [100.00-->] 0.00, unbilled_amount: 0.00, unlinked_line_count: 1, no_invoice_line_count: 1, uninvoiced_share: 100.00, bypass_extra_amount: 100.00, so_linked_uninvoiced_share: 0.00  row: 0x10f6d86e0  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,754 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Sales Invoice with the flag is checked ignoring Sales Orders ✅ (0.05 s)
&emsp;  Scenario: Sales Invoice with the flag is checked ignoring Sales Orders  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given customer "Alice" has a credit limit of 1000 at "Acme" bypassing the Sales Order check  
&emsp;&emsp;    When a submitted Sales Order of 5000 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And a draft Sales Invoice of 900 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And an invoice line with qty 1 billing nothing but the Sales Order is added  
&emsp;&emsp;    And the Sales Invoice is submitted  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    When a draft Sales Invoice of 101 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And an invoice line with qty 1 billing nothing but the Sales Order is added  
&emsp;&emsp;    And the Sales Invoice is submitted  
&emsp;&emsp;    Then the transaction is rejected with "(1001.00/1000.00)"  

<details markdown>
<summary>Rules exercised and logic log (7 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Sales Invoice with the flag is checked ignoring Sales Orders
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
    3. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    4. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    5. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    6. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  CustomerCreditLimit  
    7. RowEvent CustomerCreditLimit._link_customer_company()  
  SalesOrder  
    8. Derive SalesOrder.open_amount as Formula (1): <function>  
    9. RowEvent SalesOrder._link_customer_company()  
  SalesInvoice  
    10. RowEvent SalesInvoice._post_sales_invoice()  
    11. Derive SalesInvoice.unlinked_line_count as Count(SalesInvoiceItem Where Rule.count(derive=models.SalesInvoice.unlinked_line_count, as_count_of=models.SalesInvoiceItem, where=lambda row: row.sales_order_id is None and row.delivery_note_item_id is None))  
  DeliveryNoteItem  
    12. Derive DeliveryNoteItem.billed_qty as Sum(SalesInvoiceItem.qty Where Rule.sum(derive=models.DeliveryNoteItem.billed_qty, as_sum_of=models.SalesInvoiceItem.qty, where=lambda row: row.counts_as_billed == 1))  
  SalesInvoiceItem  
    13. Derive SalesInvoiceItem.counts_as_billed as Formula (1): <function>  
  LedgerEntry  
    14. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    15. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Sales Invoice with the flag is checked ignoring Sales Orders (7 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,772 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 203, company_id: 144, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 1  row: 0x10eb46350  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,772 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 142 for customer 203 / company 144} id: None, customer_id: 203, company_id: 144, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 1  row: 0x10eb46350  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,773 - logic_logger - INFO
....CustomerCompany[142] {Update - Adjusting customer_company: customer_credit_limit, bypass_credit_limit_check} id: 142, customer_id: 203, company_id: 144, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70f1d0  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,773 - logic_logger - INFO
....CustomerCompany[142] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 142, customer_id: 203, company_id: 144, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70f1d0  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,773 - logic_logger - INFO
....CustomerCompany[142] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 142, customer_id: 203, company_id: 144, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70f1d0  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,773 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,774 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,774 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3ce0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,777 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 203, company_id: 144, customer_company_id: None, grand_total: 5000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x118a12210  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,777 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 203, company_id: 144, customer_company_id: None, grand_total: 5000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x118a12210  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,777 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 203, company_id: 144, customer_company_id: 142, grand_total: 5000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 5000  row: 0x118a12210  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,778 - logic_logger - INFO
....CustomerCompany[142] {Update - Adjusting customer_company: open_sales_order_amount} id: 142, customer_id: 203, company_id: 144, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 5000.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 1000.00, bypass_credit_limit_check: 1  row: 0x10e70cf70  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,778 - logic_logger - INFO
....CustomerCompany[142] {Formula outstanding} id: 142, customer_id: 203, company_id: 144, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 5000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 5000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 1000.00, bypass_credit_limit_check: 1  row: 0x10e70cf70  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,778 - logic_logger - INFO
....CustomerCompany[142] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 142, customer_id: 203, company_id: 144, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 5000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 5000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 1000.00, bypass_credit_limit_check: 1  row: 0x10e70cf70  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,778 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:25,778 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:25,779 - logic_logger - INFO
..SalesOrder[64] {Commit Constraint} id: 64, customer_id: 203, company_id: 144, customer_company_id: 142, grand_total: 5000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 5000  row: 0x118a12210  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,779 - logic_logger - INFO
..SalesOrder[64] {credit check bypassed at Sales Order (customer credit-limit row flag)} id: 64, customer_id: 203, company_id: 144, customer_company_id: 142, grand_total: 5000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 5000  row: 0x118a12210  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,779 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b28b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,783 - logic_logger - INFO
..SalesInvoice[None] {Insert - client} id: None, customer_id: 203, company_id: 144, grand_total: 900, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: None  row: 0x118a11c70  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,783 - logic_logger - INFO
..SalesInvoice[None] {server_defaults: unlinked_line_count } id: None, customer_id: 203, company_id: 144, grand_total: 900, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a11c70  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,783 - logic_logger - INFO
..SalesInvoice[None] {server aggregate_defaults: unlinked_line_count } id: None, customer_id: 203, company_id: 144, grand_total: 900, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a11c70  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,783 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b28b0)   										 - 2026-12-15 07:24:25,783 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b28b0)   										 - 2026-12-15 07:24:25,784 - logic_logger - INFO
..SalesInvoice[34] {Commit Constraint} id: 34, customer_id: 203, company_id: 144, grand_total: 900, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a11c70  session: 0x10f5b28b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,784 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2be0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,787 - logic_logger - INFO
..SalesInvoiceItem[None] {Insert - client} id: None, sales_invoice_id: 34, qty: 1, sales_order_id: 64, delivery_note_item_id: None, counts_as_billed: None  row: 0x118842050  session: 0x10f5b2be0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,787 - logic_logger - INFO
..SalesInvoiceItem[None] {server_defaults: counts_as_billed } id: None, sales_invoice_id: 34, qty: 1, sales_order_id: 64, delivery_note_item_id: None, counts_as_billed: 0  row: 0x118842050  session: 0x10f5b2be0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,787 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2be0)   										 - 2026-12-15 07:24:25,787 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2be0)   										 - 2026-12-15 07:24:25,787 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b29c0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,790 - logic_logger - INFO
..SalesInvoice[34] {Update - client} id: 34, customer_id: 203, company_id: 144, grand_total: 900.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 0  row: 0x118a136b0  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,790 - logic_logger - INFO
....LedgerEntry[None] {server_defaults: debit credit is_cancelled amount } id: None, customer_id: None, company_id: None, customer_company_id: None, debit: 0, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d700  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,791 - logic_logger - INFO
....LedgerEntry[None] {Insert - Sales Invoice submitted} id: None, customer_id: 203, company_id: 144, customer_company_id: None, debit: 900.00, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d700  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,791 - logic_logger - INFO
....LedgerEntry[None] {Formula amount} id: None, customer_id: 203, company_id: 144, customer_company_id: 142, debit: 900.00, credit: 0, is_cancelled: 0, amount: 900.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d700  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,791 - logic_logger - INFO
......CustomerCompany[142] {Update - Adjusting customer_company: ledger_balance} id: 142, customer_id: 203, company_id: 144, ledger_balance:  [0.00-->] 900.00, open_sales_order_amount: 5000.00, unbilled_delivery_amount: 0.00, outstanding: 5000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 1000.00, bypass_credit_limit_check: 1  row: 0x10e70d230  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,791 - logic_logger - INFO
......CustomerCompany[142] {Formula outstanding} id: 142, customer_id: 203, company_id: 144, ledger_balance:  [0.00-->] 900.00, open_sales_order_amount: 5000.00, unbilled_delivery_amount: 0.00, outstanding:  [5000.00-->] 5900.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 1000.00, bypass_credit_limit_check: 1  row: 0x10e70d230  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,791 - logic_logger - INFO
......CustomerCompany[142] {Formula outstanding_ignoring_sales_orders} id: 142, customer_id: 203, company_id: 144, ledger_balance:  [0.00-->] 900.00, open_sales_order_amount: 5000.00, unbilled_delivery_amount: 0.00, outstanding:  [5000.00-->] 5900.00, outstanding_ignoring_sales_orders:  [0.00-->] 900.00, customer_credit_limit: 1000.00, bypass_credit_limit_check: 1  row: 0x10e70d230  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,791 - logic_logger - INFO
....SalesInvoiceItem[34] {Update - Cascading sales_invoice.docstatus (,...)} id: 34, sales_invoice_id: 34, qty: 1.0000, sales_order_id: 64, delivery_note_item_id: None, counts_as_billed: 0  row: 0x1189fef50  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,792 - logic_logger - INFO
....SalesInvoiceItem[34] {Formula counts_as_billed} id: 34, sales_invoice_id: 34, qty: 1.0000, sales_order_id: 64, delivery_note_item_id: None, counts_as_billed:  [0-->] 1  row: 0x1189fef50  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,792 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b29c0)   										 - 2026-12-15 07:24:25,792 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b29c0)   										 - 2026-12-15 07:24:25,793 - logic_logger - INFO
..SalesInvoice[34] {Commit Constraint} id: 34, customer_id: 203, company_id: 144, grand_total: 900.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 0  row: 0x118a136b0  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,793 - logic_logger - INFO
..SalesInvoice[34] {credit check passed: outstanding 900.00 <= limit 1000.00} id: 34, customer_id: 203, company_id: 144, grand_total: 900.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 0  row: 0x118a136b0  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,794 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2f10) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,797 - logic_logger - INFO
..SalesInvoice[None] {Insert - client} id: None, customer_id: 203, company_id: 144, grand_total: 101, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: None  row: 0x118a11f90  session: 0x10f5b2f10  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,797 - logic_logger - INFO
..SalesInvoice[None] {server_defaults: unlinked_line_count } id: None, customer_id: 203, company_id: 144, grand_total: 101, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a11f90  session: 0x10f5b2f10  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,797 - logic_logger - INFO
..SalesInvoice[None] {server aggregate_defaults: unlinked_line_count } id: None, customer_id: 203, company_id: 144, grand_total: 101, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a11f90  session: 0x10f5b2f10  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,797 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2f10)   										 - 2026-12-15 07:24:25,797 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2f10)   										 - 2026-12-15 07:24:25,798 - logic_logger - INFO
..SalesInvoice[35] {Commit Constraint} id: 35, customer_id: 203, company_id: 144, grand_total: 101, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a11f90  session: 0x10f5b2f10  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,798 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b38a0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,801 - logic_logger - INFO
..SalesInvoiceItem[None] {Insert - client} id: None, sales_invoice_id: 35, qty: 1, sales_order_id: 64, delivery_note_item_id: None, counts_as_billed: None  row: 0x118805c50  session: 0x10f5b38a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,801 - logic_logger - INFO
..SalesInvoiceItem[None] {server_defaults: counts_as_billed } id: None, sales_invoice_id: 35, qty: 1, sales_order_id: 64, delivery_note_item_id: None, counts_as_billed: 0  row: 0x118805c50  session: 0x10f5b38a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,801 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b38a0)   										 - 2026-12-15 07:24:25,801 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b38a0)   										 - 2026-12-15 07:24:25,801 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Return and opening Sales Invoices are not checked ✅ (0.05 s)
&emsp;  Scenario: Return and opening Sales Invoices are not checked  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    When a ledger entry with debit 1200 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And a draft return Sales Invoice of 100 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And an invoice line with qty 1 is added  
&emsp;&emsp;    And the Sales Invoice is submitted  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the ledger_balance for "Alice" at "Acme" is 1100  
&emsp;&emsp;    When a draft opening Sales Invoice of 100 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And an invoice line with qty 1 is added  
&emsp;&emsp;    And the Sales Invoice is submitted  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the ledger_balance for "Alice" at "Acme" is 1200  

<details markdown>
<summary>Rules exercised and logic log (7 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Return and opening Sales Invoices are not checked
```
  CustomerCompany  
    1. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    2. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  LedgerEntry  
    4. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    5. RowEvent LedgerEntry._link_customer_company()  
  SalesInvoice  
    6. RowEvent SalesInvoice._post_sales_invoice()  
    7. Derive SalesInvoice.unlinked_line_count as Count(SalesInvoiceItem Where Rule.count(derive=models.SalesInvoice.unlinked_line_count, as_count_of=models.SalesInvoiceItem, where=lambda row: row.sales_order_id is None and row.delivery_note_item_id is None))  
  DeliveryNoteItem  
    8. Derive DeliveryNoteItem.billed_qty as Sum(SalesInvoiceItem.qty Where Rule.sum(derive=models.DeliveryNoteItem.billed_qty, as_sum_of=models.SalesInvoiceItem.qty, where=lambda row: row.counts_as_billed == 1))  
  SalesInvoiceItem  
    9. Derive SalesInvoiceItem.counts_as_billed as Formula (1): <function>  
```
**Logic Log** in Scenario: Return and opening Sales Invoices are not checked (7 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b1ae0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,823 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 204, company_id: 145, customer_company_id: None, debit: 1200, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d390  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,823 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 204, company_id: 145, customer_company_id: None, debit: 1200, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d390  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,823 - logic_logger - INFO
..LedgerEntry[None] {created CustomerCompany 143 for customer 204 / company 145} id: None, customer_id: 204, company_id: 145, customer_company_id: None, debit: 1200, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d390  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,824 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 204, company_id: 145, customer_company_id: 143, debit: 1200, credit: 0, is_cancelled: 0, amount: 1200, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d390  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,824 - logic_logger - INFO
....CustomerCompany[143] {Update - Adjusting customer_company: ledger_balance} id: 143, customer_id: 204, company_id: 145, ledger_balance:  [0.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f750  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,824 - logic_logger - INFO
....CustomerCompany[143] {Formula outstanding} id: 143, customer_id: 204, company_id: 145, ledger_balance:  [0.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1200.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f750  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,824 - logic_logger - INFO
....CustomerCompany[143] {Formula outstanding_ignoring_sales_orders} id: 143, customer_id: 204, company_id: 145, ledger_balance:  [0.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1200.00, outstanding_ignoring_sales_orders:  [0.00-->] 1200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f750  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,824 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:25,825 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:25,825 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b17b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,828 - logic_logger - INFO
..SalesInvoice[None] {Insert - client} id: None, customer_id: 204, company_id: 145, grand_total: 100, is_return: 1, is_opening: 0, docstatus: 0, unlinked_line_count: None  row: 0x118a109b0  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,828 - logic_logger - INFO
..SalesInvoice[None] {server_defaults: unlinked_line_count } id: None, customer_id: 204, company_id: 145, grand_total: 100, is_return: 1, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a109b0  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,829 - logic_logger - INFO
..SalesInvoice[None] {server aggregate_defaults: unlinked_line_count } id: None, customer_id: 204, company_id: 145, grand_total: 100, is_return: 1, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a109b0  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,829 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b17b0)   										 - 2026-12-15 07:24:25,829 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b17b0)   										 - 2026-12-15 07:24:25,829 - logic_logger - INFO
..SalesInvoice[36] {Commit Constraint} id: 36, customer_id: 204, company_id: 145, grand_total: 100, is_return: 1, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a109b0  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,829 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3bd0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,832 - logic_logger - INFO
..SalesInvoiceItem[None] {Insert - client} id: None, sales_invoice_id: 36, qty: 1, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: None  row: 0x10f630dd0  session: 0x10f5b3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,832 - logic_logger - INFO
..SalesInvoiceItem[None] {server_defaults: counts_as_billed } id: None, sales_invoice_id: 36, qty: 1, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: 0  row: 0x10f630dd0  session: 0x10f5b3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,832 - logic_logger - INFO
....SalesInvoice[36] {Update - Adjusting sales_invoice: unlinked_line_count} id: 36, customer_id: 204, company_id: 145, grand_total: 100.00, is_return: 1, is_opening: 0, docstatus: 0, unlinked_line_count:  [0-->] 1  row: 0x118a10050  session: 0x10f5b3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,833 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3bd0)   										 - 2026-12-15 07:24:25,833 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3bd0)   										 - 2026-12-15 07:24:25,833 - logic_logger - INFO
....SalesInvoice[36] {Commit Constraint} id: 36, customer_id: 204, company_id: 145, grand_total: 100.00, is_return: 1, is_opening: 0, docstatus: 0, unlinked_line_count:  [0-->] 1  row: 0x118a10050  session: 0x10f5b3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,833 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3240) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,837 - logic_logger - INFO
..SalesInvoice[36] {Update - client} id: 36, customer_id: 204, company_id: 145, grand_total: 100.00, is_return: 1, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 1  row: 0x118889130  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,837 - logic_logger - INFO
....LedgerEntry[None] {server_defaults: debit credit is_cancelled amount } id: None, customer_id: None, company_id: None, customer_company_id: None, debit: 0, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f5f0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,837 - logic_logger - INFO
....LedgerEntry[None] {Insert - Sales Invoice submitted} id: None, customer_id: 204, company_id: 145, customer_company_id: None, debit: 0, credit: 100.00, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f5f0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,837 - logic_logger - INFO
....LedgerEntry[None] {Formula amount} id: None, customer_id: 204, company_id: 145, customer_company_id: 143, debit: 0, credit: 100.00, is_cancelled: 0, amount: -100.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f5f0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,838 - logic_logger - INFO
......CustomerCompany[143] {Update - Adjusting customer_company: ledger_balance} id: 143, customer_id: 204, company_id: 145, ledger_balance:  [1200.00-->] 1100.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 1200.00, outstanding_ignoring_sales_orders: 1200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dd30  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,838 - logic_logger - INFO
......CustomerCompany[143] {Formula outstanding} id: 143, customer_id: 204, company_id: 145, ledger_balance:  [1200.00-->] 1100.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [1200.00-->] 1100.00, outstanding_ignoring_sales_orders: 1200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dd30  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,838 - logic_logger - INFO
......CustomerCompany[143] {Formula outstanding_ignoring_sales_orders} id: 143, customer_id: 204, company_id: 145, ledger_balance:  [1200.00-->] 1100.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [1200.00-->] 1100.00, outstanding_ignoring_sales_orders:  [1200.00-->] 1100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dd30  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,838 - logic_logger - INFO
....SalesInvoiceItem[36] {Update - Cascading sales_invoice.docstatus (,...)} id: 36, sales_invoice_id: 36, qty: 1.0000, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: 0  row: 0x10f57f750  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,839 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3240)   										 - 2026-12-15 07:24:25,839 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3240)   										 - 2026-12-15 07:24:25,839 - logic_logger - INFO
..SalesInvoice[36] {Commit Constraint} id: 36, customer_id: 204, company_id: 145, grand_total: 100.00, is_return: 1, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 1  row: 0x118889130  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,839 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1bf0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,846 - logic_logger - INFO
..SalesInvoice[None] {Insert - client} id: None, customer_id: 204, company_id: 145, grand_total: 100, is_return: 0, is_opening: 1, docstatus: 0, unlinked_line_count: None  row: 0x118a113b0  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,846 - logic_logger - INFO
..SalesInvoice[None] {server_defaults: unlinked_line_count } id: None, customer_id: 204, company_id: 145, grand_total: 100, is_return: 0, is_opening: 1, docstatus: 0, unlinked_line_count: 0  row: 0x118a113b0  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,846 - logic_logger - INFO
..SalesInvoice[None] {server aggregate_defaults: unlinked_line_count } id: None, customer_id: 204, company_id: 145, grand_total: 100, is_return: 0, is_opening: 1, docstatus: 0, unlinked_line_count: 0  row: 0x118a113b0  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,846 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:25,847 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1bf0)   										 - 2026-12-15 07:24:25,847 - logic_logger - INFO
..SalesInvoice[37] {Commit Constraint} id: 37, customer_id: 204, company_id: 145, grand_total: 100, is_return: 0, is_opening: 1, docstatus: 0, unlinked_line_count: 0  row: 0x118a113b0  session: 0x10f5b1bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,847 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3020) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,850 - logic_logger - INFO
..SalesInvoiceItem[None] {Insert - client} id: None, sales_invoice_id: 37, qty: 1, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: None  row: 0x118a24dd0  session: 0x10f5b3020  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,850 - logic_logger - INFO
..SalesInvoiceItem[None] {server_defaults: counts_as_billed } id: None, sales_invoice_id: 37, qty: 1, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: 0  row: 0x118a24dd0  session: 0x10f5b3020  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,850 - logic_logger - INFO
....SalesInvoice[37] {Update - Adjusting sales_invoice: unlinked_line_count} id: 37, customer_id: 204, company_id: 145, grand_total: 100.00, is_return: 0, is_opening: 1, docstatus: 0, unlinked_line_count:  [0-->] 1  row: 0x11885e670  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,850 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3020)   										 - 2026-12-15 07:24:25,850 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3020)   										 - 2026-12-15 07:24:25,851 - logic_logger - INFO
....SalesInvoice[37] {Commit Constraint} id: 37, customer_id: 204, company_id: 145, grand_total: 100.00, is_return: 0, is_opening: 1, docstatus: 0, unlinked_line_count:  [0-->] 1  row: 0x11885e670  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,851 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3680) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,854 - logic_logger - INFO
..SalesInvoice[37] {Update - client} id: 37, customer_id: 204, company_id: 145, grand_total: 100.00, is_return: 0, is_opening: 1, docstatus:  [0-->] 1, unlinked_line_count: 1  row: 0x11885ee90  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,854 - logic_logger - INFO
....LedgerEntry[None] {server_defaults: debit credit is_cancelled amount } id: None, customer_id: None, company_id: None, customer_company_id: None, debit: 0, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70df40  session: 0x10f5b3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,854 - logic_logger - INFO
....LedgerEntry[None] {Insert - Sales Invoice submitted} id: None, customer_id: 204, company_id: 145, customer_company_id: None, debit: 100.00, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70df40  session: 0x10f5b3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,854 - logic_logger - INFO
....LedgerEntry[None] {Formula amount} id: None, customer_id: 204, company_id: 145, customer_company_id: 143, debit: 100.00, credit: 0, is_cancelled: 0, amount: 100.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70df40  session: 0x10f5b3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,855 - logic_logger - INFO
......CustomerCompany[143] {Update - Adjusting customer_company: ledger_balance} id: 143, customer_id: 204, company_id: 145, ledger_balance:  [1100.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 1100.00, outstanding_ignoring_sales_orders: 1100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f5f0  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,855 - logic_logger - INFO
......CustomerCompany[143] {Formula outstanding} id: 143, customer_id: 204, company_id: 145, ledger_balance:  [1100.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [1100.00-->] 1200.00, outstanding_ignoring_sales_orders: 1100.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f5f0  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,856 - logic_logger - INFO
......CustomerCompany[143] {Formula outstanding_ignoring_sales_orders} id: 143, customer_id: 204, company_id: 145, ledger_balance:  [1100.00-->] 1200.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [1100.00-->] 1200.00, outstanding_ignoring_sales_orders:  [1100.00-->] 1200.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f5f0  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,856 - logic_logger - INFO
....SalesInvoiceItem[37] {Update - Cascading sales_invoice.docstatus (,...)} id: 37, sales_invoice_id: 37, qty: 1.0000, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: 0  row: 0x1188064d0  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,856 - logic_logger - INFO
....SalesInvoiceItem[37] {Formula counts_as_billed} id: 37, sales_invoice_id: 37, qty: 1.0000, sales_order_id: None, delivery_note_item_id: None, counts_as_billed:  [0-->] 1  row: 0x1188064d0  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,856 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3680)   										 - 2026-12-15 07:24:25,856 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3680)   										 - 2026-12-15 07:24:25,857 - logic_logger - INFO
..SalesInvoice[37] {Commit Constraint} id: 37, customer_id: 204, company_id: 145, grand_total: 100.00, is_return: 0, is_opening: 1, docstatus:  [0-->] 1, unlinked_line_count: 1  row: 0x11885ee90  session: 0x10f5b3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,857 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Cancelled Sales Invoice sets its ledger entry cancelled ✅ (0.04 s)
&emsp;  Scenario: Cancelled Sales Invoice sets its ledger entry cancelled  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    When a draft Sales Invoice of 600 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And an invoice line with qty 1 is added  
&emsp;&emsp;    And the Sales Invoice is submitted  
&emsp;&emsp;    And the Sales Invoice is cancelled  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the ledger_balance for "Alice" at "Acme" is 0  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Cancelled Sales Invoice sets its ledger entry cancelled
```
  SalesInvoice  
    1. RowEvent SalesInvoice._post_sales_invoice()  
    2. Derive SalesInvoice.unlinked_line_count as Count(SalesInvoiceItem Where Rule.count(derive=models.SalesInvoice.unlinked_line_count, as_count_of=models.SalesInvoiceItem, where=lambda row: row.sales_order_id is None and row.delivery_note_item_id is None))  
  DeliveryNoteItem  
    3. Derive DeliveryNoteItem.billed_qty as Sum(SalesInvoiceItem.qty Where Rule.sum(derive=models.DeliveryNoteItem.billed_qty, as_sum_of=models.SalesInvoiceItem.qty, where=lambda row: row.counts_as_billed == 1))  
  SalesInvoiceItem  
    4. Derive SalesInvoiceItem.counts_as_billed as Formula (1): <function>  
  CustomerCompany  
    5. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    6. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    7. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  LedgerEntry  
    8. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    9. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Cancelled Sales Invoice sets its ledger entry cancelled (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3460) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,875 - logic_logger - INFO
..SalesInvoice[None] {Insert - client} id: None, customer_id: 205, company_id: 146, grand_total: 600, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: None  row: 0x118a11b30  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,875 - logic_logger - INFO
..SalesInvoice[None] {server_defaults: unlinked_line_count } id: None, customer_id: 205, company_id: 146, grand_total: 600, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a11b30  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,875 - logic_logger - INFO
..SalesInvoice[None] {server aggregate_defaults: unlinked_line_count } id: None, customer_id: 205, company_id: 146, grand_total: 600, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a11b30  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,875 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3460)   										 - 2026-12-15 07:24:25,876 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3460)   										 - 2026-12-15 07:24:25,876 - logic_logger - INFO
..SalesInvoice[38] {Commit Constraint} id: 38, customer_id: 205, company_id: 146, grand_total: 600, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count: 0  row: 0x118a11b30  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,876 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,879 - logic_logger - INFO
..SalesInvoiceItem[None] {Insert - client} id: None, sales_invoice_id: 38, qty: 1, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: None  row: 0x10ea011d0  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,879 - logic_logger - INFO
..SalesInvoiceItem[None] {server_defaults: counts_as_billed } id: None, sales_invoice_id: 38, qty: 1, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: 0  row: 0x10ea011d0  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,879 - logic_logger - INFO
....SalesInvoice[38] {Update - Adjusting sales_invoice: unlinked_line_count} id: 38, customer_id: 205, company_id: 146, grand_total: 600.00, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count:  [0-->] 1  row: 0x118a12530  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,880 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,880 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,880 - logic_logger - INFO
....SalesInvoice[38] {Commit Constraint} id: 38, customer_id: 205, company_id: 146, grand_total: 600.00, is_return: 0, is_opening: 0, docstatus: 0, unlinked_line_count:  [0-->] 1  row: 0x118a12530  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,880 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3ce0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,883 - logic_logger - INFO
..SalesInvoice[38] {Update - client} id: 38, customer_id: 205, company_id: 146, grand_total: 600.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 1  row: 0x118a12350  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,883 - logic_logger - INFO
....LedgerEntry[None] {server_defaults: debit credit is_cancelled amount } id: None, customer_id: None, company_id: None, customer_company_id: None, debit: 0, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f1d0  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,884 - logic_logger - INFO
....LedgerEntry[None] {Insert - Sales Invoice submitted} id: None, customer_id: 205, company_id: 146, customer_company_id: None, debit: 600.00, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f1d0  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,884 - logic_logger - INFO
....LedgerEntry[None] {created CustomerCompany 144 for customer 205 / company 146} id: None, customer_id: 205, company_id: 146, customer_company_id: None, debit: 600.00, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f1d0  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,884 - logic_logger - INFO
....LedgerEntry[None] {Formula amount} id: None, customer_id: 205, company_id: 146, customer_company_id: 144, debit: 600.00, credit: 0, is_cancelled: 0, amount: 600.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f1d0  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,884 - logic_logger - INFO
......CustomerCompany[144] {Update - Adjusting customer_company: ledger_balance} id: 144, customer_id: 205, company_id: 146, ledger_balance:  [0.00-->] 600.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dd30  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,885 - logic_logger - INFO
......CustomerCompany[144] {Formula outstanding} id: 144, customer_id: 205, company_id: 146, ledger_balance:  [0.00-->] 600.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 600.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dd30  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,885 - logic_logger - INFO
......CustomerCompany[144] {Formula outstanding_ignoring_sales_orders} id: 144, customer_id: 205, company_id: 146, ledger_balance:  [0.00-->] 600.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 600.00, outstanding_ignoring_sales_orders:  [0.00-->] 600.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dd30  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,885 - logic_logger - INFO
....SalesInvoiceItem[38] {Update - Cascading sales_invoice.docstatus (,...)} id: 38, sales_invoice_id: 38, qty: 1.0000, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: 0  row: 0x118a277d0  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,885 - logic_logger - INFO
....SalesInvoiceItem[38] {Formula counts_as_billed} id: 38, sales_invoice_id: 38, qty: 1.0000, sales_order_id: None, delivery_note_item_id: None, counts_as_billed:  [0-->] 1  row: 0x118a277d0  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,885 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:25,886 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:25,886 - logic_logger - INFO
..SalesInvoice[38] {Commit Constraint} id: 38, customer_id: 205, company_id: 146, grand_total: 600.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 1  row: 0x118a12350  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,886 - logic_logger - INFO
..SalesInvoice[38] {credit check passed: outstanding 600.00 <= limit 1000.00} id: 38, customer_id: 205, company_id: 146, grand_total: 600.00, is_return: 0, is_opening: 0, docstatus:  [0-->] 1, unlinked_line_count: 1  row: 0x118a12350  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,887 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2470) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,890 - logic_logger - INFO
..SalesInvoice[38] {Update - client} id: 38, customer_id: 205, company_id: 146, grand_total: 600.00, is_return: 0, is_opening: 0, docstatus:  [1-->] 2, unlinked_line_count: 1  row: 0x11888a990  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,890 - logic_logger - INFO
....LedgerEntry[83] {Update - Sales Invoice cancelled} id: 83, customer_id: 205, company_id: 146, customer_company_id: 144, debit: 600.00, credit: 0.00, is_cancelled:  [0-->] 1, amount: 600.00, sales_invoice_id: 38, journal_entry_account_id: None  row: 0x10e70f750  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,891 - logic_logger - INFO
....LedgerEntry[83] {Prune Formula: amount [['debit', 'credit']]} id: 83, customer_id: 205, company_id: 146, customer_company_id: 144, debit: 600.00, credit: 0.00, is_cancelled:  [0-->] 1, amount: 600.00, sales_invoice_id: 38, journal_entry_account_id: None  row: 0x10e70f750  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,891 - logic_logger - INFO
......CustomerCompany[144] {Update - Adjusting customer_company: ledger_balance} id: 144, customer_id: 205, company_id: 146, ledger_balance:  [600.00-->] 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 600.00, outstanding_ignoring_sales_orders: 600.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70de90  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,891 - logic_logger - INFO
......CustomerCompany[144] {Formula outstanding} id: 144, customer_id: 205, company_id: 146, ledger_balance:  [600.00-->] 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [600.00-->] 0, outstanding_ignoring_sales_orders: 600.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70de90  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,891 - logic_logger - INFO
......CustomerCompany[144] {Formula outstanding_ignoring_sales_orders} id: 144, customer_id: 205, company_id: 146, ledger_balance:  [600.00-->] 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [600.00-->] 0, outstanding_ignoring_sales_orders:  [600.00-->] 0, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70de90  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,891 - logic_logger - INFO
....SalesInvoiceItem[38] {Update - Cascading sales_invoice.docstatus (,...)} id: 38, sales_invoice_id: 38, qty: 1.0000, sales_order_id: None, delivery_note_item_id: None, counts_as_billed: 1  row: 0x118a27350  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,892 - logic_logger - INFO
....SalesInvoiceItem[38] {Formula counts_as_billed} id: 38, sales_invoice_id: 38, qty: 1.0000, sales_order_id: None, delivery_note_item_id: None, counts_as_billed:  [1-->] 0  row: 0x118a27350  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,892 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2470)   										 - 2026-12-15 07:24:25,892 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2470)   										 - 2026-12-15 07:24:25,892 - logic_logger - INFO
..SalesInvoice[38] {Commit Constraint} id: 38, customer_id: 205, company_id: 146, grand_total: 600.00, is_return: 0, is_opening: 0, docstatus:  [1-->] 2, unlinked_line_count: 1  row: 0x11888a990  session: 0x10f5b2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,892 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Journal Entry with a customer debit is checked ✅ (0.04 s)
&emsp;  Scenario: Journal Entry with a customer debit is checked  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    When a draft Journal Entry at "Acme" with a customer line for "Alice" with debit 700 and credit 0 is entered  
&emsp;&emsp;    And the Journal Entry is submitted  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the ledger_balance for "Alice" at "Acme" is 700  
&emsp;&emsp;    When a draft Journal Entry at "Acme" with a customer line for "Alice" with debit 301 and credit 0 is entered  
&emsp;&emsp;    And the Journal Entry is submitted  
&emsp;&emsp;    Then the transaction is rejected with "(1001.00/1000.00)"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Journal Entry with a customer debit is checked
```
  JournalEntry  
    1. RowEvent JournalEntry._post_journal_entry()  
  CustomerCompany  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    4. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  LedgerEntry  
    5. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    6. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Journal Entry with a customer debit is checked (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b17b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,911 - logic_logger - INFO
..JournalEntry[None] {Insert - client} id: None, company_id: 147, docstatus: 0  row: 0x10f6bc1a0  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,911 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b17b0)   										 - 2026-12-15 07:24:25,911 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b17b0)   										 - 2026-12-15 07:24:25,912 - logic_logger - INFO
..JournalEntry[7] {Commit Constraint} id: 7, company_id: 147, docstatus: 0  row: 0x10f6bc1a0  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,912 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3240) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,919 - logic_logger - INFO
..JournalEntry[7] {Update - client} id: 7, company_id: 147, docstatus:  [0-->] 1  row: 0x10f6bf7e0  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,919 - logic_logger - INFO
....LedgerEntry[None] {server_defaults: debit credit is_cancelled amount } id: None, customer_id: None, company_id: None, customer_company_id: None, debit: 0, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d7b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,920 - logic_logger - INFO
....LedgerEntry[None] {Insert - Journal Entry submitted} id: None, customer_id: 206, company_id: 147, customer_company_id: None, debit: 700.00, credit: 0.00, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d7b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,920 - logic_logger - INFO
....LedgerEntry[None] {created CustomerCompany 145 for customer 206 / company 147} id: None, customer_id: 206, company_id: 147, customer_company_id: None, debit: 700.00, credit: 0.00, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d7b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,921 - logic_logger - INFO
....LedgerEntry[None] {Formula amount} id: None, customer_id: 206, company_id: 147, customer_company_id: 145, debit: 700.00, credit: 0.00, is_cancelled: 0, amount: 700.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d7b0  session: 0x10f5b3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,921 - logic_logger - INFO
......CustomerCompany[145] {Update - Adjusting customer_company: ledger_balance} id: 145, customer_id: 206, company_id: 147, ledger_balance:  [0.00-->] 700.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70de90  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,921 - logic_logger - INFO
......CustomerCompany[145] {Formula outstanding} id: 145, customer_id: 206, company_id: 147, ledger_balance:  [0.00-->] 700.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 700.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70de90  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,921 - logic_logger - INFO
......CustomerCompany[145] {Formula outstanding_ignoring_sales_orders} id: 145, customer_id: 206, company_id: 147, ledger_balance:  [0.00-->] 700.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 700.00, outstanding_ignoring_sales_orders:  [0.00-->] 700.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70de90  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,921 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3240)   										 - 2026-12-15 07:24:25,921 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3240)   										 - 2026-12-15 07:24:25,922 - logic_logger - INFO
..JournalEntry[7] {Commit Constraint} id: 7, company_id: 147, docstatus:  [0-->] 1  row: 0x10f6bf7e0  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,922 - logic_logger - INFO
..JournalEntry[7] {credit check passed: outstanding 700.00 <= limit 1000.00} id: 7, company_id: 147, docstatus:  [0-->] 1  row: 0x10f6bf7e0  session: 0x10f5b3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,923 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3460) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,929 - logic_logger - INFO
..JournalEntry[None] {Insert - client} id: None, company_id: 147, docstatus: 0  row: 0x10f6be270  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,929 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3460)   										 - 2026-12-15 07:24:25,930 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3460)   										 - 2026-12-15 07:24:25,930 - logic_logger - INFO
..JournalEntry[8] {Commit Constraint} id: 8, company_id: 147, docstatus: 0  row: 0x10f6be270  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,930 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Journal Entry with only a customer credit is not checked ✅ (0.04 s)
&emsp;  Scenario: Journal Entry with only a customer credit is not checked  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 1000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    When a ledger entry with debit 1500 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And a draft Journal Entry at "Acme" with a customer line for "Alice" with debit 0 and credit 200 is entered  
&emsp;&emsp;    And the Journal Entry is submitted  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the ledger_balance for "Alice" at "Acme" is 1300  
&emsp;&emsp;    When the Journal Entry is cancelled  
&emsp;&emsp;    Then the ledger_balance for "Alice" at "Acme" is 1500  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Journal Entry with only a customer credit is not checked
```
  CustomerCompany  
    1. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    2. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  LedgerEntry  
    4. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    5. RowEvent LedgerEntry._link_customer_company()  
  JournalEntry  
    6. RowEvent JournalEntry._post_journal_entry()  
```
**Logic Log** in Scenario: Journal Entry with only a customer credit is not checked (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,955 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 207, company_id: 148, customer_company_id: None, debit: 1500, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70dc80  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,955 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 207, company_id: 148, customer_company_id: None, debit: 1500, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70dc80  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,955 - logic_logger - INFO
..LedgerEntry[None] {created CustomerCompany 146 for customer 207 / company 148} id: None, customer_id: 207, company_id: 148, customer_company_id: None, debit: 1500, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70dc80  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,956 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 207, company_id: 148, customer_company_id: 146, debit: 1500, credit: 0, is_cancelled: 0, amount: 1500, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70dc80  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,956 - logic_logger - INFO
....CustomerCompany[146] {Update - Adjusting customer_company: ledger_balance} id: 146, customer_id: 207, company_id: 148, ledger_balance:  [0.00-->] 1500.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f1d0  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,956 - logic_logger - INFO
....CustomerCompany[146] {Formula outstanding} id: 146, customer_id: 207, company_id: 148, ledger_balance:  [0.00-->] 1500.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1500.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f1d0  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,956 - logic_logger - INFO
....CustomerCompany[146] {Formula outstanding_ignoring_sales_orders} id: 146, customer_id: 207, company_id: 148, ledger_balance:  [0.00-->] 1500.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1500.00, outstanding_ignoring_sales_orders:  [0.00-->] 1500.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f1d0  session: 0x10f5b3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,956 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,956 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:25,957 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3460) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,960 - logic_logger - INFO
..JournalEntry[None] {Insert - client} id: None, company_id: 148, docstatus: 0  row: 0x10f589860  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,960 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3460)   										 - 2026-12-15 07:24:25,960 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3460)   										 - 2026-12-15 07:24:25,960 - logic_logger - INFO
..JournalEntry[9] {Commit Constraint} id: 9, company_id: 148, docstatus: 0  row: 0x10f589860  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,961 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b29c0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,967 - logic_logger - INFO
..JournalEntry[9] {Update - client} id: 9, company_id: 148, docstatus:  [0-->] 1  row: 0x10f58bcb0  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,967 - logic_logger - INFO
....LedgerEntry[None] {server_defaults: debit credit is_cancelled amount } id: None, customer_id: None, company_id: None, customer_company_id: None, debit: 0, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d5a0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,967 - logic_logger - INFO
....LedgerEntry[None] {Insert - Journal Entry submitted} id: None, customer_id: 207, company_id: 148, customer_company_id: None, debit: 0.00, credit: 200.00, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d5a0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,967 - logic_logger - INFO
....LedgerEntry[None] {Formula amount} id: None, customer_id: 207, company_id: 148, customer_company_id: 146, debit: 0.00, credit: 200.00, is_cancelled: 0, amount: -200.00, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d5a0  session: 0x10f5b29c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:25,968 - logic_logger - INFO
......CustomerCompany[146] {Update - Adjusting customer_company: ledger_balance} id: 146, customer_id: 207, company_id: 148, ledger_balance:  [1500.00-->] 1300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 1500.00, outstanding_ignoring_sales_orders: 1500.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,968 - logic_logger - INFO
......CustomerCompany[146] {Formula outstanding} id: 146, customer_id: 207, company_id: 148, ledger_balance:  [1500.00-->] 1300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [1500.00-->] 1300.00, outstanding_ignoring_sales_orders: 1500.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,968 - logic_logger - INFO
......CustomerCompany[146] {Formula outstanding_ignoring_sales_orders} id: 146, customer_id: 207, company_id: 148, ledger_balance:  [1500.00-->] 1300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [1500.00-->] 1300.00, outstanding_ignoring_sales_orders:  [1500.00-->] 1300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70d390  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,968 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b29c0)   										 - 2026-12-15 07:24:25,968 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b29c0)   										 - 2026-12-15 07:24:25,969 - logic_logger - INFO
..JournalEntry[9] {Commit Constraint} id: 9, company_id: 148, docstatus:  [0-->] 1  row: 0x10f58bcb0  session: 0x10f5b29c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,969 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3570) (sqlalchemy before_flush)			 - 2026-12-15 07:24:25,975 - logic_logger - INFO
..JournalEntry[9] {Update - client} id: 9, company_id: 148, docstatus:  [1-->] 2  row: 0x10f6be820  session: 0x10f5b3570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,975 - logic_logger - INFO
....LedgerEntry[86] {Update - Journal Entry cancelled} id: 86, customer_id: 207, company_id: 148, customer_company_id: 146, debit: 0.00, credit: 200.00, is_cancelled:  [0-->] 1, amount: -200.00, sales_invoice_id: None, journal_entry_account_id: 9  row: 0x10e70dd30  session: 0x10f5b3570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,976 - logic_logger - INFO
....LedgerEntry[86] {Prune Formula: amount [['debit', 'credit']]} id: 86, customer_id: 207, company_id: 148, customer_company_id: 146, debit: 0.00, credit: 200.00, is_cancelled:  [0-->] 1, amount: -200.00, sales_invoice_id: None, journal_entry_account_id: 9  row: 0x10e70dd30  session: 0x10f5b3570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,976 - logic_logger - INFO
......CustomerCompany[146] {Update - Adjusting customer_company: ledger_balance} id: 146, customer_id: 207, company_id: 148, ledger_balance:  [1300.00-->] 1500.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 1300.00, outstanding_ignoring_sales_orders: 1300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b3570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,976 - logic_logger - INFO
......CustomerCompany[146] {Formula outstanding} id: 146, customer_id: 207, company_id: 148, ledger_balance:  [1300.00-->] 1500.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [1300.00-->] 1500.00, outstanding_ignoring_sales_orders: 1300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b3570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,976 - logic_logger - INFO
......CustomerCompany[146] {Formula outstanding_ignoring_sales_orders} id: 146, customer_id: 207, company_id: 148, ledger_balance:  [1300.00-->] 1500.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [1300.00-->] 1500.00, outstanding_ignoring_sales_orders:  [1300.00-->] 1500.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b3570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,976 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3570)   										 - 2026-12-15 07:24:25,977 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3570)   										 - 2026-12-15 07:24:25,977 - logic_logger - INFO
..JournalEntry[9] {Commit Constraint} id: 9, company_id: 148, docstatus:  [1-->] 2  row: 0x10f6be820  session: 0x10f5b3570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:25,977 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Credit Limit Lookup  
  Background:   # features/credit_limit_lookup.feature:3  

&nbsp;
&nbsp;

#### Scenario: Customer own row wins over group and company ✅ (0.03 s)
&emsp;  Scenario: Customer own row wins over group and company  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 5000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given group "Commercial" has a credit limit of 3000 at "Acme"  
&emsp;&emsp;    And customer "Alice" has a credit limit of 1000 at "Acme"  
&emsp;&emsp;    When a submitted Sales Order of 1000 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    When a submitted Sales Order of 1 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is rejected with "(1001.00/1000.00)"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Customer own row wins over group and company
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
    3. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    4. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  CustomerCreditLimit  
    5. RowEvent CustomerCreditLimit._link_customer_company()  
  SalesOrder  
    6. Derive SalesOrder.open_amount as Formula (1): <function>  
    7. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Customer own row wins over group and company (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b17b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,001 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 208, company_id: 149, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 0  row: 0x11887db50  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,001 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 147 for customer 208 / company 149} id: None, customer_id: 208, company_id: 149, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 0  row: 0x11887db50  session: 0x10f5b17b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,001 - logic_logger - INFO
....CustomerCompany[147] {Update - Adjusting customer_company: customer_credit_limit} id: 147, customer_id: 208, company_id: 149, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check: 0  row: 0x10e70f8b0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,002 - logic_logger - INFO
....CustomerCompany[147] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 147, customer_id: 208, company_id: 149, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check: 0  row: 0x10e70f8b0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,002 - logic_logger - INFO
....CustomerCompany[147] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 147, customer_id: 208, company_id: 149, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check: 0  row: 0x10e70f8b0  session: 0x10f5b17b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,002 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b17b0)   										 - 2026-12-15 07:24:26,002 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b17b0)   										 - 2026-12-15 07:24:26,003 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1ae0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,006 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 208, company_id: 149, customer_company_id: None, grand_total: 1000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x118a3b4d0  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,006 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 208, company_id: 149, customer_company_id: None, grand_total: 1000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x118a3b4d0  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,006 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 208, company_id: 149, customer_company_id: 147, grand_total: 1000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 1000  row: 0x118a3b4d0  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,007 - logic_logger - INFO
....CustomerCompany[147] {Update - Adjusting customer_company: open_sales_order_amount} id: 147, customer_id: 208, company_id: 149, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 1000.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 1000.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,007 - logic_logger - INFO
....CustomerCompany[147] {Formula outstanding} id: 147, customer_id: 208, company_id: 149, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 1000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 1000.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,007 - logic_logger - INFO
....CustomerCompany[147] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 147, customer_id: 208, company_id: 149, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 1000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 1000.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,007 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:26,007 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:26,007 - logic_logger - INFO
..SalesOrder[65] {Commit Constraint} id: 65, customer_id: 208, company_id: 149, customer_company_id: 147, grand_total: 1000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 1000  row: 0x118a3b4d0  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,008 - logic_logger - INFO
..SalesOrder[65] {credit check passed: outstanding 1000.00 <= limit 1000.00} id: 65, customer_id: 208, company_id: 149, customer_company_id: 147, grand_total: 1000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 1000  row: 0x118a3b4d0  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,008 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Customer row with zero limit falls to group row ✅ (0.03 s)
&emsp;  Scenario: Customer row with zero limit falls to group row  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 5000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given group "Commercial" has a credit limit of 3000 at "Acme"  
&emsp;&emsp;    And customer "Alice" has a credit limit of 0 at "Acme"  
&emsp;&emsp;    When a submitted Sales Order of 3001 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is rejected with "(3001.00/3000.00)"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Customer row with zero limit falls to group row
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
  CustomerCreditLimit  
    3. RowEvent CustomerCreditLimit._link_customer_company()  
```
**Logic Log** in Scenario: Customer row with zero limit falls to group row (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b1ae0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,032 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 209, company_id: 150, customer_company_id: None, credit_limit: 0, bypass_credit_limit_check: 0  row: 0x1188058d0  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,032 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 148 for customer 209 / company 150} id: None, customer_id: 209, company_id: 150, customer_company_id: None, credit_limit: 0, bypass_credit_limit_check: 0  row: 0x1188058d0  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,033 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:26,033 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:26,034 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Group row that bypasses the check falls to company default ✅ (0.03 s)
&emsp;  Scenario: Group row that bypasses the check falls to company default  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 5000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given group "Commercial" has a credit limit of 3000 at "Acme" bypassing the Sales Order check  
&emsp;&emsp;    When a submitted Sales Order of 4000 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    When a submitted Sales Order of 1001 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is rejected with "(5001.00/5000.00)"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Group row that bypasses the check falls to company default
```
  CustomerCompany  
    1. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  SalesOrder  
    3. Derive SalesOrder.open_amount as Formula (1): <function>  
    4. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Group row that bypasses the check falls to company default (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x1188a4380) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,058 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 210, company_id: 151, customer_company_id: None, grand_total: 4000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x118a7d950  session: 0x1188a4380  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,058 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 210, company_id: 151, customer_company_id: None, grand_total: 4000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x118a7d950  session: 0x1188a4380  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,058 - logic_logger - INFO
..SalesOrder[None] {created CustomerCompany 149 for customer 210 / company 151} id: None, customer_id: 210, company_id: 151, customer_company_id: None, grand_total: 4000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x118a7d950  session: 0x1188a4380  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,059 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 210, company_id: 151, customer_company_id: 149, grand_total: 4000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 4000  row: 0x118a7d950  session: 0x1188a4380  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,059 - logic_logger - INFO
....CustomerCompany[149] {Update - Adjusting customer_company: open_sales_order_amount} id: 149, customer_id: 210, company_id: 151, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 4000.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f3e0  session: 0x1188a4380  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,059 - logic_logger - INFO
....CustomerCompany[149] {Formula outstanding} id: 149, customer_id: 210, company_id: 151, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 4000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 4000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f3e0  session: 0x1188a4380  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,059 - logic_logger - INFO
....CustomerCompany[149] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 149, customer_id: 210, company_id: 151, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 4000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 4000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f3e0  session: 0x1188a4380  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,059 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1188a4380)   										 - 2026-12-15 07:24:26,059 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1188a4380)   										 - 2026-12-15 07:24:26,060 - logic_logger - INFO
..SalesOrder[66] {Commit Constraint} id: 66, customer_id: 210, company_id: 151, customer_company_id: 149, grand_total: 4000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 4000  row: 0x118a7d950  session: 0x1188a4380  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,060 - logic_logger - INFO
..SalesOrder[66] {credit check passed: outstanding 4000.00 <= limit 5000.00} id: 66, customer_id: 210, company_id: 151, customer_company_id: 149, grand_total: 4000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 4000  row: 0x118a7d950  session: 0x1188a4380  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,061 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: No credit-limit rows uses company default ✅ (0.02 s)
&emsp;  Scenario: No credit-limit rows uses company default  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 5000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    When a submitted Sales Order of 5001 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is rejected with "(5001.00/5000.00)"  

_No rules fired in this scenario's logic log._

&nbsp;
&nbsp;

#### Scenario: Zero limit everywhere means no credit check ✅ (0.02 s)
&emsp;  Scenario: Zero limit everywhere means no credit check  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 5000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given a company "Zero" with default credit limit 0  
&emsp;&emsp;    When a submitted Sales Order of 1000000 is entered for "Alice" at "Zero"  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the logic log shows "no credit limit"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Zero limit everywhere means no credit check
```
  CustomerCompany  
    1. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  SalesOrder  
    3. Derive SalesOrder.open_amount as Formula (1): <function>  
    4. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Zero limit everywhere means no credit check (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x1188a4270) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,101 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 212, company_id: 154, customer_company_id: None, grand_total: 1000000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x118a3b570  session: 0x1188a4270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,101 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 212, company_id: 154, customer_company_id: None, grand_total: 1000000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x118a3b570  session: 0x1188a4270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,101 - logic_logger - INFO
..SalesOrder[None] {created CustomerCompany 150 for customer 212 / company 154} id: None, customer_id: 212, company_id: 154, customer_company_id: None, grand_total: 1000000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x118a3b570  session: 0x1188a4270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,102 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 212, company_id: 154, customer_company_id: 150, grand_total: 1000000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 1000000  row: 0x118a3b570  session: 0x1188a4270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,102 - logic_logger - INFO
....CustomerCompany[150] {Update - Adjusting customer_company: open_sales_order_amount} id: 150, customer_id: 212, company_id: 154, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 1000000.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f800  session: 0x1188a4270  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,102 - logic_logger - INFO
....CustomerCompany[150] {Formula outstanding} id: 150, customer_id: 212, company_id: 154, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 1000000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1000000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f800  session: 0x1188a4270  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,102 - logic_logger - INFO
....CustomerCompany[150] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 150, customer_id: 212, company_id: 154, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 1000000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 1000000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70f800  session: 0x1188a4270  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,102 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1188a4270)   										 - 2026-12-15 07:24:26,103 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1188a4270)   										 - 2026-12-15 07:24:26,103 - logic_logger - INFO
..SalesOrder[67] {Commit Constraint} id: 67, customer_id: 212, company_id: 154, customer_company_id: 150, grand_total: 1000000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 1000000  row: 0x118a3b570  session: 0x1188a4270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,104 - logic_logger - INFO
..SalesOrder[67] {credit check: no credit limit for customer 212 / company 154 - no check} id: 67, customer_id: 212, company_id: 154, customer_company_id: 150, grand_total: 1000000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 1000000  row: 0x118a3b570  session: 0x1188a4270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,104 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Group row with zero limit means no limit ✅ (0.02 s)
&emsp;  Scenario: Group row with zero limit means no limit  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 5000  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given group "Commercial" has a credit limit of 0 at "Acme"  
&emsp;&emsp;    When a submitted Sales Order of 9000 is entered for "Alice" at "Acme"  
&emsp;&emsp;    Then the transaction is accepted  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Group row with zero limit means no limit
```
  CustomerCompany  
    1. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
    2. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
  SalesOrder  
    3. Derive SalesOrder.open_amount as Formula (1): <function>  
    4. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Group row with zero limit means no limit (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3460) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,125 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 213, company_id: 155, customer_company_id: None, grand_total: 9000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x10f5ed9f0  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,125 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 213, company_id: 155, customer_company_id: None, grand_total: 9000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x10f5ed9f0  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,125 - logic_logger - INFO
..SalesOrder[None] {created CustomerCompany 151 for customer 213 / company 155} id: None, customer_id: 213, company_id: 155, customer_company_id: None, grand_total: 9000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x10f5ed9f0  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,126 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 213, company_id: 155, customer_company_id: 151, grand_total: 9000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 9000  row: 0x10f5ed9f0  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,126 - logic_logger - INFO
....CustomerCompany[151] {Update - Adjusting customer_company: open_sales_order_amount} id: 151, customer_id: 213, company_id: 155, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 9000.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70fc20  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,126 - logic_logger - INFO
....CustomerCompany[151] {Formula outstanding} id: 151, customer_id: 213, company_id: 155, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 9000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 9000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70fc20  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,127 - logic_logger - INFO
....CustomerCompany[151] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 151, customer_id: 213, company_id: 155, ledger_balance: 0.00, open_sales_order_amount:  [0.00-->] 9000.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 9000.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70fc20  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,127 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3460)   										 - 2026-12-15 07:24:26,127 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3460)   										 - 2026-12-15 07:24:26,127 - logic_logger - INFO
..SalesOrder[68] {Commit Constraint} id: 68, customer_id: 213, company_id: 155, customer_company_id: 151, grand_total: 9000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 9000  row: 0x10f5ed9f0  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,128 - logic_logger - INFO
..SalesOrder[68] {credit check: no credit limit for customer 213 / company 155 - no check} id: 68, customer_id: 213, company_id: 155, customer_company_id: 151, grand_total: 9000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 9000  row: 0x10f5ed9f0  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,128 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Credit Limit Maintenance  
  Background:   # features/credit_limit_maintenance.feature:3  

&nbsp;
&nbsp;

#### Scenario: Second customer row for the same company is rejected ✅ (0.02 s)
&emsp;  Scenario: Second customer row for the same company is rejected  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 0  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given customer "Alice" has a credit limit of 1000 at "Acme"  
&emsp;&emsp;    When a second credit limit of 2000 at "Acme" is added for customer "Alice"  
&emsp;&emsp;    Then the transaction is rejected with "already has a credit-limit row"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Second customer row for the same company is rejected
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
  CustomerCreditLimit  
    3. RowEvent CustomerCreditLimit._link_customer_company()  
    4. Constraint CustomerCreditLimit._customer_row_unique Function: _customer_row_unique  
```
**Logic Log** in Scenario: Second customer row for the same company is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b39b0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,143 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 214, company_id: 156, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 0  row: 0x10eb90650  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,143 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 152 for customer 214 / company 156} id: None, customer_id: 214, company_id: 156, customer_company_id: None, credit_limit: 1000, bypass_credit_limit_check: 0  row: 0x10eb90650  session: 0x10f5b39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,144 - logic_logger - INFO
....CustomerCompany[152] {Update - Adjusting customer_company: customer_credit_limit} id: 152, customer_id: 214, company_id: 156, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check: 0  row: 0x10e70fd80  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,144 - logic_logger - INFO
....CustomerCompany[152] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 152, customer_id: 214, company_id: 156, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check: 0  row: 0x10e70fd80  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,144 - logic_logger - INFO
....CustomerCompany[152] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 152, customer_id: 214, company_id: 156, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 1000.00, bypass_credit_limit_check: 0  row: 0x10e70fd80  session: 0x10f5b39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,144 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b39b0)   										 - 2026-12-15 07:24:26,145 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b39b0)   										 - 2026-12-15 07:24:26,145 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3570) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,148 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 214, company_id: 156, customer_company_id: None, credit_limit: 2000, bypass_credit_limit_check: 0  row: 0x10f65dfd0  session: 0x10f5b3570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,148 - logic_logger - INFO
....CustomerCompany[152] {Update - Adjusting customer_company: customer_credit_limit} id: 152, customer_id: 214, company_id: 156, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [1000.00-->] 3000.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b3570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,149 - logic_logger - INFO
....CustomerCompany[152] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 152, customer_id: 214, company_id: 156, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [1000.00-->] 3000.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b3570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,149 - logic_logger - INFO
....CustomerCompany[152] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 152, customer_id: 214, company_id: 156, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [1000.00-->] 3000.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b3570  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,149 - logic_logger - INFO
..CustomerCreditLimit[None] {Constraint Failure (CustomerCreditLimit._customer_row_unique): Customer 214 already has a credit-limit row for company 156} id: None, customer_id: 214, company_id: 156, customer_company_id: 152, credit_limit: 2000, bypass_credit_limit_check: 0  row: 0x10f65dfd0  session: 0x10f5b3570  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,149 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Second group row for the same company is rejected ✅ (0.02 s)
&emsp;  Scenario: Second group row for the same company is rejected  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 0  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given group "Commercial" has a credit limit of 1000 at "Acme"  
&emsp;&emsp;    When a second credit limit of 2000 at "Acme" is added for group "Commercial"  
&emsp;&emsp;    Then the transaction is rejected with "already has a credit-limit row"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Second group row for the same company is rejected
```
  CustomerGroupCreditLimit  
    1. Constraint CustomerGroupCreditLimit._group_row_unique Function: _group_row_unique  
```
**Logic Log** in Scenario: Second group row for the same company is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x1188a5590) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,169 - logic_logger - INFO
..CustomerGroupCreditLimit[None] {Insert - client} id: None, customer_group_id: 153, company_id: 157, credit_limit: 2000, bypass_credit_limit_check: 0  row: 0x118a24b50  session: 0x1188a5590  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,169 - logic_logger - INFO
..CustomerGroupCreditLimit[None] {Constraint Failure (CustomerGroupCreditLimit._group_row_unique): Customer Group 153 already has a credit-limit row for company 157} id: None, customer_group_id: 153, company_id: 157, credit_limit: 2000, bypass_credit_limit_check: 0  row: 0x118a24b50  session: 0x1188a5590  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,170 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Limit below outstanding is rejected ✅ (0.03 s)
&emsp;  Scenario: Limit below outstanding is rejected  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 0  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given customer "Alice" has a credit limit of 0 at "Acme"  
&emsp;&emsp;    When a ledger entry with debit 800 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And customer "Alice" credit limit at "Acme" is changed to 799  
&emsp;&emsp;    Then the transaction is rejected with "below its current outstanding amount 800.00"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Limit below outstanding is rejected
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
    3. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    4. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    5. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  CustomerCreditLimit  
    6. RowEvent CustomerCreditLimit._link_customer_company()  
  LedgerEntry  
    7. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    8. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Limit below outstanding is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,184 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 216, company_id: 158, customer_company_id: None, credit_limit: 0, bypass_credit_limit_check: 0  row: 0x118807e50  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,184 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 153 for customer 216 / company 158} id: None, customer_id: 216, company_id: 158, customer_company_id: None, credit_limit: 0, bypass_credit_limit_check: 0  row: 0x118807e50  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,185 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:26,185 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:26,185 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1ae0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,188 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 216, company_id: 158, customer_company_id: None, debit: 800, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f490  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,188 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 216, company_id: 158, customer_company_id: None, debit: 800, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f490  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,188 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 216, company_id: 158, customer_company_id: 153, debit: 800, credit: 0, is_cancelled: 0, amount: 800, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70f490  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,189 - logic_logger - INFO
....CustomerCompany[153] {Update - Adjusting customer_company: ledger_balance} id: 153, customer_id: 216, company_id: 158, ledger_balance:  [0.00-->] 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,189 - logic_logger - INFO
....CustomerCompany[153] {Formula outstanding} id: 153, customer_id: 216, company_id: 158, ledger_balance:  [0.00-->] 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 800.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,189 - logic_logger - INFO
....CustomerCompany[153] {Formula outstanding_ignoring_sales_orders} id: 153, customer_id: 216, company_id: 158, ledger_balance:  [0.00-->] 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 800.00, outstanding_ignoring_sales_orders:  [0.00-->] 800.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,189 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:26,189 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:26,190 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Limit equal to outstanding is allowed ✅ (0.03 s)
&emsp;  Scenario: Limit equal to outstanding is allowed  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 0  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given customer "Alice" has a credit limit of 0 at "Acme"  
&emsp;&emsp;    When a ledger entry with debit 800 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And customer "Alice" credit limit at "Acme" is changed to 800  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the customer_credit_limit for "Alice" at "Acme" is 800  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Limit equal to outstanding is allowed
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
    3. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    4. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    5. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  CustomerCreditLimit  
    6. RowEvent CustomerCreditLimit._link_customer_company()  
  LedgerEntry  
    7. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    8. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Limit equal to outstanding is allowed (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x1188a5370) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,209 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 217, company_id: 159, customer_company_id: None, credit_limit: 0, bypass_credit_limit_check: 0  row: 0x10e9c1350  session: 0x1188a5370  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,209 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 154 for customer 217 / company 159} id: None, customer_id: 217, company_id: 159, customer_company_id: None, credit_limit: 0, bypass_credit_limit_check: 0  row: 0x10e9c1350  session: 0x1188a5370  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,210 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1188a5370)   										 - 2026-12-15 07:24:26,210 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1188a5370)   										 - 2026-12-15 07:24:26,211 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x1188a5040) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,214 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 217, company_id: 159, customer_company_id: None, debit: 800, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x118ae4940  session: 0x1188a5040  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,214 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 217, company_id: 159, customer_company_id: None, debit: 800, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x118ae4940  session: 0x1188a5040  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,214 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 217, company_id: 159, customer_company_id: 154, debit: 800, credit: 0, is_cancelled: 0, amount: 800, sales_invoice_id: None, journal_entry_account_id: None  row: 0x118ae4940  session: 0x1188a5040  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,214 - logic_logger - INFO
....CustomerCompany[154] {Update - Adjusting customer_company: ledger_balance} id: 154, customer_id: 217, company_id: 159, ledger_balance:  [0.00-->] 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x118ae4520  session: 0x1188a5040  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,214 - logic_logger - INFO
....CustomerCompany[154] {Formula outstanding} id: 154, customer_id: 217, company_id: 159, ledger_balance:  [0.00-->] 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 800.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x118ae4520  session: 0x1188a5040  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,214 - logic_logger - INFO
....CustomerCompany[154] {Formula outstanding_ignoring_sales_orders} id: 154, customer_id: 217, company_id: 159, ledger_balance:  [0.00-->] 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 800.00, outstanding_ignoring_sales_orders:  [0.00-->] 800.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x118ae4520  session: 0x1188a5040  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,215 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1188a5040)   										 - 2026-12-15 07:24:26,215 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1188a5040)   										 - 2026-12-15 07:24:26,215 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x1188a4e20) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,219 - logic_logger - INFO
..CustomerCreditLimit[44] {Update - client} id: 44, customer_id: 217, company_id: 159, customer_company_id: 154, credit_limit:  [0.00-->] 800, bypass_credit_limit_check: 0  row: 0x118840a50  session: 0x1188a4e20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,219 - logic_logger - INFO
....CustomerCompany[154] {Update - Adjusting customer_company: customer_credit_limit} id: 154, customer_id: 217, company_id: 159, ledger_balance: 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 800.00, outstanding_ignoring_sales_orders: 800.00, customer_credit_limit:  [0.00-->] 800.00, bypass_credit_limit_check: 0  row: 0x118ae47e0  session: 0x1188a4e20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,219 - logic_logger - INFO
....CustomerCompany[154] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 154, customer_id: 217, company_id: 159, ledger_balance: 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 800.00, outstanding_ignoring_sales_orders: 800.00, customer_credit_limit:  [0.00-->] 800.00, bypass_credit_limit_check: 0  row: 0x118ae47e0  session: 0x1188a4e20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,219 - logic_logger - INFO
....CustomerCompany[154] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 154, customer_id: 217, company_id: 159, ledger_balance: 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 800.00, outstanding_ignoring_sales_orders: 800.00, customer_credit_limit:  [0.00-->] 800.00, bypass_credit_limit_check: 0  row: 0x118ae47e0  session: 0x1188a4e20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,219 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1188a4e20)   										 - 2026-12-15 07:24:26,220 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1188a4e20)   										 - 2026-12-15 07:24:26,220 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Zero limit is allowed whatever the outstanding ✅ (0.03 s)
&emsp;  Scenario: Zero limit is allowed whatever the outstanding  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 0  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given customer "Alice" has a credit limit of 900 at "Acme"  
&emsp;&emsp;    When a ledger entry with debit 800 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And customer "Alice" credit limit at "Acme" is changed to 0  
&emsp;&emsp;    Then the transaction is accepted  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Zero limit is allowed whatever the outstanding
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
    3. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    4. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    5. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  CustomerCreditLimit  
    6. RowEvent CustomerCreditLimit._link_customer_company()  
  LedgerEntry  
    7. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    8. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Zero limit is allowed whatever the outstanding (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3bd0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,238 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 218, company_id: 160, customer_company_id: None, credit_limit: 900, bypass_credit_limit_check: 0  row: 0x11887c850  session: 0x10f5b3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,238 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 155 for customer 218 / company 160} id: None, customer_id: 218, company_id: 160, customer_company_id: None, credit_limit: 900, bypass_credit_limit_check: 0  row: 0x11887c850  session: 0x10f5b3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,239 - logic_logger - INFO
....CustomerCompany[155] {Update - Adjusting customer_company: customer_credit_limit} id: 155, customer_id: 218, company_id: 160, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 900.00, bypass_credit_limit_check: 0  row: 0x10e70fd80  session: 0x10f5b3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,239 - logic_logger - INFO
....CustomerCompany[155] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 155, customer_id: 218, company_id: 160, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 900.00, bypass_credit_limit_check: 0  row: 0x10e70fd80  session: 0x10f5b3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,239 - logic_logger - INFO
....CustomerCompany[155] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 155, customer_id: 218, company_id: 160, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 900.00, bypass_credit_limit_check: 0  row: 0x10e70fd80  session: 0x10f5b3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,239 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3bd0)   										 - 2026-12-15 07:24:26,240 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3bd0)   										 - 2026-12-15 07:24:26,240 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3460) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,243 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 218, company_id: 160, customer_company_id: None, debit: 800, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70cf70  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,243 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 218, company_id: 160, customer_company_id: None, debit: 800, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70cf70  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,243 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 218, company_id: 160, customer_company_id: 155, debit: 800, credit: 0, is_cancelled: 0, amount: 800, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70cf70  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,244 - logic_logger - INFO
....CustomerCompany[155] {Update - Adjusting customer_company: ledger_balance} id: 155, customer_id: 218, company_id: 160, ledger_balance:  [0.00-->] 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 900.00, bypass_credit_limit_check: 0  row: 0x10e70f490  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,244 - logic_logger - INFO
....CustomerCompany[155] {Formula outstanding} id: 155, customer_id: 218, company_id: 160, ledger_balance:  [0.00-->] 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 800.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 900.00, bypass_credit_limit_check: 0  row: 0x10e70f490  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,244 - logic_logger - INFO
....CustomerCompany[155] {Formula outstanding_ignoring_sales_orders} id: 155, customer_id: 218, company_id: 160, ledger_balance:  [0.00-->] 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 800.00, outstanding_ignoring_sales_orders:  [0.00-->] 800.00, customer_credit_limit: 900.00, bypass_credit_limit_check: 0  row: 0x10e70f490  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,244 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3460)   										 - 2026-12-15 07:24:26,244 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3460)   										 - 2026-12-15 07:24:26,245 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3020) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,248 - logic_logger - INFO
..CustomerCreditLimit[45] {Update - client} id: 45, customer_id: 218, company_id: 160, customer_company_id: 155, credit_limit:  [900.00-->] 0, bypass_credit_limit_check: 0  row: 0x10f65d5d0  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,248 - logic_logger - INFO
....CustomerCompany[155] {Update - Adjusting customer_company: customer_credit_limit} id: 155, customer_id: 218, company_id: 160, ledger_balance: 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 800.00, outstanding_ignoring_sales_orders: 800.00, customer_credit_limit:  [900.00-->] 0.00, bypass_credit_limit_check: 0  row: 0x10e70fac0  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,249 - logic_logger - INFO
....CustomerCompany[155] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 155, customer_id: 218, company_id: 160, ledger_balance: 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 800.00, outstanding_ignoring_sales_orders: 800.00, customer_credit_limit:  [900.00-->] 0.00, bypass_credit_limit_check: 0  row: 0x10e70fac0  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,249 - logic_logger - INFO
....CustomerCompany[155] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 155, customer_id: 218, company_id: 160, ledger_balance: 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 800.00, outstanding_ignoring_sales_orders: 800.00, customer_credit_limit:  [900.00-->] 0.00, bypass_credit_limit_check: 0  row: 0x10e70fac0  session: 0x10f5b3020  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,249 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3020)   										 - 2026-12-15 07:24:26,249 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3020)   										 - 2026-12-15 07:24:26,249 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Row with the flag ignores Sales Orders ✅ (0.03 s)
&emsp;  Scenario: Row with the flag ignores Sales Orders  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 0  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given customer "Alice" has a credit limit of 0 at "Acme" bypassing the Sales Order check  
&emsp;&emsp;    When a ledger entry with debit 300 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And a submitted Sales Order of 2000 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And customer "Alice" credit limit at "Acme" is changed to 300  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the bypass_credit_limit_check for "Alice" at "Acme" is 1  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Row with the flag ignores Sales Orders
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
    3. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    4. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    5. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
    6. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
  CustomerCreditLimit  
    7. RowEvent CustomerCreditLimit._link_customer_company()  
  LedgerEntry  
    8. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    9. RowEvent LedgerEntry._link_customer_company()  
  SalesOrder  
    10. Derive SalesOrder.open_amount as Formula (1): <function>  
    11. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Row with the flag ignores Sales Orders (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x1188a4f30) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,263 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 219, company_id: 161, customer_company_id: None, credit_limit: 0, bypass_credit_limit_check: 1  row: 0x118843e50  session: 0x1188a4f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,264 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 156 for customer 219 / company 161} id: None, customer_id: 219, company_id: 161, customer_company_id: None, credit_limit: 0, bypass_credit_limit_check: 1  row: 0x118843e50  session: 0x1188a4f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,264 - logic_logger - INFO
....CustomerCompany[156] {Update - Adjusting customer_company: bypass_credit_limit_check} id: 156, customer_id: 219, company_id: 161, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70dc80  session: 0x1188a4f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,264 - logic_logger - INFO
....CustomerCompany[156] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 156, customer_id: 219, company_id: 161, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70dc80  session: 0x1188a4f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,264 - logic_logger - INFO
....CustomerCompany[156] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 156, customer_id: 219, company_id: 161, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70dc80  session: 0x1188a4f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,264 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1188a4f30)   										 - 2026-12-15 07:24:26,265 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1188a4f30)   										 - 2026-12-15 07:24:26,265 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x1188a5260) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,268 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 219, company_id: 161, customer_company_id: None, debit: 300, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d390  session: 0x1188a5260  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,269 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 219, company_id: 161, customer_company_id: None, debit: 300, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d390  session: 0x1188a5260  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,269 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 219, company_id: 161, customer_company_id: 156, debit: 300, credit: 0, is_cancelled: 0, amount: 300, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70d390  session: 0x1188a5260  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,269 - logic_logger - INFO
....CustomerCompany[156] {Update - Adjusting customer_company: ledger_balance} id: 156, customer_id: 219, company_id: 161, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 1  row: 0x118ae47e0  session: 0x1188a5260  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,269 - logic_logger - INFO
....CustomerCompany[156] {Formula outstanding} id: 156, customer_id: 219, company_id: 161, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 1  row: 0x118ae47e0  session: 0x1188a5260  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,269 - logic_logger - INFO
....CustomerCompany[156] {Formula outstanding_ignoring_sales_orders} id: 156, customer_id: 219, company_id: 161, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders:  [0.00-->] 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 1  row: 0x118ae47e0  session: 0x1188a5260  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,269 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1188a5260)   										 - 2026-12-15 07:24:26,270 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1188a5260)   										 - 2026-12-15 07:24:26,270 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x1188a5150) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,273 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 219, company_id: 161, customer_company_id: None, grand_total: 2000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x118ab7d90  session: 0x1188a5150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,273 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 219, company_id: 161, customer_company_id: None, grand_total: 2000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x118ab7d90  session: 0x1188a5150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,273 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 219, company_id: 161, customer_company_id: 156, grand_total: 2000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 2000  row: 0x118ab7d90  session: 0x1188a5150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,274 - logic_logger - INFO
....CustomerCompany[156] {Update - Adjusting customer_company: open_sales_order_amount} id: 156, customer_id: 219, company_id: 161, ledger_balance: 300.00, open_sales_order_amount:  [0.00-->] 2000.00, unbilled_delivery_amount: 0.00, outstanding: 300.00, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 1  row: 0x118ae4890  session: 0x1188a5150  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,274 - logic_logger - INFO
....CustomerCompany[156] {Formula outstanding} id: 156, customer_id: 219, company_id: 161, ledger_balance: 300.00, open_sales_order_amount:  [0.00-->] 2000.00, unbilled_delivery_amount: 0.00, outstanding:  [300.00-->] 2300.00, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 1  row: 0x118ae4890  session: 0x1188a5150  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,274 - logic_logger - INFO
....CustomerCompany[156] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 156, customer_id: 219, company_id: 161, ledger_balance: 300.00, open_sales_order_amount:  [0.00-->] 2000.00, unbilled_delivery_amount: 0.00, outstanding:  [300.00-->] 2300.00, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 1  row: 0x118ae4890  session: 0x1188a5150  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,274 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1188a5150)   										 - 2026-12-15 07:24:26,274 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1188a5150)   										 - 2026-12-15 07:24:26,275 - logic_logger - INFO
..SalesOrder[69] {Commit Constraint} id: 69, customer_id: 219, company_id: 161, customer_company_id: 156, grand_total: 2000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 2000  row: 0x118ab7d90  session: 0x1188a5150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,275 - logic_logger - INFO
..SalesOrder[69] {credit check bypassed at Sales Order (customer credit-limit row flag)} id: 69, customer_id: 219, company_id: 161, customer_company_id: 156, grand_total: 2000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 2000  row: 0x118ab7d90  session: 0x1188a5150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,275 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x1188a5480) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,279 - logic_logger - INFO
..CustomerCreditLimit[46] {Update - client} id: 46, customer_id: 219, company_id: 161, customer_company_id: 156, credit_limit:  [0.00-->] 300, bypass_credit_limit_check: 1  row: 0x118af22d0  session: 0x1188a5480  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,279 - logic_logger - INFO
....CustomerCompany[156] {Update - Adjusting customer_company: customer_credit_limit} id: 156, customer_id: 219, company_id: 161, ledger_balance: 300.00, open_sales_order_amount: 2000.00, unbilled_delivery_amount: 0.00, outstanding: 2300.00, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit:  [0.00-->] 300.00, bypass_credit_limit_check: 1  row: 0x118ae4520  session: 0x1188a5480  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,279 - logic_logger - INFO
....CustomerCompany[156] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 156, customer_id: 219, company_id: 161, ledger_balance: 300.00, open_sales_order_amount: 2000.00, unbilled_delivery_amount: 0.00, outstanding: 2300.00, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit:  [0.00-->] 300.00, bypass_credit_limit_check: 1  row: 0x118ae4520  session: 0x1188a5480  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,279 - logic_logger - INFO
....CustomerCompany[156] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 156, customer_id: 219, company_id: 161, ledger_balance: 300.00, open_sales_order_amount: 2000.00, unbilled_delivery_amount: 0.00, outstanding: 2300.00, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit:  [0.00-->] 300.00, bypass_credit_limit_check: 1  row: 0x118ae4520  session: 0x1188a5480  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,279 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1188a5480)   										 - 2026-12-15 07:24:26,280 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1188a5480)   										 - 2026-12-15 07:24:26,280 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Row without the flag counts Sales Orders ✅ (0.03 s)
&emsp;  Scenario: Row without the flag counts Sales Orders  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 0  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given customer "Alice" has a credit limit of 0 at "Acme"  
&emsp;&emsp;    When a ledger entry with debit 300 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And a submitted Sales Order of 2000 is entered for "Alice" at "Acme"  
&emsp;&emsp;    And customer "Alice" credit limit at "Acme" is changed to 300  
&emsp;&emsp;    Then the transaction is rejected with "below its current outstanding amount 2300.00"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Row without the flag counts Sales Orders
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
    3. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    4. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    5. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
    6. Derive CustomerCompany.open_sales_order_amount as Sum(SalesOrder.open_amount Where  - None)  
  CustomerCreditLimit  
    7. RowEvent CustomerCreditLimit._link_customer_company()  
  LedgerEntry  
    8. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    9. RowEvent LedgerEntry._link_customer_company()  
  SalesOrder  
    10. Derive SalesOrder.open_amount as Formula (1): <function>  
    11. RowEvent SalesOrder._link_customer_company()  
```
**Logic Log** in Scenario: Row without the flag counts Sales Orders (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3790) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,297 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 220, company_id: 162, customer_company_id: None, credit_limit: 0, bypass_credit_limit_check: 0  row: 0x11887dbd0  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,298 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 157 for customer 220 / company 162} id: None, customer_id: 220, company_id: 162, customer_company_id: None, credit_limit: 0, bypass_credit_limit_check: 0  row: 0x11887dbd0  session: 0x10f5b3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,298 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3790)   										 - 2026-12-15 07:24:26,299 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3790)   										 - 2026-12-15 07:24:26,299 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b1ae0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,302 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 220, company_id: 162, customer_company_id: None, debit: 300, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70fa10  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,302 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 220, company_id: 162, customer_company_id: None, debit: 300, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70fa10  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,302 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 220, company_id: 162, customer_company_id: 157, debit: 300, credit: 0, is_cancelled: 0, amount: 300, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70fa10  session: 0x10f5b1ae0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,303 - logic_logger - INFO
....CustomerCompany[157] {Update - Adjusting customer_company: ledger_balance} id: 157, customer_id: 220, company_id: 162, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,303 - logic_logger - INFO
....CustomerCompany[157] {Formula outstanding} id: 157, customer_id: 220, company_id: 162, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,303 - logic_logger - INFO
....CustomerCompany[157] {Formula outstanding_ignoring_sales_orders} id: 157, customer_id: 220, company_id: 162, ledger_balance:  [0.00-->] 300.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 300.00, outstanding_ignoring_sales_orders:  [0.00-->] 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70cf70  session: 0x10f5b1ae0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,303 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:26,303 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b1ae0)   										 - 2026-12-15 07:24:26,304 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b2be0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,307 - logic_logger - INFO
..SalesOrder[None] {Insert - client} id: None, customer_id: 220, company_id: 162, customer_company_id: None, grand_total: 2000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: None  row: 0x1188331b0  session: 0x10f5b2be0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,307 - logic_logger - INFO
..SalesOrder[None] {server_defaults: open_amount } id: None, customer_id: 220, company_id: 162, customer_company_id: None, grand_total: 2000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 0  row: 0x1188331b0  session: 0x10f5b2be0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,307 - logic_logger - INFO
..SalesOrder[None] {Formula open_amount} id: None, customer_id: 220, company_id: 162, customer_company_id: 157, grand_total: 2000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 2000  row: 0x1188331b0  session: 0x10f5b2be0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,307 - logic_logger - INFO
....CustomerCompany[157] {Update - Adjusting customer_company: open_sales_order_amount} id: 157, customer_id: 220, company_id: 162, ledger_balance: 300.00, open_sales_order_amount:  [0.00-->] 2000.00, unbilled_delivery_amount: 0.00, outstanding: 300.00, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,307 - logic_logger - INFO
....CustomerCompany[157] {Formula outstanding} id: 157, customer_id: 220, company_id: 162, ledger_balance: 300.00, open_sales_order_amount:  [0.00-->] 2000.00, unbilled_delivery_amount: 0.00, outstanding:  [300.00-->] 2300.00, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,308 - logic_logger - INFO
....CustomerCompany[157] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 157, customer_id: 220, company_id: 162, ledger_balance: 300.00, open_sales_order_amount:  [0.00-->] 2000.00, unbilled_delivery_amount: 0.00, outstanding:  [300.00-->] 2300.00, outstanding_ignoring_sales_orders: 300.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70dc80  session: 0x10f5b2be0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,308 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b2be0)   										 - 2026-12-15 07:24:26,308 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b2be0)   										 - 2026-12-15 07:24:26,308 - logic_logger - INFO
..SalesOrder[70] {Commit Constraint} id: 70, customer_id: 220, company_id: 162, customer_company_id: 157, grand_total: 2000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 2000  row: 0x1188331b0  session: 0x10f5b2be0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,309 - logic_logger - INFO
..SalesOrder[70] {credit check: no credit limit for customer 220 / company 162 - no check} id: 70, customer_id: 220, company_id: 162, customer_company_id: 157, grand_total: 2000, per_billed: 0, status: To Deliver and Bill, docstatus: 1, open_amount: 2000  row: 0x1188331b0  session: 0x10f5b2be0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,309 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Copy from group replaces the customer rows ✅ (0.04 s)
&emsp;  Scenario: Copy from group replaces the customer rows  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 0  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given a company "Beta" with default credit limit 0  
&emsp;&emsp;    And customer "Alice" has a credit limit of 100 at "Acme"  
&emsp;&emsp;    And group "Commercial" has a credit limit of 5000 at "Acme"  
&emsp;&emsp;    And group "Commercial" has a credit limit of 7000 at "Beta" bypassing the Sales Order check  
&emsp;&emsp;    When credit limits are copied from the group for customer "Alice"  
&emsp;&emsp;    Then the transaction is accepted  
&emsp;&emsp;    And the customer_credit_limit for "Alice" at "Acme" is 5000  
&emsp;&emsp;    And the customer_credit_limit for "Alice" at "Beta" is 7000  
&emsp;&emsp;    And the bypass_credit_limit_check for "Alice" at "Beta" is 1  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Copy from group replaces the customer rows
```
  CustomerCompany  
    1. Derive CustomerCompany.customer_credit_limit as Sum(CustomerCreditLimit.credit_limit Where  - None)  
    2. Derive CustomerCompany.bypass_credit_limit_check as Sum(CustomerCreditLimit.bypass_credit_limit_check Where  - None)  
  CustomerCreditLimit  
    3. RowEvent CustomerCreditLimit._link_customer_company()  
```
**Logic Log** in Scenario: Copy from group replaces the customer rows (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x1188a4f30) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,331 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 221, company_id: 163, customer_company_id: None, credit_limit: 100, bypass_credit_limit_check: 0  row: 0x118a25cd0  session: 0x1188a4f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,331 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 158 for customer 221 / company 163} id: None, customer_id: 221, company_id: 163, customer_company_id: None, credit_limit: 100, bypass_credit_limit_check: 0  row: 0x118a25cd0  session: 0x1188a4f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,332 - logic_logger - INFO
....CustomerCompany[158] {Update - Adjusting customer_company: customer_credit_limit} id: 158, customer_id: 221, company_id: 163, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 100.00, bypass_credit_limit_check: 0  row: 0x118ae4940  session: 0x1188a4f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,332 - logic_logger - INFO
....CustomerCompany[158] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 158, customer_id: 221, company_id: 163, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 100.00, bypass_credit_limit_check: 0  row: 0x118ae4940  session: 0x1188a4f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,332 - logic_logger - INFO
....CustomerCompany[158] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 158, customer_id: 221, company_id: 163, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 100.00, bypass_credit_limit_check: 0  row: 0x118ae4940  session: 0x1188a4f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,332 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x1188a4f30)   										 - 2026-12-15 07:24:26,333 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x1188a4f30)   										 - 2026-12-15 07:24:26,334 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3ce0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,345 - logic_logger - INFO
..CustomerCreditLimit[48] {Delete - client} id: 48, customer_id: 221, company_id: 163, customer_company_id: 158, credit_limit: 100.00, bypass_credit_limit_check: 0  row: 0x10f57cad0  session: 0x10f5b3ce0  ins_upd_dlt: dlt, initial: dlt - 2026-12-15 07:24:26,345 - logic_logger - INFO
....CustomerCompany[158] {Update - Adjusting customer_company: customer_credit_limit} id: 158, customer_id: 221, company_id: 163, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [100.00-->] 0.00, bypass_credit_limit_check: 0  row: 0x10e70fac0  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,345 - logic_logger - INFO
....CustomerCompany[158] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 158, customer_id: 221, company_id: 163, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [100.00-->] 0.00, bypass_credit_limit_check: 0  row: 0x10e70fac0  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,346 - logic_logger - INFO
....CustomerCompany[158] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 158, customer_id: 221, company_id: 163, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [100.00-->] 0.00, bypass_credit_limit_check: 0  row: 0x10e70fac0  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,346 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:26,346 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:26,346 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10f5b3ce0) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,347 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 221, company_id: 163, customer_company_id: None, credit_limit: 5000.00, bypass_credit_limit_check: 0  row: 0x10eb46350  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,347 - logic_logger - INFO
....CustomerCompany[158] {Update - Adjusting customer_company: customer_credit_limit} id: 158, customer_id: 221, company_id: 163, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 5000.00, bypass_credit_limit_check: 0  row: 0x10e70fac0  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,348 - logic_logger - INFO
....CustomerCompany[158] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 158, customer_id: 221, company_id: 163, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 5000.00, bypass_credit_limit_check: 0  row: 0x10e70fac0  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,348 - logic_logger - INFO
....CustomerCompany[158] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 158, customer_id: 221, company_id: 163, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 5000.00, bypass_credit_limit_check: 0  row: 0x10e70fac0  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,348 - logic_logger - INFO
..CustomerCreditLimit[None] {Insert - client} id: None, customer_id: 221, company_id: 164, customer_company_id: None, credit_limit: 7000.00, bypass_credit_limit_check: 1  row: 0x10f633cd0  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,348 - logic_logger - INFO
..CustomerCreditLimit[None] {created CustomerCompany 159 for customer 221 / company 164} id: None, customer_id: 221, company_id: 164, customer_company_id: None, credit_limit: 7000.00, bypass_credit_limit_check: 1  row: 0x10f633cd0  session: 0x10f5b3ce0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,349 - logic_logger - INFO
....CustomerCompany[159] {Update - Adjusting customer_company: customer_credit_limit, bypass_credit_limit_check} id: 159, customer_id: 221, company_id: 164, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 7000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70fd80  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,349 - logic_logger - INFO
....CustomerCompany[159] {Prune Formula: outstanding [['ledger_balance', 'open_sales_order_amount', 'unbilled_delivery_amount']]} id: 159, customer_id: 221, company_id: 164, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 7000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70fd80  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,349 - logic_logger - INFO
....CustomerCompany[159] {Prune Formula: outstanding_ignoring_sales_orders [['ledger_balance', 'unbilled_delivery_amount']]} id: 159, customer_id: 221, company_id: 164, ledger_balance: 0.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit:  [0.00-->] 7000.00, bypass_credit_limit_check:  [0-->] 1  row: 0x10e70fd80  session: 0x10f5b3ce0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,349 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:26,349 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3ce0)   										 - 2026-12-15 07:24:26,350 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Copy from group is rejected when a copied limit is below outstanding ✅ (0.02 s)
&emsp;  Scenario: Copy from group is rejected when a copied limit is below outstanding  
&emsp;&emsp;    Given a new credit scenario  
&emsp;&emsp;    And a company "Acme" with default credit limit 0  
&emsp;&emsp;    And a customer group "Commercial"  
&emsp;&emsp;    And a customer "Alice" in group "Commercial"  
&emsp;&emsp;    Given group "Commercial" has a credit limit of 500 at "Acme"  
&emsp;&emsp;    When a ledger entry with debit 800 and credit 0 is posted for "Alice" at "Acme"  
&emsp;&emsp;    And credit limits are copied from the group for customer "Alice"  
&emsp;&emsp;    Then the transaction is rejected with "below its current outstanding amount"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Copy from group is rejected when a copied limit is below outstanding
```
  CustomerCompany  
    1. Derive CustomerCompany.outstanding as Formula (1): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    2. Derive CustomerCompany.outstanding_ignoring_sales_orders as Formula (2): Rule.formula(derive=models.CustomerCompany.outsta [...]  
    3. Derive CustomerCompany.ledger_balance as Sum(LedgerEntry.amount Where Rule.sum(derive=models.CustomerCompany.ledger_balance, as_sum_of=models.LedgerEntry.amount, where=lambda row: row.is_cancelled != 1))  
  LedgerEntry  
    4. Derive LedgerEntry.amount as Formula (1): Rule.formula(derive=models.LedgerEntry.amount, as [...]  
    5. RowEvent LedgerEntry._link_customer_company()  
```
**Logic Log** in Scenario: Copy from group is rejected when a copied limit is below outstanding (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10f5b3460) (sqlalchemy before_flush)			 - 2026-12-15 07:24:26,377 - logic_logger - INFO
..LedgerEntry[None] {Insert - client} id: None, customer_id: 222, company_id: 165, customer_company_id: None, debit: 800, credit: 0, is_cancelled: 0, amount: None, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70fd80  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,377 - logic_logger - INFO
..LedgerEntry[None] {server_defaults: amount } id: None, customer_id: 222, company_id: 165, customer_company_id: None, debit: 800, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70fd80  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,377 - logic_logger - INFO
..LedgerEntry[None] {created CustomerCompany 160 for customer 222 / company 165} id: None, customer_id: 222, company_id: 165, customer_company_id: None, debit: 800, credit: 0, is_cancelled: 0, amount: 0, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70fd80  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,378 - logic_logger - INFO
..LedgerEntry[None] {Formula amount} id: None, customer_id: 222, company_id: 165, customer_company_id: 160, debit: 800, credit: 0, is_cancelled: 0, amount: 800, sales_invoice_id: None, journal_entry_account_id: None  row: 0x10e70fd80  session: 0x10f5b3460  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:24:26,378 - logic_logger - INFO
....CustomerCompany[160] {Update - Adjusting customer_company: ledger_balance} id: 160, customer_id: 222, company_id: 165, ledger_balance:  [0.00-->] 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding: 0.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70fa10  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,378 - logic_logger - INFO
....CustomerCompany[160] {Formula outstanding} id: 160, customer_id: 222, company_id: 165, ledger_balance:  [0.00-->] 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 800.00, outstanding_ignoring_sales_orders: 0.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70fa10  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,378 - logic_logger - INFO
....CustomerCompany[160] {Formula outstanding_ignoring_sales_orders} id: 160, customer_id: 222, company_id: 165, ledger_balance:  [0.00-->] 800.00, open_sales_order_amount: 0.00, unbilled_delivery_amount: 0.00, outstanding:  [0.00-->] 800.00, outstanding_ignoring_sales_orders:  [0.00-->] 800.00, customer_credit_limit: 0.00, bypass_credit_limit_check: 0  row: 0x10e70fa10  session: 0x10f5b3460  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:24:26,378 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10f5b3460)   										 - 2026-12-15 07:24:26,378 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10f5b3460)   										 - 2026-12-15 07:24:26,379 - logic_logger - INFO

```
</details>

&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/samples/modernization/projects/erpnext_credit_modernized/test/api_logic_server_behave/behave_run.py completed at December 15, 2026 07:24:26  
Behave run time: 2.187 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | December 15, 2026 09:44 |
| Generator | `requirements_traceability_report.py` 2.41 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 41a5610aa4f5) |
| Tests last ran | December 15, 2026 07:24 |
| Project | erpnext_credit_modernized |
| Source commit | d0273b60 (uncommitted changes) |
| Project created | October 29, 2026 18:10:36 |
| Requirement files read | `docs/requirements/credit_check/requirements.md` (sha256 620589c6)<br>`docs/requirements/credit_limit_maintenance/requirements.md` (sha256 75484867)<br>`docs/requirements/erpnext_credit/requirements.md` (sha256 b3f2c531)<br>`docs/requirements/ledger_posting/requirements.md` (sha256 8b66e5af)<br>`docs/requirements/outstanding_amount/requirements.md` (sha256 2e4ffc46) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

