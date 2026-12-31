# Requirements Traceability Report (RTR)

*Unlike most requirements documents, this one is derived from the running system, so it cannot drift from what the system does. That is possible because the logic is rules, not code: declarations you can read, enforced on every update. Each requirement is shown with the rules that implement it and the tests that prove it.*

<blockquote>

**About this system** _(from [readme_standard.md](../../readme_standard.md))_

<div style="float: right; width: 400px; margin: 0 0 0.5em 1.5em;" markdown>

```mermaid
flowchart TD
  D[Department] -->|total_salary within budget, unless a manager| D
  E[Employee: salaried, hourly, commissioned] -->|sum of salary| D
  U[LaborUnion] -->|dues_rate| E
  O[Order] -->|commission_total, order_count| E
```

</div>

**What it is:** a payroll system for Departments and their Employees, who are salaried, hourly or commissioned, and may also be military. Hourly pay is hours times rate, capped per week, with union dues; commissioned pay is base salary plus the sum of the employee's Orders; military employees get a stipend by years of service. A Department's total salary stays within its budget unless a manager makes the change, and each type may carry only its own columns.

**How it's created:** created by `genai-logic create` from the database; see [project_creation_report.md](../../docs/requirements/project_creation_report.md).

<div style="clear: both;"></div>

</blockquote>

&nbsp;


**Project:** demo_emp_types &nbsp;|&nbsp; **Generated:** December 30, 2026 22:04 &nbsp;|&nbsp; **Rules:** 19 &nbsp;|&nbsp; **Test scenarios:** 29 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.45

**Last test run:** December 30, 2026 22:04, took 0.70 s (0m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 3 requirements implemented; all tested; all 29 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 29 passed, 0 failed (December 30, 2026 22:04, 0m ago); took 0.70 s |
| Rules | 19 (17 declarative, 1 Python function, 1 Python event) |
| Rule coverage | 17 of 19 rules ran in tests - not run: `each_class: False`; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **2 to review** 🔴, 8 FYI 🟡: the assumptions the AI made beyond the requirements ([ad-libs.md](ad-libs.md)) |
| Security | enabled (SQL provider); 11 roles, 0 row-level grants |
| Messages and APIs | 0 Kafka topics in, 0 out; 6 HTTP endpoints |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._



&nbsp;

### What flows in and out

```mermaid
flowchart LR
    sys[["demo_emp_types<br/>19 rules, enforced at every commit"]]
    app("Admin App, JSON:API, agents") --> sys
    hin0("PUT /page_help/#lt;table#gt;") --> sys
    hin1("POST /page_suggestions/#lt;table#gt;") --> sys
    hin2("PATCH /page_suggestions/#lt;table#gt;/#lt;int:suggestion_id#gt;") --> sys
    sys -.-> hget0("Page help: /page_help, /page_help/…, /page_suggestions/…")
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
| Requirements | 3 |
| Implemented (at least one file) | 3 of 3 |
| Tested (at least one scenario) | 3 of 3 |
| Implementation not traced to a requirement | `api/api_discovery/page_help.py`, `security/declare_security.py` |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 29 passed, 0 failed; took 0.70 s |
| Scenarios with a logic log | 29 of 29 |
| Rules seen in at least one scenario's log | 17 of 19 - not seen: `each_class: False` (1 not counted: the engine's log does not name `all classes.early_row_event → handle_all()`, so it cannot be matched) |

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

| Requirement | Implemented by | Rules | Tests |
|---|---|---|---|
| Department Budget | [logic/logic_discovery/department_budget.py](../../logic/logic_discovery/department_budget.py) | 2 | ✅ 7 scenarios: 7 passed |
| Employee Pay | [logic/logic_discovery/employee_pay.py](../../logic/logic_discovery/employee_pay.py) | 10 | ✅ 16 scenarios: 16 passed |
| Military Compensation | [logic/logic_discovery/military_compensation.py](../../logic/logic_discovery/military_compensation.py) | 5 | ✅ 6 scenarios: 6 passed |

</details>



&nbsp;

### Rule coverage by tests

**18 of 19 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `Department.total_salary = sum(Employee.salary)` | Department Budget | 29: Salary rolls up to the Department; Changing a salary adjusts the Department; Deleting an Employee reduces the Department; +26 more |
| `Department: total_salary <= budget or Security.current_user_has_role('manager')` | Department Budget | 1: Non-manager cannot exceed the budget |
| `Employee.salary = _salary()` | Employee Pay | 29: Salary rolls up to the Department; Changing a salary adjusts the Department; Deleting an Employee reduces the Department; +26 more |
| `Employee.commission_total = sum(Order.amount)` | Employee Pay | 4: Commissioned salary is base plus commission; Changing an Order amount adjusts commission; Deleting an Order reduces commission; +1 more |
| `Employee.order_count = count(Order)` | Employee Pay | 4: Commissioned salary is base plus commission; Changing an Order amount adjusts commission; Deleting an Order reduces commission; +1 more |
| `Employee.union_dues = (hours_worked or 0) * union.dues_rate if type == 'hourly' and union_id is not None else 0` | Employee Pay | 29: Salary rolls up to the Department; Changing a salary adjusts the Department; Deleting an Employee reduces the Department; +26 more |
| `Employee: type in ('salaried', 'hourly', 'commissioned')` | Employee Pay | 11: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +8 more |
| `Employee: type != 'hourly' or salary <= SysConfig.current().max_hourly_weekly_salary` | Employee Pay | 11: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +8 more |
| `Employee: type == 'hourly' or (hours_worked is None and hourly_rate is None)` | Employee Pay | 11: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +8 more |
| `Employee: type == 'hourly' or union_id is None` | Employee Pay | 11: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +8 more |
| `Employee: type == 'commissioned' or base_salary is None` | Employee Pay | 11: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +8 more |
| `Employee: type == 'commissioned' or order_count == 0` | Employee Pay | 11: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +8 more |
| `Employee.military_stipend = (service_years or 0) * SysConfig.current().military_stipend_per_year if military == 'yes' else 0` | Military Compensation | 29: Salary rolls up to the Department; Changing a salary adjusts the Department; Deleting an Employee reduces the Department; +26 more |
| `Employee.total_compensation = (salary or 0) + (military_stipend or 0)` | Military Compensation | 29: Salary rolls up to the Department; Changing a salary adjusts the Department; Deleting an Employee reduces the Department; +26 more |
| `Employee: military in ('yes', 'no')` | Military Compensation | 11: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +8 more |
| `Employee: military == 'yes' or (branch is None and rank is None and service_years is None)` | Military Compensation | 11: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +8 more |
| `Employee: military != 'yes' or branch in ('Army', 'Navy', 'Air Force', 'Marines', 'Coast Guard')` | Military Compensation | 11: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +8 more |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |
| `each_class: False` | (none) | ⚠ not seen in any scenario's log |

</details>


_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**19 rules implement these requirements** (17 declarative, 1 backed by a Python function, 1 Python event).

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


#### Department Budget

Tests: ✅ 7 scenarios: 7 passed

```
Feature: Department Budget

Departments have a name and a budget.
Department.total_salary = sum of Employee.salary (all types).
Department.total_salary must not exceed Department.budget.
A user with the manager role may exceed the budget; other users may not.

(verbatim excerpt of docs/requirements/project_creation_prompt.md)
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Department.total_salary = sum(Employee.salary)` | sum | declarative |  | [department_budget.py](../../logic/logic_discovery/department_budget.py) |
| `Department: total_salary <= budget or Security.current_user_has_role('manager')` | constraint | declarative | Error: Department {row.name} total salary ({row.total_salary}) exceeds its budget ({row.budget}); only a manager may exceed it | [department_budget.py](../../logic/logic_discovery/department_budget.py) |

<details markdown>
<summary>Logic diagram: department_budget</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: department_budget](department_budget/logic_diagrams/logic_diagram_department_budget.svg)

</td>
<td width="35%">

**Rules**

1. `total_salary = sum(salary)`<br>
2. constraint: `Department`

</td>
</tr></table>

</details>

#### Employee Pay

Tests: ✅ 16 scenarios: 16 passed

```
Feature: Employee Pay

Employees have a name, dept, and salary.
Employees have a type that is one of: 'salaried', 'hourly', or 'commissioned'.

Hourly employees are employees with hours_worked (REAL) and hourly_rate (REAL).
Hourly employees: salary = hours_worked * hourly_rate.
Hourly employees: salary must not exceed 5000 per week.
Hourly employees may be assigned to a Union (optional); only Hourly employees may have a union_id.
Unions have a name and a dues_rate (REAL).
Hourly employees: union_dues = hours_worked * union.dues_rate (0 if no union assigned).

Commissioned employees are employees who can have Orders; only Commissioned employees may have Orders.
Each Order has an amount and a customer name.
Commissioned employees: commission_total = sum of Order.amount.
Commissioned employees: salary = base_salary + commission_total.

(verbatim excerpt of docs/requirements/project_creation_prompt.md)
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Employee.salary = _salary()` | formula | Python function | Derive salary: hourly = hours_worked * hourly_rate; commissioned = base_salary + commission_total; salaried: as entered. | [employee_pay.py](../../logic/logic_discovery/employee_pay.py) |
| `Employee.commission_total = sum(Order.amount)` | sum | declarative |  | [employee_pay.py](../../logic/logic_discovery/employee_pay.py) |
| `Employee.order_count = count(Order)` | count | declarative |  | [employee_pay.py](../../logic/logic_discovery/employee_pay.py) |
| `Employee.union_dues = (hours_worked or 0) * union.dues_rate if type == 'hourly' and union_id is not None else 0` | formula | declarative |  | [employee_pay.py](../../logic/logic_discovery/employee_pay.py) |
| `Employee: type in ('salaried', 'hourly', 'commissioned')` | constraint | declarative | Error: Employee type must be salaried, hourly or commissioned, not {row.type} | [employee_pay.py](../../logic/logic_discovery/employee_pay.py) |
| `Employee: type != 'hourly' or salary <= SysConfig.current().max_hourly_weekly_salary` | constraint | declarative | Error: Hourly salary ({row.salary}) exceeds the weekly maximum | [employee_pay.py](../../logic/logic_discovery/employee_pay.py) |
| `Employee: type == 'hourly' or (hours_worked is None and hourly_rate is None)` | constraint | declarative | Error: Only hourly employees have hours worked and an hourly rate | [employee_pay.py](../../logic/logic_discovery/employee_pay.py) |
| `Employee: type == 'hourly' or union_id is None` | constraint | declarative | Error: Only hourly employees may have a union | [employee_pay.py](../../logic/logic_discovery/employee_pay.py) |
| `Employee: type == 'commissioned' or base_salary is None` | constraint | declarative | Error: Only commissioned employees have a base salary | [employee_pay.py](../../logic/logic_discovery/employee_pay.py) |
| `Employee: type == 'commissioned' or order_count == 0` | constraint | declarative | Error: Only commissioned employees may have Orders | [employee_pay.py](../../logic/logic_discovery/employee_pay.py) |

<details markdown>
<summary>Logic diagram: employee_pay</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: employee_pay](employee_pay/logic_diagrams/logic_diagram_employee_pay.svg)

</td>
<td width="35%">

**Rules**

1. `union_dues = (hours_worked or 0) * union.dues_rate if type == 'hourly' and union_id is not None else 0`<br>
2. `salary = _salary(row)` — Derive salary: hourly = hours_worked * hourly_rate; commissioned = base_salary + commission_total; salaried: as entered.<br>
3. `commission_total = sum(amount)`<br>
4. `order_count = count(Order)`<br>
5. constraint: `Employee`

</td>
</tr></table>

</details>

#### Military Compensation

Tests: ✅ 6 scenarios: 6 passed

```
Feature: Military Compensation

Employees may also have a military classification, independent of employment type.
Military employees have a branch (TEXT: 'Army', 'Navy', 'Air Force', 'Marines', 'Coast Guard'),
a rank (TEXT), and service_years (INTEGER).
Military employees receive a military_stipend (REAL) = service_years * 100.
Total compensation for military employees = salary + military_stipend.
Total compensation for non-military employees = salary.

(verbatim excerpt of docs/requirements/project_creation_prompt.md)
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Employee.military_stipend = (service_years or 0) * SysConfig.current().military_stipend_per_year if military == 'yes' else 0` | formula | declarative |  | [military_compensation.py](../../logic/logic_discovery/military_compensation.py) |
| `Employee.total_compensation = (salary or 0) + (military_stipend or 0)` | formula | declarative |  | [military_compensation.py](../../logic/logic_discovery/military_compensation.py) |
| `Employee: military in ('yes', 'no')` | constraint | declarative | Error: Military must be yes or no, not {row.military} | [military_compensation.py](../../logic/logic_discovery/military_compensation.py) |
| `Employee: military == 'yes' or (branch is None and rank is None and service_years is None)` | constraint | declarative | Error: Only military employees have a branch, rank and service years | [military_compensation.py](../../logic/logic_discovery/military_compensation.py) |
| `Employee: military != 'yes' or branch in ('Army', 'Navy', 'Air Force', 'Marines', 'Coast Guard')` | constraint | declarative | Error: Branch must be Army, Navy, Air Force, Marines or Coast Guard, not {row.branch} | [military_compensation.py](../../logic/logic_discovery/military_compensation.py) |

<details markdown>
<summary>Logic diagram: military_compensation</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: military_compensation](military_compensation/logic_diagrams/logic_diagram_military_compensation.svg)

</td>
<td width="35%">

**Rules**

1. `military_stipend = (service_years or 0) * models.SysConfig.current().military_stipend_per_year if military == 'yes' else 0`<br>
2. `total_compensation = (salary or 0) + (military_stipend or 0)`<br>
3. constraint: `Employee`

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
<summary>Show the 7 derived columns and their rules</summary>

| Table | Column | Rule | Definition |
|---|---|---|---|
| Department | total_salary | sum | `Department.total_salary = sum(Employee.salary)` |
| Employee | salary | formula | `Employee.salary = _salary()` |
| Employee | commission_total | sum | `Employee.commission_total = sum(Order.amount)` |
| Employee | order_count | count | `Employee.order_count = count(Order)` |
| Employee | union_dues | formula | `Employee.union_dues = (hours_worked or 0) * union.dues_rate if type == 'hourly' and union_id is not None else 0` |
| Employee | military_stipend | formula | `Employee.military_stipend = (service_years or 0) * SysConfig.current().military_stipend_per_year if military == 'yes' else 0` |
| Employee | total_compensation | formula | `Employee.total_compensation = (salary or 0) + (military_stipend or 0)` |

</details>



&nbsp;

### Ontology and Lineage

The ontology describes this system's data for other tools, in the W3C standards OWL and SHACL: the classes, their subtypes and properties, every rule, and column-level lineage (which columns each value is computed from). It is generated from the models, rules and requirements, so it cannot drift from them. It describes; the rules engine enforces.


Open [demo_emp_types.html](../ontology/demo_emp_types.html) for the readable page. Files: [demo_emp_types.shapes.ttl](../ontology/demo_emp_types.shapes.ttl), [demo_emp_types.ttl](../ontology/demo_emp_types.ttl), [genai-logic.ttl](../ontology/genai-logic.ttl), [lineage.csv](../ontology/lineage.csv), [lineage.json](../ontology/lineage.json), [readme.md](../ontology/readme.md).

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
| sales | ✅ | ✅ | ✅ | ✅ |


&nbsp;

### Row-level grants (Grant)

None declared (`Grant`).


&nbsp;
&nbsp;

## Messages and APIs

How data enters and leaves beyond the standard API: Kafka topics in and out, custom HTTP endpoints — and whether any test touches each one.

| Direction | Channel | Name | Tests mention it | Handler | Tables created | Message shape | Requirement |
|---|---|---|---|---|---|---|---|
| ➡ in | HTTP | `GET /page_help` | ⚠ no test mentions it | `all_page_help()` - which pages have help. The app asks once, at the start, so it knows where to show the panel before it draws a page |  |  |  |
| ➡ in | HTTP | `GET /page_help/<table>` | ⚠ no test mentions it | `page_help()` - a table's help text, and what this user may do |  |  |  |
| ➡ in | HTTP | `PUT /page_help/<table>` | ⚠ no test mentions it | `save_page_help()` - {"page": "list", "text": "Markdown", "version": as read} |  |  |  |
| ➡ in | HTTP | `GET /page_suggestions/<table>` | ⚠ no test mentions it | `page_suggestions()` - (no docstring) |  |  |  |
| ➡ in | HTTP | `POST /page_suggestions/<table>` | ⚠ no test mentions it | `add_page_suggestion()` - {"page": "record", "suggestion": "Markdown"} |  |  |  |
| ➡ in | HTTP | `PATCH /page_suggestions/<table>/<int:suggestion_id>` | ⚠ no test mentions it | `decide_page_suggestion()` - {"status": "Accepted", "response": "Markdown", "version": as read} |  |  |  |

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

**✅ 29 scenarios: 29 passed, 0 failed; took 0.70 s** (from the last run, `logs/behave.log`).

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
- Department Budget
- Employee Pay
- Military Compensation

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
<summary>Show the 29 scenarios, each with the rules it ran and its logic log</summary>


&nbsp;
&nbsp;

### Feature: Department Budget  

&nbsp;
&nbsp;

#### Scenario: Salary rolls up to the Department ✅ (0.03 s)
&emsp;  Scenario: Salary rolls up to the Department  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a salaried Employee is added with salary=3000  
&emsp;&emsp;    And a salaried Employee is added with salary=4000  
&emsp;&emsp;    Then the Department total salary is 7000  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Salary rolls up to the Department
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Salary rolls up to the Department (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109dc1ba0, at=21:59:58.072, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,072 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798070627000-2, dept_id: 3, type: salaried, salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798070627000-2, dept_id: 3, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798070627000-2, dept_id: 3, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798070627000-2, dept_id: 3, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+8 not shown)
....Department[3] {Update - Adjusting dept: total_salary} id: 3, name: Dept 1798696798064875000-1, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109bad240  session: 0x109dc1ba0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,073 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109dc1ba0, at=21:59:58.073, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,073 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109dc1ba0, at=21:59:58.074, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,074 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109dc1810, at=21:59:58.079, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,079 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798077636000-3, dept_id: 3, type: salaried, salary: 4000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798077636000-3, dept_id: 3, type: salaried, salary: 4000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798077636000-3, dept_id: 3, type: salaried, salary: 4000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798077636000-3, dept_id: 3, type: salaried, salary: 4000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 4000  (+8 not shown)
....Department[3] {Update - Adjusting dept: total_salary} id: 3, name: Dept 1798696798064875000-1, budget: 100000.00, total_salary:  [3000.00-->] 7000.00  row: 0x109cb7a10  session: 0x109dc1810  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,080 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109dc1810, at=21:59:58.080, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,080 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109dc1810, at=21:59:58.081, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,081 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing a salary adjusts the Department ✅ (0.02 s)
&emsp;  Scenario: Changing a salary adjusts the Department  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a salaried Employee is added with salary=3000  
&emsp;&emsp;    When the Employee is changed with salary=5000  
&emsp;&emsp;    Then the Department total salary is 5000  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing a salary adjusts the Department
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Changing a salary adjusts the Department (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109de9040, at=21:59:58.094, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,094 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798093472000-5, dept_id: 4, type: salaried, salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798093472000-5, dept_id: 4, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798093472000-5, dept_id: 4, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798093472000-5, dept_id: 4, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+8 not shown)
....Department[4] {Update - Adjusting dept: total_salary} id: 4, name: Dept 1798696798090052000-4, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109bafe70  session: 0x109de9040  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,095 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de9040, at=21:59:58.096, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,096 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de9040, at=21:59:58.096, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,096 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109de97b0, at=21:59:58.100, user=u2, request=PATCH /api/Employee/7/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,100 - logic_logger - INFO
..Employee[7] {Update - client} salary:  [3000.00-->] 5000  (+17 not shown)
..Employee[7] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [3000.00-->] 5000  (+17 not shown)
..Employee[7] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [3000.00-->] 5000  (+17 not shown)
..Employee[7] {Formula total_compensation} salary:  [3000.00-->] 5000, total_compensation:  [3000.00-->] 5000  (+16 not shown)
....Department[4] {Update - Adjusting dept: total_salary} id: 4, name: Dept 1798696798090052000-4, budget: 100000.00, total_salary:  [3000.00-->] 5000.00  row: 0x109e5c600  session: 0x109de97b0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,101 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de97b0, at=21:59:58.102, user=u2, request=PATCH /api/Employee/7/)   										 - 2026-12-30 21:59:58,102 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de97b0, at=21:59:58.103, user=u2, request=PATCH /api/Employee/7/)   										 - 2026-12-30 21:59:58,103 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting an Employee reduces the Department ✅ (0.02 s)
&emsp;  Scenario: Deleting an Employee reduces the Department  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a salaried Employee is added with salary=3000  
&emsp;&emsp;    And a salaried Employee is added with salary=4000  
&emsp;&emsp;    When the first Employee is deleted  
&emsp;&emsp;    Then the Department total salary is 4000  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting an Employee reduces the Department
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Deleting an Employee reduces the Department (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109de97b0, at=21:59:58.115, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,115 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798114100000-7, dept_id: 5, type: salaried, salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798114100000-7, dept_id: 5, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798114100000-7, dept_id: 5, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798114100000-7, dept_id: 5, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+8 not shown)
....Department[5] {Update - Adjusting dept: total_salary} id: 5, name: Dept 1798696798110653000-6, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109e5fa80  session: 0x109de97b0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,116 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de97b0, at=21:59:58.116, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,116 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de97b0, at=21:59:58.117, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,117 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109de9040, at=21:59:58.120, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,120 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798119302000-8, dept_id: 5, type: salaried, salary: 4000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798119302000-8, dept_id: 5, type: salaried, salary: 4000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798119302000-8, dept_id: 5, type: salaried, salary: 4000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798119302000-8, dept_id: 5, type: salaried, salary: 4000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 4000  (+8 not shown)
....Department[5] {Update - Adjusting dept: total_salary} id: 5, name: Dept 1798696798110653000-6, budget: 100000.00, total_salary:  [3000.00-->] 7000.00  row: 0x109e5edd0  session: 0x109de9040  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,121 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de9040, at=21:59:58.122, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,122 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de9040, at=21:59:58.122, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,122 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109de8e20, at=21:59:58.126, user=u2, request=DELETE /api/Employee/8/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,126 - logic_logger - INFO
..Employee[8] {Delete - client}   (+18 not shown)
....Department[5] {Update - Adjusting dept: total_salary} id: 5, name: Dept 1798696798110653000-6, budget: 100000.00, total_salary:  [7000.00-->] 4000.00  row: 0x109e5d0f0  session: 0x109de8e20  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,126 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de8e20, at=21:59:58.127, user=u2, request=DELETE /api/Employee/8/)   										 - 2026-12-30 21:59:58,127 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de8e20, at=21:59:58.128, user=u2, request=DELETE /api/Employee/8/)   										 - 2026-12-30 21:59:58,128 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an Employee adjusts both Departments ✅ (0.03 s)
&emsp;  Scenario: Moving an Employee adjusts both Departments  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a salaried Employee is added with salary=3000  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When the Employee is moved to the second Department  
&emsp;&emsp;    Then Department 1 total salary is 0  
&emsp;&emsp;    And Department 2 total salary is 3000  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an Employee adjusts both Departments
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Moving an Employee adjusts both Departments (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109de9ae0, at=21:59:58.138, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,138 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798137571000-10, dept_id: 6, type: salaried, salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798137571000-10, dept_id: 6, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798137571000-10, dept_id: 6, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798137571000-10, dept_id: 6, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+8 not shown)
....Department[6] {Update - Adjusting dept: total_salary} id: 6, name: Dept 1798696798134378000-9, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109e5c050  session: 0x109de9ae0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,139 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de9ae0, at=21:59:58.140, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,140 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de9ae0, at=21:59:58.140, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,140 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109de9e10, at=21:59:58.147, user=u2, request=PATCH /api/Employee/10/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,147 - logic_logger - INFO
..Employee[10] {Update - client} dept_id:  [6-->] 7  (+17 not shown)
..Employee[10] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'type', 'base_salary', 'commission_total', 'salary']]} dept_id:  [6-->] 7  (+17 not shown)
..Employee[10] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} dept_id:  [6-->] 7  (+17 not shown)
..Employee[10] {Prune Formula: military_stipend [['service_years', 'military']]} dept_id:  [6-->] 7  (+17 not shown)
..Employee[10] {Prune Formula: total_compensation [['salary', 'military_stipend']]} dept_id:  [6-->] 7  (+17 not shown)
....Department[7] {Update - Adjusting dept: total_salary, total_salary} id: 7, name: Dept 1798696798142671000-11, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109dcb380  session: 0x109de9e10  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,148 - logic_logger - INFO
....Department[6] {Update - Adjusting Old dept} id: 6, name: Dept 1798696798134378000-9, budget: 100000.00, total_salary:  [3000.00-->] 0.00  row: 0x109dcb310  session: 0x109de9e10  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,148 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de9e10, at=21:59:58.149, user=u2, request=PATCH /api/Employee/10/)   										 - 2026-12-30 21:59:58,149 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de9e10, at=21:59:58.149, user=u2, request=PATCH /api/Employee/10/)   										 - 2026-12-30 21:59:58,149 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Total salary at the budget is accepted ✅ (0.01 s)
&emsp;  Scenario: Total salary at the budget is accepted  
&emsp;&emsp;    Given logged in as s1  
&emsp;&emsp;    And a Department with budget 5000  
&emsp;&emsp;    When a salaried Employee is added with salary=5000  
&emsp;&emsp;    Then it is accepted  
&emsp;&emsp;    And the Department total salary is 5000  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Total salary at the budget is accepted
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Total salary at the budget is accepted (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109de9ae0, at=21:59:58.164, user=s1, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,164 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798163397000-13, dept_id: 8, type: salaried, salary: 5000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798163397000-13, dept_id: 8, type: salaried, salary: 5000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798163397000-13, dept_id: 8, type: salaried, salary: 5000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798163397000-13, dept_id: 8, type: salaried, salary: 5000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 5000  (+8 not shown)
....Department[8] {Update - Adjusting dept: total_salary} id: 8, name: Dept 1798696798159588000-12, budget: 5000.00, total_salary:  [0.00-->] 5000.00  row: 0x109e5fee0  session: 0x109de9ae0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,165 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de9ae0, at=21:59:58.166, user=s1, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,166 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de9ae0, at=21:59:58.166, user=s1, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,166 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Non-manager cannot exceed the budget ✅ (0.01 s)
&emsp;  Scenario: Non-manager cannot exceed the budget  
&emsp;&emsp;    Given logged in as s1  
&emsp;&emsp;    And a Department with budget 5000  
&emsp;&emsp;    When a salaried Employee is added with salary=6000  
&emsp;&emsp;    Then it is rejected with "exceeds its budget"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Non-manager cannot exceed the budget
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
    2. Constraint Department.budget_check  
  Employee  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    6. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Non-manager cannot exceed the budget (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109de97b0, at=21:59:58.179, user=s1, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,179 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798178351000-15, dept_id: 9, type: salaried, salary: 6000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798178351000-15, dept_id: 9, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798178351000-15, dept_id: 9, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798178351000-15, dept_id: 9, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 6000  (+8 not shown)
....Department[9] {Update - Adjusting dept: total_salary} id: 9, name: Dept 1798696798174732000-14, budget: 5000.00, total_salary:  [0.00-->] 6000.00  row: 0x109e5f620  session: 0x109de97b0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,180 - logic_logger - INFO
....Department[9] {Constraint Failure (Department.budget_check): Department Dept 1798696798174732000-14 total salary (6000.00) exceeds its budget (5000.00); only a manager may exceed it} id: 9, name: Dept 1798696798174732000-14, budget: 5000.00, total_salary:  [0.00-->] 6000.00  row: 0x109e5f620  session: 0x109de97b0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,180 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Manager may exceed the budget ✅ (0.01 s)
&emsp;  Scenario: Manager may exceed the budget  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 5000  
&emsp;&emsp;    When a salaried Employee is added with salary=6000  
&emsp;&emsp;    Then it is accepted  
&emsp;&emsp;    And the Department total salary is 6000  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Manager may exceed the budget
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Manager may exceed the budget (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109dea470, at=21:59:58.191, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,191 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798190027000-17, dept_id: 10, type: salaried, salary: 6000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798190027000-17, dept_id: 10, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798190027000-17, dept_id: 10, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798190027000-17, dept_id: 10, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 6000  (+8 not shown)
....Department[10] {Update - Adjusting dept: total_salary} id: 10, name: Dept 1798696798186444000-16, budget: 5000.00, total_salary:  [0.00-->] 6000.00  row: 0x109e5e510  session: 0x109dea470  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,191 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109dea470, at=21:59:58.192, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,192 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109dea470, at=21:59:58.192, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,192 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Employee Pay  

&nbsp;
&nbsp;

#### Scenario: Hourly salary is hours times rate ✅ (0.02 s)
&emsp;  Scenario: Hourly salary is hours times rate  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a hourly Employee is added with hours_worked=40,hourly_rate=50  
&emsp;&emsp;    Then the Employee salary is 2000  
&emsp;&emsp;    And the Employee union_dues is 0  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hourly salary is hours times rate
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Hourly salary is hours times rate (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109de9d00, at=21:59:58.204, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,204 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798203635000-19, dept_id: 11, type: hourly, hours_worked: 40.0, hourly_rate: 50.0  (+13 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798203635000-19, dept_id: 11, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798203635000-19, dept_id: 11, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula salary} name: Emp 1798696798203635000-19, dept_id: 11, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798203635000-19, dept_id: 11, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+6 not shown)
....Department[11] {Update - Adjusting dept: total_salary} id: 11, name: Dept 1798696798200299000-18, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x109e5f540  session: 0x109de9d00  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,205 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de9d00, at=21:59:58.206, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,206 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de9d00, at=21:59:58.206, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,206 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Hourly union dues are hours times dues rate ✅ (0.02 s)
&emsp;  Scenario: Hourly union dues are hours times dues rate  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a Union with dues rate 1.5  
&emsp;&emsp;    When a hourly Employee is added with hours_worked=40,hourly_rate=50,union_id=union  
&emsp;&emsp;    Then the Employee union_dues is 60  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hourly union dues are hours times dues rate
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Hourly union dues are hours times dues rate (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109de99d0, at=21:59:58.224, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,224 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798222619000-22, dept_id: 12, type: hourly, hours_worked: 40.0, hourly_rate: 50.0, union_id: 2  (+12 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798222619000-22, dept_id: 12, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 2, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798222619000-22, dept_id: 12, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 2, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula salary} name: Emp 1798696798222619000-22, dept_id: 12, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 2, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula union_dues} name: Emp 1798696798222619000-22, dept_id: 12, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 2, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798222619000-22, dept_id: 12, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 2, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+5 not shown)
....Department[12] {Update - Adjusting dept: total_salary} id: 12, name: Dept 1798696798215811000-20, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x109e88210  session: 0x109de99d0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,225 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de99d0, at=21:59:58.226, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,226 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de99d0, at=21:59:58.226, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,226 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing hours re-derives salary ✅ (0.03 s)
&emsp;  Scenario: Changing hours re-derives salary  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a Union with dues rate 1.5  
&emsp;&emsp;    And a hourly Employee is added with hours_worked=40,hourly_rate=50,union_id=union  
&emsp;&emsp;    When the Employee is changed with hours_worked=45  
&emsp;&emsp;    Then the Employee salary is 2250  
&emsp;&emsp;    And the Employee union_dues is 67.5  
&emsp;&emsp;    And the Department total salary is 2250  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing hours re-derives salary
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Changing hours re-derives salary (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109de8c00, at=21:59:58.241, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,241 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798240317000-25, dept_id: 13, type: hourly, hours_worked: 40.0, hourly_rate: 50.0, union_id: 3  (+12 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798240317000-25, dept_id: 13, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 3, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798240317000-25, dept_id: 13, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 3, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula salary} name: Emp 1798696798240317000-25, dept_id: 13, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 3, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula union_dues} name: Emp 1798696798240317000-25, dept_id: 13, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 3, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798240317000-25, dept_id: 13, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 3, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+5 not shown)
....Department[13] {Update - Adjusting dept: total_salary} id: 13, name: Dept 1798696798234233000-23, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x109e5c600  session: 0x109de8c00  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,242 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de8c00, at=21:59:58.243, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,243 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de8c00, at=21:59:58.243, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,243 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109dea690, at=21:59:58.247, user=u2, request=PATCH /api/Employee/15/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,247 - logic_logger - INFO
..Employee[15] {Update - client} hours_worked:  [40.0-->] 45.0  (+17 not shown)
..Employee[15] {Formula salary} salary:  [2000.00-->] 2250.00, hours_worked:  [40.0-->] 45.0  (+16 not shown)
..Employee[15] {Formula union_dues} salary:  [2000.00-->] 2250.00, hours_worked:  [40.0-->] 45.0, union_dues:  [60.00-->] 67.5  (+15 not shown)
..Employee[15] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [2000.00-->] 2250.00, hours_worked:  [40.0-->] 45.0, union_dues:  [60.00-->] 67.5  (+15 not shown)
..Employee[15] {Formula total_compensation} salary:  [2000.00-->] 2250.00, hours_worked:  [40.0-->] 45.0, union_dues:  [60.00-->] 67.5, total_compensation:  [2000.00-->] 2250.00  (+14 not shown)
....Department[13] {Update - Adjusting dept: total_salary} id: 13, name: Dept 1798696798234233000-23, budget: 100000.00, total_salary:  [2000.00-->] 2250.00  row: 0x109f83ee0  session: 0x109dea690  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,248 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109dea690, at=21:59:58.249, user=u2, request=PATCH /api/Employee/15/)   										 - 2026-12-30 21:59:58,249 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109dea690, at=21:59:58.249, user=u2, request=PATCH /api/Employee/15/)   										 - 2026-12-30 21:59:58,249 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Hourly salary at the cap is accepted ✅ (0.01 s)
&emsp;  Scenario: Hourly salary at the cap is accepted  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a hourly Employee is added with hours_worked=50,hourly_rate=100  
&emsp;&emsp;    Then it is accepted  
&emsp;&emsp;    And the Employee salary is 5000  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hourly salary at the cap is accepted
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Hourly salary at the cap is accepted (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109de8e20, at=21:59:58.265, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,265 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798264563000-27, dept_id: 14, type: hourly, hours_worked: 50.0, hourly_rate: 100.0  (+13 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798264563000-27, dept_id: 14, type: hourly, salary: 0, hours_worked: 50.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798264563000-27, dept_id: 14, type: hourly, salary: 0, hours_worked: 50.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula salary} name: Emp 1798696798264563000-27, dept_id: 14, type: hourly, salary: 5000.00, hours_worked: 50.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798264563000-27, dept_id: 14, type: hourly, salary: 5000.00, hours_worked: 50.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 5000.00  (+6 not shown)
....Department[14] {Update - Adjusting dept: total_salary} id: 14, name: Dept 1798696798261370000-26, budget: 100000.00, total_salary:  [0.00-->] 5000.00  row: 0x109e5d320  session: 0x109de8e20  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,266 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de8e20, at=21:59:58.267, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,267 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de8e20, at=21:59:58.267, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,267 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Hourly salary over the cap is rejected ✅ (0.01 s)
&emsp;  Scenario: Hourly salary over the cap is rejected  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a hourly Employee is added with hours_worked=60,hourly_rate=100  
&emsp;&emsp;    Then it is rejected with "exceeds the weekly maximum"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hourly salary over the cap is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Constraint Employee.hourly_salary_cap  
```
**Logic Log** in Scenario: Hourly salary over the cap is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109dea470, at=21:59:58.279, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,279 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798277747000-29, dept_id: 15, type: hourly, hours_worked: 60.0, hourly_rate: 100.0  (+13 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798277747000-29, dept_id: 15, type: hourly, salary: 0, hours_worked: 60.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798277747000-29, dept_id: 15, type: hourly, salary: 0, hours_worked: 60.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula salary} name: Emp 1798696798277747000-29, dept_id: 15, type: hourly, salary: 6000.00, hours_worked: 60.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798277747000-29, dept_id: 15, type: hourly, salary: 6000.00, hours_worked: 60.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 6000.00  (+6 not shown)
....Department[15] {Update - Adjusting dept: total_salary} id: 15, name: Dept 1798696798274591000-28, budget: 100000.00, total_salary:  [0.00-->] 6000.00  row: 0x109fb4ad0  session: 0x109dea470  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,279 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.hourly_salary_cap): Hourly salary (6000.00) exceeds the weekly maximum} name: Emp 1798696798277747000-29, dept_id: 15, type: hourly, salary: 6000.00, hours_worked: 60.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 6000.00  (+6 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Raising hours over the cap is rejected ✅ (0.02 s)
&emsp;  Scenario: Raising hours over the cap is rejected  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a hourly Employee is added with hours_worked=40,hourly_rate=100  
&emsp;&emsp;    When the Employee is changed with hours_worked=60  
&emsp;&emsp;    Then it is rejected with "exceeds the weekly maximum"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Raising hours over the cap is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Constraint Employee.hourly_salary_cap  
```
**Logic Log** in Scenario: Raising hours over the cap is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109dea140, at=21:59:58.289, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,289 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798288503000-31, dept_id: 16, type: hourly, hours_worked: 40.0, hourly_rate: 100.0  (+13 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798288503000-31, dept_id: 16, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798288503000-31, dept_id: 16, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula salary} name: Emp 1798696798288503000-31, dept_id: 16, type: hourly, salary: 4000.00, hours_worked: 40.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798288503000-31, dept_id: 16, type: hourly, salary: 4000.00, hours_worked: 40.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 4000.00  (+6 not shown)
....Department[16] {Update - Adjusting dept: total_salary} id: 16, name: Dept 1798696798284739000-30, budget: 100000.00, total_salary:  [0.00-->] 4000.00  row: 0x109e5e890  session: 0x109dea140  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,290 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109dea140, at=21:59:58.291, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,291 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109dea140, at=21:59:58.291, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,291 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109de9590, at=21:59:58.295, user=u2, request=PATCH /api/Employee/17/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,295 - logic_logger - INFO
..Employee[17] {Update - client} hours_worked:  [40.0-->] 60.0  (+17 not shown)
..Employee[17] {Formula salary} salary:  [4000.00-->] 6000.00, hours_worked:  [40.0-->] 60.0  (+16 not shown)
..Employee[17] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [4000.00-->] 6000.00, hours_worked:  [40.0-->] 60.0  (+16 not shown)
..Employee[17] {Formula total_compensation} salary:  [4000.00-->] 6000.00, hours_worked:  [40.0-->] 60.0, total_compensation:  [4000.00-->] 6000.00  (+15 not shown)
....Department[16] {Update - Adjusting dept: total_salary} id: 16, name: Dept 1798696798284739000-30, budget: 100000.00, total_salary:  [4000.00-->] 6000.00  row: 0x109e5c670  session: 0x109de9590  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,296 - logic_logger - INFO
..Employee[17] {Constraint Failure (Employee.hourly_salary_cap): Hourly salary (6000.00) exceeds the weekly maximum} salary:  [4000.00-->] 6000.00, hours_worked:  [40.0-->] 60.0, total_compensation:  [4000.00-->] 6000.00  (+15 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Commissioned salary is base plus commission ✅ (0.03 s)
&emsp;  Scenario: Commissioned salary is base plus commission  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a commissioned Employee is added with base_salary=3000  
&emsp;&emsp;    When an Order of 1200 is added for the Employee  
&emsp;&emsp;    And an Order of 800 is added for the Employee  
&emsp;&emsp;    Then the Employee commission_total is 2000  
&emsp;&emsp;    And the Employee order_count is 2  
&emsp;&emsp;    And the Employee salary is 5000  
&emsp;&emsp;    And the Department total salary is 5000  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Commissioned salary is base plus commission
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
```
**Logic Log** in Scenario: Commissioned salary is base plus commission (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109de88d0, at=21:59:58.306, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,306 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798305105000-33, dept_id: 17, type: commissioned, base_salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798305105000-33, dept_id: 17, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798305105000-33, dept_id: 17, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula salary} name: Emp 1798696798305105000-33, dept_id: 17, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798305105000-33, dept_id: 17, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[17] {Update - Adjusting dept: total_salary} id: 17, name: Dept 1798696798301694000-32, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109e5c600  session: 0x109de88d0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,307 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de88d0, at=21:59:58.307, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,307 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de88d0, at=21:59:58.308, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,308 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109dea250, at=21:59:58.311, user=u2, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,311 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 18, customer_name: Customer 1798696798310423000-34, amount: 1200  row: 0x109e5f8c0  session: 0x109dea250  ins_upd_dlt: ins, initial: ins - 2026-12-30 21:59:58,311 - logic_logger - INFO
....Employee[18] {Update - Adjusting employee: commission_total, order_count} commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[18] {Formula salary} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[18] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[18] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[18] {Formula total_compensation} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1, total_compensation:  [3000.00-->] 4200.00  (+14 not shown)
......Department[17] {Update - Adjusting dept: total_salary} id: 17, name: Dept 1798696798301694000-32, budget: 100000.00, total_salary:  [3000.00-->] 4200.00  row: 0x109e5f150  session: 0x109dea250  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,312 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109dea250, at=21:59:58.313, user=u2, request=POST /api/Order/)   										 - 2026-12-30 21:59:58,313 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109dea250, at=21:59:58.314, user=u2, request=POST /api/Order/)   										 - 2026-12-30 21:59:58,314 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109de8c00, at=21:59:58.317, user=u2, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,317 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 18, customer_name: Customer 1798696798316329000-35, amount: 800  row: 0x109cb6510  session: 0x109de8c00  ins_upd_dlt: ins, initial: ins - 2026-12-30 21:59:58,317 - logic_logger - INFO
....Employee[18] {Update - Adjusting employee: commission_total, order_count} commission_total:  [1200.00-->] 2000.00, order_count:  [1-->] 2  (+16 not shown)
....Employee[18] {Formula salary} salary:  [4200.00-->] 5000.00, commission_total:  [1200.00-->] 2000.00, order_count:  [1-->] 2  (+15 not shown)
....Employee[18] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [4200.00-->] 5000.00, commission_total:  [1200.00-->] 2000.00, order_count:  [1-->] 2  (+15 not shown)
....Employee[18] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [4200.00-->] 5000.00, commission_total:  [1200.00-->] 2000.00, order_count:  [1-->] 2  (+15 not shown)
....Employee[18] {Formula total_compensation} salary:  [4200.00-->] 5000.00, commission_total:  [1200.00-->] 2000.00, order_count:  [1-->] 2, total_compensation:  [4200.00-->] 5000.00  (+14 not shown)
......Department[17] {Update - Adjusting dept: total_salary} id: 17, name: Dept 1798696798301694000-32, budget: 100000.00, total_salary:  [4200.00-->] 5000.00  row: 0x109e5f380  session: 0x109de8c00  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,318 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de8c00, at=21:59:58.319, user=u2, request=POST /api/Order/)   										 - 2026-12-30 21:59:58,319 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de8c00, at=21:59:58.319, user=u2, request=POST /api/Order/)   										 - 2026-12-30 21:59:58,319 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing an Order amount adjusts commission ✅ (0.03 s)
&emsp;  Scenario: Changing an Order amount adjusts commission  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a commissioned Employee is added with base_salary=3000  
&emsp;&emsp;    And an Order of 1200 is added for the Employee  
&emsp;&emsp;    When the Order amount is changed to 1500  
&emsp;&emsp;    Then the Employee commission_total is 1500  
&emsp;&emsp;    And the Employee salary is 4500  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing an Order amount adjusts commission
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
```
**Logic Log** in Scenario: Changing an Order amount adjusts commission (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109dea470, at=21:59:58.337, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,337 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798336027000-37, dept_id: 18, type: commissioned, base_salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798336027000-37, dept_id: 18, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798336027000-37, dept_id: 18, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula salary} name: Emp 1798696798336027000-37, dept_id: 18, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798336027000-37, dept_id: 18, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[18] {Update - Adjusting dept: total_salary} id: 18, name: Dept 1798696798332857000-36, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109e5e120  session: 0x109dea470  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,338 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109dea470, at=21:59:58.338, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,338 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109dea470, at=21:59:58.339, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,339 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109dea8b0, at=21:59:58.343, user=u2, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,343 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 19, customer_name: Customer 1798696798341638000-38, amount: 1200  row: 0x109e5de10  session: 0x109dea8b0  ins_upd_dlt: ins, initial: ins - 2026-12-30 21:59:58,343 - logic_logger - INFO
....Employee[19] {Update - Adjusting employee: commission_total, order_count} commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[19] {Formula salary} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[19] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[19] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[19] {Formula total_compensation} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1, total_compensation:  [3000.00-->] 4200.00  (+14 not shown)
......Department[18] {Update - Adjusting dept: total_salary} id: 18, name: Dept 1798696798332857000-36, budget: 100000.00, total_salary:  [3000.00-->] 4200.00  row: 0x109f83a10  session: 0x109dea8b0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,344 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109dea8b0, at=21:59:58.344, user=u2, request=POST /api/Order/)   										 - 2026-12-30 21:59:58,344 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109dea8b0, at=21:59:58.345, user=u2, request=POST /api/Order/)   										 - 2026-12-30 21:59:58,345 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109dea140, at=21:59:58.348, user=u2, request=PATCH /api/Order/5/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,348 - logic_logger - INFO
..Order[5] {Update - client} id: 5, employee_id: 19, customer_name: Customer 1798696798341638000-38, amount:  [1200.00-->] 1500  row: 0x109e5f620  session: 0x109dea140  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,348 - logic_logger - INFO
....Employee[19] {Update - Adjusting employee: commission_total} commission_total:  [1200.00-->] 1500.00  (+17 not shown)
....Employee[19] {Formula salary} salary:  [4200.00-->] 4500.00, commission_total:  [1200.00-->] 1500.00  (+16 not shown)
....Employee[19] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [4200.00-->] 4500.00, commission_total:  [1200.00-->] 1500.00  (+16 not shown)
....Employee[19] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [4200.00-->] 4500.00, commission_total:  [1200.00-->] 1500.00  (+16 not shown)
....Employee[19] {Formula total_compensation} salary:  [4200.00-->] 4500.00, commission_total:  [1200.00-->] 1500.00, total_compensation:  [4200.00-->] 4500.00  (+15 not shown)
......Department[18] {Update - Adjusting dept: total_salary} id: 18, name: Dept 1798696798332857000-36, budget: 100000.00, total_salary:  [4200.00-->] 4500.00  row: 0x109e5c1a0  session: 0x109dea140  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,349 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109dea140, at=21:59:58.350, user=u2, request=PATCH /api/Order/5/)   										 - 2026-12-30 21:59:58,350 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109dea140, at=21:59:58.350, user=u2, request=PATCH /api/Order/5/)   										 - 2026-12-30 21:59:58,350 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting an Order reduces commission ✅ (0.03 s)
&emsp;  Scenario: Deleting an Order reduces commission  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a commissioned Employee is added with base_salary=3000  
&emsp;&emsp;    And an Order of 1200 is added for the Employee  
&emsp;&emsp;    When the Order is deleted  
&emsp;&emsp;    Then the Employee commission_total is 0  
&emsp;&emsp;    And the Employee order_count is 0  
&emsp;&emsp;    And the Employee salary is 3000  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting an Order reduces commission
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
```
**Logic Log** in Scenario: Deleting an Order reduces commission (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109deabe0, at=21:59:58.363, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,364 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798362582000-40, dept_id: 19, type: commissioned, base_salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798362582000-40, dept_id: 19, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798362582000-40, dept_id: 19, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula salary} name: Emp 1798696798362582000-40, dept_id: 19, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798362582000-40, dept_id: 19, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[19] {Update - Adjusting dept: total_salary} id: 19, name: Dept 1798696798359419000-39, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109e5db00  session: 0x109deabe0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,364 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109deabe0, at=21:59:58.365, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,365 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109deabe0, at=21:59:58.365, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,365 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109de98c0, at=21:59:58.369, user=u2, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,369 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 20, customer_name: Customer 1798696798367883000-41, amount: 1200  row: 0x109f83a80  session: 0x109de98c0  ins_upd_dlt: ins, initial: ins - 2026-12-30 21:59:58,369 - logic_logger - INFO
....Employee[20] {Update - Adjusting employee: commission_total, order_count} commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[20] {Formula salary} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[20] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[20] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[20] {Formula total_compensation} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1, total_compensation:  [3000.00-->] 4200.00  (+14 not shown)
......Department[19] {Update - Adjusting dept: total_salary} id: 19, name: Dept 1798696798359419000-39, budget: 100000.00, total_salary:  [3000.00-->] 4200.00  row: 0x109fb4ec0  session: 0x109de98c0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,370 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de98c0, at=21:59:58.370, user=u2, request=POST /api/Order/)   										 - 2026-12-30 21:59:58,370 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de98c0, at=21:59:58.371, user=u2, request=POST /api/Order/)   										 - 2026-12-30 21:59:58,371 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109deaad0, at=21:59:58.374, user=u2, request=DELETE /api/Order/6/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,374 - logic_logger - INFO
..Order[6] {Delete - client} id: 6, employee_id: 20, customer_name: Customer 1798696798367883000-41, amount: 1200.00  row: 0x109fb5710  session: 0x109deaad0  ins_upd_dlt: dlt, initial: dlt - 2026-12-30 21:59:58,374 - logic_logger - INFO
....Employee[20] {Update - Adjusting employee: commission_total, order_count} commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0  (+16 not shown)
....Employee[20] {Formula salary} salary:  [4200.00-->] 3000.00, commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0  (+15 not shown)
....Employee[20] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [4200.00-->] 3000.00, commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0  (+15 not shown)
....Employee[20] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [4200.00-->] 3000.00, commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0  (+15 not shown)
....Employee[20] {Formula total_compensation} salary:  [4200.00-->] 3000.00, commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0, total_compensation:  [4200.00-->] 3000.00  (+14 not shown)
......Department[19] {Update - Adjusting dept: total_salary} id: 19, name: Dept 1798696798359419000-39, budget: 100000.00, total_salary:  [4200.00-->] 3000.00  row: 0x109fb58d0  session: 0x109deaad0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,374 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109deaad0, at=21:59:58.375, user=u2, request=DELETE /api/Order/6/)   										 - 2026-12-30 21:59:58,375 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109deaad0, at=21:59:58.376, user=u2, request=DELETE /api/Order/6/)   										 - 2026-12-30 21:59:58,376 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Salaried salary is entered ✅ (0.01 s)
&emsp;  Scenario: Salaried salary is entered  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a salaried Employee is added with salary=6000  
&emsp;&emsp;    Then the Employee salary is 6000  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Salaried salary is entered
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Salaried salary is entered (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109de9d00, at=21:59:58.391, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,391 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798390227000-43, dept_id: 20, type: salaried, salary: 6000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798390227000-43, dept_id: 20, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798390227000-43, dept_id: 20, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798390227000-43, dept_id: 20, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 6000  (+8 not shown)
....Department[20] {Update - Adjusting dept: total_salary} id: 20, name: Dept 1798696798387108000-42, budget: 100000.00, total_salary:  [0.00-->] 6000.00  row: 0x109e5fe00  session: 0x109de9d00  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,392 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de9d00, at=21:59:58.392, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,392 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de9d00, at=21:59:58.393, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,393 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Unknown type is rejected ✅ (0.01 s)
&emsp;  Scenario: Unknown type is rejected  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a contractor Employee is added with salary=1000  
&emsp;&emsp;    Then it is rejected with "Employee type must be"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Unknown type is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Constraint Employee.valid_type  
```
**Logic Log** in Scenario: Unknown type is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109deaf10, at=21:59:58.404, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,404 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798403582000-45, dept_id: 21, type: contractor, salary: 1000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798403582000-45, dept_id: 21, type: contractor, salary: 1000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798403582000-45, dept_id: 21, type: contractor, salary: 1000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798403582000-45, dept_id: 21, type: contractor, salary: 1000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 1000  (+8 not shown)
....Department[21] {Update - Adjusting dept: total_salary} id: 21, name: Dept 1798696798400521000-44, budget: 100000.00, total_salary:  [0.00-->] 1000.00  row: 0x109fb4c20  session: 0x109deaf10  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,405 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.valid_type): Employee type must be salaried, hourly or commissioned, not contractor} name: Emp 1798696798403582000-45, dept_id: 21, type: contractor, salary: 1000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 1000  (+8 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Salaried employee with an hourly rate is rejected ✅ (0.01 s)
&emsp;  Scenario: Salaried employee with an hourly rate is rejected  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a salaried Employee is added with salary=3000,hourly_rate=50  
&emsp;&emsp;    Then it is rejected with "Only hourly employees have hours worked"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Salaried employee with an hourly rate is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Constraint Employee.hourly_columns  
    6. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Salaried employee with an hourly rate is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109dea140, at=21:59:58.415, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,415 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798413948000-47, dept_id: 22, type: salaried, salary: 3000, hourly_rate: 50.0  (+13 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798413948000-47, dept_id: 22, type: salaried, salary: 3000, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798413948000-47, dept_id: 22, type: salaried, salary: 3000, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798413948000-47, dept_id: 22, type: salaried, salary: 3000, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[22] {Update - Adjusting dept: total_salary} id: 22, name: Dept 1798696798410448000-46, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109bafa10  session: 0x109dea140  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,415 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.hourly_columns): Only hourly employees have hours worked and an hourly rate} name: Emp 1798696798413948000-47, dept_id: 22, type: salaried, salary: 3000, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing type keeps hourly columns is rejected ✅ (0.02 s)
&emsp;  Scenario: Changing type keeps hourly columns is rejected  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a hourly Employee is added with hours_worked=40,hourly_rate=50  
&emsp;&emsp;    When the Employee is changed with Type=salaried,salary=3000  
&emsp;&emsp;    Then it is rejected with "Only hourly employees have hours worked"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing type keeps hourly columns is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Constraint Employee.hourly_columns  
```
**Logic Log** in Scenario: Changing type keeps hourly columns is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109de9d00, at=21:59:58.426, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,426 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798424568000-49, dept_id: 23, type: hourly, hours_worked: 40.0, hourly_rate: 50.0  (+13 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798424568000-49, dept_id: 23, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798424568000-49, dept_id: 23, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula salary} name: Emp 1798696798424568000-49, dept_id: 23, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798424568000-49, dept_id: 23, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+6 not shown)
....Department[23] {Update - Adjusting dept: total_salary} id: 23, name: Dept 1798696798420712000-48, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x109e5f9a0  session: 0x109de9d00  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,427 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de9d00, at=21:59:58.429, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,429 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de9d00, at=21:59:58.429, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,429 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109deabe0, at=21:59:58.437, user=u2, request=PATCH /api/Employee/22/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,437 - logic_logger - INFO
..Employee[22] {Update - client} type:  [hourly-->] salaried, salary:  [2000.00-->] 3000  (+16 not shown)
..Employee[22] {Prune Formula: military_stipend [['service_years', 'military']]} type:  [hourly-->] salaried, salary:  [2000.00-->] 3000  (+16 not shown)
..Employee[22] {Formula total_compensation} type:  [hourly-->] salaried, salary:  [2000.00-->] 3000, total_compensation:  [2000.00-->] 3000  (+15 not shown)
....Department[23] {Update - Adjusting dept: total_salary} id: 23, name: Dept 1798696798420712000-48, budget: 100000.00, total_salary:  [2000.00-->] 3000.00  row: 0x109e5c520  session: 0x109deabe0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,438 - logic_logger - INFO
..Employee[22] {Constraint Failure (Employee.hourly_columns): Only hourly employees have hours worked and an hourly rate} type:  [hourly-->] salaried, salary:  [2000.00-->] 3000, total_compensation:  [2000.00-->] 3000  (+15 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Salaried employee with a union is rejected ✅ (0.02 s)
&emsp;  Scenario: Salaried employee with a union is rejected  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a Union with dues rate 1.5  
&emsp;&emsp;    When a salaried Employee is added with salary=3000,union_id=union  
&emsp;&emsp;    Then it is rejected with "Only hourly employees may have a union"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Salaried employee with a union is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Constraint Employee.union_hourly_only  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    6. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Salaried employee with a union is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109deb8a0, at=21:59:58.459, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,459 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798457838000-52, dept_id: 24, type: salaried, salary: 3000, union_id: 4  (+13 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798457838000-52, dept_id: 24, type: salaried, salary: 3000, union_id: 4, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798457838000-52, dept_id: 24, type: salaried, salary: 3000, union_id: 4, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798457838000-52, dept_id: 24, type: salaried, salary: 3000, union_id: 4, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[24] {Update - Adjusting dept: total_salary} id: 24, name: Dept 1798696798447696000-50, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109c52120  session: 0x109deb8a0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,460 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.union_hourly_only): Only hourly employees may have a union} name: Emp 1798696798457838000-52, dept_id: 24, type: salaried, salary: 3000, union_id: 4, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Hourly employee with a base salary is rejected ✅ (0.01 s)
&emsp;  Scenario: Hourly employee with a base salary is rejected  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a hourly Employee is added with hours_worked=40,hourly_rate=50,base_salary=1000  
&emsp;&emsp;    Then it is rejected with "Only commissioned employees have a base salary"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hourly employee with a base salary is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Constraint Employee.base_salary_commissioned_only  
```
**Logic Log** in Scenario: Hourly employee with a base salary is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109de98c0, at=21:59:58.470, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,470 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798469548000-54, dept_id: 25, type: hourly, hours_worked: 40.0, hourly_rate: 50.0, base_salary: 1000  (+12 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798469548000-54, dept_id: 25, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798469548000-54, dept_id: 25, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula salary} name: Emp 1798696798469548000-54, dept_id: 25, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798469548000-54, dept_id: 25, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+5 not shown)
....Department[25] {Update - Adjusting dept: total_salary} id: 25, name: Dept 1798696798466243000-53, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x109e88590  session: 0x109de98c0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,471 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.base_salary_commissioned_only): Only commissioned employees have a base salary} name: Emp 1798696798469548000-54, dept_id: 25, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+5 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order for an hourly employee is rejected ✅ (0.02 s)
&emsp;  Scenario: Order for an hourly employee is rejected  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a hourly Employee is added with hours_worked=40,hourly_rate=50  
&emsp;&emsp;    When an Order of 500 is added for the Employee  
&emsp;&emsp;    Then it is rejected with "Only commissioned employees may have Orders"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order for an hourly employee is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
    8. Constraint Employee.orders_commissioned_only  
```
**Logic Log** in Scenario: Order for an hourly employee is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109de9d00, at=21:59:58.481, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,481 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798480442000-56, dept_id: 26, type: hourly, hours_worked: 40.0, hourly_rate: 50.0  (+13 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798480442000-56, dept_id: 26, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798480442000-56, dept_id: 26, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula salary} name: Emp 1798696798480442000-56, dept_id: 26, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798480442000-56, dept_id: 26, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+6 not shown)
....Department[26] {Update - Adjusting dept: total_salary} id: 26, name: Dept 1798696798476764000-55, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x109e88210  session: 0x109de9d00  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,482 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109de9d00, at=21:59:58.483, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,483 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109de9d00, at=21:59:58.483, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,483 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109de8c00, at=21:59:58.487, user=u2, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,487 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 23, customer_name: Customer 1798696798486216000-57, amount: 500  row: 0x109e889f0  session: 0x109de8c00  ins_upd_dlt: ins, initial: ins - 2026-12-30 21:59:58,487 - logic_logger - INFO
....Employee[23] {Update - Adjusting employee: commission_total, order_count} commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[23] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[23] {Prune Formula: military_stipend [['service_years', 'military']]} commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[23] {Prune Formula: total_compensation [['salary', 'military_stipend']]} commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[23] {Constraint Failure (Employee.orders_commissioned_only): Only commissioned employees may have Orders} commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1  (+16 not shown)

```
</details>

&nbsp;
&nbsp;

### Feature: Military Compensation  

&nbsp;
&nbsp;

#### Scenario: Military stipend is years times the rate ✅ (0.02 s)
&emsp;  Scenario: Military stipend is years times the rate  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a salaried Employee is added with salary=3000,military=yes,branch=Navy,rank=Lieutenant,service_years=4  
&emsp;&emsp;    Then the Employee military_stipend is 400  
&emsp;&emsp;    And the Employee total_compensation is 3400  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Military stipend is years times the rate
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Military stipend is years times the rate (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109deaad0, at=21:59:58.498, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,498 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798496807000-59, dept_id: 27, type: salaried, salary: 3000, military: yes, branch: Navy, rank: Lieutenant, service_years: 4  (+10 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } name: Emp 1798696798496807000-59, dept_id: 27, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Navy, rank: Lieutenant, service_years: 4, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798496807000-59, dept_id: 27, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Navy, rank: Lieutenant, service_years: 4, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula military_stipend} name: Emp 1798696798496807000-59, dept_id: 27, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Navy, rank: Lieutenant, service_years: 4, military_stipend: 400.00, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798496807000-59, dept_id: 27, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Navy, rank: Lieutenant, service_years: 4, military_stipend: 400.00, total_compensation: 3400.00  (+5 not shown)
....Department[27] {Update - Adjusting dept: total_salary} id: 27, name: Dept 1798696798493550000-58, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109e5c520  session: 0x109deaad0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,498 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109deaad0, at=21:59:58.499, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,499 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109deaad0, at=21:59:58.500, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,500 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing service years re-derives the stipend ✅ (0.02 s)
&emsp;  Scenario: Changing service years re-derives the stipend  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a salaried Employee is added with salary=3000,military=yes,branch=Army,rank=Sergeant,service_years=4  
&emsp;&emsp;    When the Employee is changed with service_years=6  
&emsp;&emsp;    Then the Employee military_stipend is 600  
&emsp;&emsp;    And the Employee total_compensation is 3600  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing service years re-derives the stipend
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Changing service years re-derives the stipend (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x109deaf10, at=21:59:58.514, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,514 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798513218000-61, dept_id: 28, type: salaried, salary: 3000, military: yes, branch: Army, rank: Sergeant, service_years: 4  (+10 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } name: Emp 1798696798513218000-61, dept_id: 28, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Sergeant, service_years: 4, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798513218000-61, dept_id: 28, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Sergeant, service_years: 4, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula military_stipend} name: Emp 1798696798513218000-61, dept_id: 28, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Sergeant, service_years: 4, military_stipend: 400.00, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798513218000-61, dept_id: 28, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Sergeant, service_years: 4, military_stipend: 400.00, total_compensation: 3400.00  (+5 not shown)
....Department[28] {Update - Adjusting dept: total_salary} id: 28, name: Dept 1798696798509948000-60, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109e5f620  session: 0x109deaf10  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,515 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109deaf10, at=21:59:58.516, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,516 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109deaf10, at=21:59:58.516, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,516 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x109dea360, at=21:59:58.520, user=u2, request=PATCH /api/Employee/25/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,520 - logic_logger - INFO
..Employee[25] {Update - client} service_years:  [4-->] 6  (+17 not shown)
..Employee[25] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'type', 'base_salary', 'commission_total', 'salary']]} service_years:  [4-->] 6  (+17 not shown)
..Employee[25] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} service_years:  [4-->] 6  (+17 not shown)
..Employee[25] {Formula military_stipend} service_years:  [4-->] 6, military_stipend:  [400.00-->] 600.00  (+16 not shown)
..Employee[25] {Formula total_compensation} service_years:  [4-->] 6, military_stipend:  [400.00-->] 600.00, total_compensation:  [3400.00-->] 3600.00  (+15 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x109dea360, at=21:59:58.521, user=u2, request=PATCH /api/Employee/25/)   										 - 2026-12-30 21:59:58,521 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109dea360, at=21:59:58.521, user=u2, request=PATCH /api/Employee/25/)   										 - 2026-12-30 21:59:58,521 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Non-military employee has no stipend ✅ (0.02 s)
&emsp;  Scenario: Non-military employee has no stipend  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a salaried Employee is added with salary=3000  
&emsp;&emsp;    Then the Employee military_stipend is 0  
&emsp;&emsp;    And the Employee total_compensation is 3000  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Non-military employee has no stipend
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Non-military employee has no stipend (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109deaf10, at=21:59:58.537, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,537 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798535820000-63, dept_id: 29, type: salaried, salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798535820000-63, dept_id: 29, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798535820000-63, dept_id: 29, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798535820000-63, dept_id: 29, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+8 not shown)
....Department[29] {Update - Adjusting dept: total_salary} id: 29, name: Dept 1798696798532383000-62, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109e5e3c0  session: 0x109deaf10  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,537 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x109deaf10, at=21:59:58.538, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,538 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x109deaf10, at=21:59:58.538, user=u2, request=POST /api/Employee/)   										 - 2026-12-30 21:59:58,538 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Military flag must be yes or no ✅ (0.01 s)
&emsp;  Scenario: Military flag must be yes or no  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a salaried Employee is added with salary=3000,military=maybe  
&emsp;&emsp;    Then it is rejected with "Military must be yes or no"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Military flag must be yes or no
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Constraint Employee.valid_military  
```
**Logic Log** in Scenario: Military flag must be yes or no (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109deb020, at=21:59:58.553, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,553 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798551912000-65, dept_id: 30, type: salaried, salary: 3000, military: maybe  (+13 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } name: Emp 1798696798551912000-65, dept_id: 30, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: maybe, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798551912000-65, dept_id: 30, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: maybe, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798551912000-65, dept_id: 30, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: maybe, military_stipend: 0, total_compensation: 3000  (+8 not shown)
....Department[30] {Update - Adjusting dept: total_salary} id: 30, name: Dept 1798696798548765000-64, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109e5da20  session: 0x109deb020  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,553 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.valid_military): Military must be yes or no, not maybe} name: Emp 1798696798551912000-65, dept_id: 30, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: maybe, military_stipend: 0, total_compensation: 3000  (+8 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Non-military employee with a branch is rejected ✅ (0.01 s)
&emsp;  Scenario: Non-military employee with a branch is rejected  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a salaried Employee is added with salary=3000,branch=Navy  
&emsp;&emsp;    Then it is rejected with "Only military employees have a branch"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Non-military employee with a branch is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Constraint Employee.military_columns  
```
**Logic Log** in Scenario: Non-military employee with a branch is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109de98c0, at=21:59:58.563, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,563 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798562134000-67, dept_id: 31, type: salaried, salary: 3000, branch: Navy  (+13 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798696798562134000-67, dept_id: 31, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, branch: Navy, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798562134000-67, dept_id: 31, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, branch: Navy, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798562134000-67, dept_id: 31, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, branch: Navy, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[31] {Update - Adjusting dept: total_salary} id: 31, name: Dept 1798696798558787000-66, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109cb6510  session: 0x109de98c0  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,564 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.military_columns): Only military employees have a branch, rank and service years} name: Emp 1798696798562134000-67, dept_id: 31, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, branch: Navy, military_stipend: 0, total_compensation: 3000  (+7 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Unknown branch is rejected ✅ (0.01 s)
&emsp;  Scenario: Unknown branch is rejected  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a salaried Employee is added with salary=3000,military=yes,branch=Space,rank=Captain,service_years=2  
&emsp;&emsp;    Then it is rejected with "Branch must be"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Unknown branch is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Constraint Employee.valid_branch  
```
**Logic Log** in Scenario: Unknown branch is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x109dea250, at=21:59:58.573, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2026-12-30 21:59:58,574 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798696798572628000-69, dept_id: 32, type: salaried, salary: 3000, military: yes, branch: Space, rank: Captain, service_years: 2  (+10 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } name: Emp 1798696798572628000-69, dept_id: 32, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Space, rank: Captain, service_years: 2, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798696798572628000-69, dept_id: 32, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Space, rank: Captain, service_years: 2, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula military_stipend} name: Emp 1798696798572628000-69, dept_id: 32, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Space, rank: Captain, service_years: 2, military_stipend: 200.00, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798696798572628000-69, dept_id: 32, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Space, rank: Captain, service_years: 2, military_stipend: 200.00, total_compensation: 3200.00  (+5 not shown)
....Department[32] {Update - Adjusting dept: total_salary} id: 32, name: Dept 1798696798569445000-68, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x109e88a60  session: 0x109dea250  ins_upd_dlt: upd, initial: upd - 2026-12-30 21:59:58,574 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.valid_branch): Branch must be Army, Navy, Air Force, Marines or Coast Guard, not Space} name: Emp 1798696798572628000-69, dept_id: 32, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Space, rank: Captain, service_years: 2, military_stipend: 200.00, total_compensation: 3200.00  (+5 not shown)

```
</details>

&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/trial_emp_types_ir/test/api_logic_server_behave/behave_run.py completed at December 30, 2026 21:59:58  
Behave run time: 0.700 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | December 30, 2026 22:04 |
| Generator | `requirements_traceability_report.py` 2.45 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 9cb7ea3d8f0e) |
| Tests last ran | December 30, 2026 22:04 |
| Project | demo_emp_types |
| Project created | December 30, 2026 21:51:10 |
| Requirement files read | `docs/requirements/department_budget/requirements.md` (sha256 a2d9e925)<br>`docs/requirements/employee_pay/requirements.md` (sha256 bcef22bb)<br>`docs/requirements/military_compensation/requirements.md` (sha256 bd32af9a) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

