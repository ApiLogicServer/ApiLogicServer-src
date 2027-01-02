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


**Project:** demo_emp_types &nbsp;|&nbsp; **Generated:** January 01, 2027 17:02 &nbsp;|&nbsp; **Rules:** 19 &nbsp;|&nbsp; **Test scenarios:** 37 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.45

**Last test run:** January 01, 2027 17:01, took 0.84 s (0m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 3 requirements implemented; all tested; all 37 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 37 passed, 0 failed (January 01, 2027 17:01, 0m ago); took 0.84 s |
| Rules | 19 (17 declarative, 1 Python function, 1 Python event) |
| Rule coverage | 17 of 19 rules ran in tests - not run: `each_class: False`; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **10 to review** 🔴, 8 FYI 🟡: the assumptions the AI made beyond the requirements ([ad-libs.md](ad-libs.md)) |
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
| Test results (last run) | ✅ 37 passed, 0 failed; took 0.84 s |
| Scenarios with a logic log | 37 of 37 |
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
| Employee Pay | [logic/logic_discovery/employee_pay.py](../../logic/logic_discovery/employee_pay.py) | 10 | ✅ 22 scenarios: 22 passed |
| Military Compensation | [logic/logic_discovery/military_compensation.py](../../logic/logic_discovery/military_compensation.py) | 5 | ✅ 8 scenarios: 8 passed |

</details>



&nbsp;

### Rule coverage by tests

**18 of 19 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `Department.total_salary = sum(Employee.salary)` | Department Budget | 37: Salary rolls up to the Department; Changing a salary adjusts the Department; Deleting an Employee reduces the Department; +34 more |
| `Department: total_salary <= budget or Security.current_user_has_role('manager')` | Department Budget | 1: Non-manager cannot exceed the budget |
| `Employee.salary = _salary()` | Employee Pay | 37: Salary rolls up to the Department; Changing a salary adjusts the Department; Deleting an Employee reduces the Department; +34 more |
| `Employee.commission_total = sum(Order.amount)` | Employee Pay | 6: Commissioned salary is base plus commission; Changing an Order amount adjusts commission; Deleting an Order reduces commission; +3 more |
| `Employee.order_count = count(Order)` | Employee Pay | 6: Commissioned salary is base plus commission; Changing an Order amount adjusts commission; Deleting an Order reduces commission; +3 more |
| `Employee.union_dues = (hours_worked or 0) * union.dues_rate if type == 'hourly' and union_id is not None else 0` | Employee Pay | 37: Salary rolls up to the Department; Changing a salary adjusts the Department; Deleting an Employee reduces the Department; +34 more |
| `Employee: type in ('salaried', 'hourly', 'commissioned')` | Employee Pay | 14: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +11 more |
| `Employee: type != 'hourly' or salary <= SysConfig.current().max_hourly_weekly_salary` | Employee Pay | 14: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +11 more |
| `Employee: type == 'hourly' or (hours_worked is None and hourly_rate is None)` | Employee Pay | 14: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +11 more |
| `Employee: type == 'hourly' or union_id is None` | Employee Pay | 14: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +11 more |
| `Employee: type == 'commissioned' or base_salary is None` | Employee Pay | 14: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +11 more |
| `Employee: type == 'commissioned' or order_count == 0` | Employee Pay | 14: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +11 more |
| `Employee.military_stipend = (service_years or 0) * SysConfig.current().military_stipend_per_year if military == 'yes' else 0` | Military Compensation | 37: Salary rolls up to the Department; Changing a salary adjusts the Department; Deleting an Employee reduces the Department; +34 more |
| `Employee.total_compensation = (salary or 0) + (military_stipend or 0)` | Military Compensation | 37: Salary rolls up to the Department; Changing a salary adjusts the Department; Deleting an Employee reduces the Department; +34 more |
| `Employee: military in ('yes', 'no')` | Military Compensation | 14: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +11 more |
| `Employee: military == 'yes' or (branch is None and rank is None and service_years is None)` | Military Compensation | 14: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +11 more |
| `Employee: military != 'yes' or branch in ('Army', 'Navy', 'Air Force', 'Marines', 'Coast Guard')` | Military Compensation | 14: Hourly salary over the cap is rejected; Raising hours over the cap is rejected; Unknown type is rejected; +11 more |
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

Tests: ✅ 22 scenarios: 22 passed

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

Tests: ✅ 8 scenarios: 8 passed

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
| default-roles-kcals | ✅ | — | — | — |
| uma_authorization | ✅ | — | — | — |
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

**✅ 37 scenarios: 37 passed, 0 failed; took 0.84 s** (from the last run, `logs/behave.log`).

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
<summary>Show the 37 scenarios, each with the rules it ran and its logic log</summary>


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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Salary rolls up to the Department (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10a654e90, at=17:01:45.151, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,151 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705150347000-2, dept_id: 3, type: salaried, salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705150347000-2, dept_id: 3, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705150347000-2, dept_id: 3, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705150347000-2, dept_id: 3, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+8 not shown)
....Department[3] {Update - Adjusting dept: total_salary} id: 3, name: Dept 1798851705144575000-1, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10a88b9a0  session: 0x10a654e90  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,152 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a654e90, at=17:01:45.153, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,153 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a654e90, at=17:01:45.154, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,154 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10a82e9e0, at=17:01:45.159, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,159 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705157972000-3, dept_id: 3, type: salaried, salary: 4000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705157972000-3, dept_id: 3, type: salaried, salary: 4000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705157972000-3, dept_id: 3, type: salaried, salary: 4000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705157972000-3, dept_id: 3, type: salaried, salary: 4000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 4000  (+8 not shown)
....Department[3] {Update - Adjusting dept: total_salary} id: 3, name: Dept 1798851705144575000-1, budget: 100000.00, total_salary:  [3000.00-->] 7000.00  row: 0x10a88a970  session: 0x10a82e9e0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,160 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10a82e9e0, at=17:01:45.161, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,161 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10a82e9e0, at=17:01:45.161, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,161 - logic_logger - INFO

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Changing a salary adjusts the Department (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4d150, at=17:01:45.174, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,174 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705173198000-5, dept_id: 4, type: salaried, salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705173198000-5, dept_id: 4, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705173198000-5, dept_id: 4, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705173198000-5, dept_id: 4, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+8 not shown)
....Department[4] {Update - Adjusting dept: total_salary} id: 4, name: Dept 1798851705169709000-4, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10aa84c20  session: 0x10aa4d150  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,175 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d150, at=17:01:45.176, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,176 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d150, at=17:01:45.176, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,176 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4d480, at=17:01:45.180, user=u2, request=PATCH /api/Employee/7/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,180 - logic_logger - INFO
..Employee[7] {Update - client} salary:  [3000.00-->] 5000  (+17 not shown)
..Employee[7] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [3000.00-->] 5000  (+17 not shown)
..Employee[7] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [3000.00-->] 5000  (+17 not shown)
..Employee[7] {Formula total_compensation} salary:  [3000.00-->] 5000, total_compensation:  [3000.00-->] 5000  (+16 not shown)
....Department[4] {Update - Adjusting dept: total_salary} id: 4, name: Dept 1798851705169709000-4, budget: 100000.00, total_salary:  [3000.00-->] 5000.00  row: 0x10aa84c90  session: 0x10aa4d480  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,181 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d480, at=17:01:45.182, user=u2, request=PATCH /api/Employee/7/)   										 - 2027-01-01 17:01:45,182 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d480, at=17:01:45.183, user=u2, request=PATCH /api/Employee/7/)   										 - 2027-01-01 17:01:45,183 - logic_logger - INFO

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Deleting an Employee reduces the Department (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4c6b0, at=17:01:45.194, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,194 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705193451000-7, dept_id: 5, type: salaried, salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705193451000-7, dept_id: 5, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705193451000-7, dept_id: 5, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705193451000-7, dept_id: 5, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+8 not shown)
....Department[5] {Update - Adjusting dept: total_salary} id: 5, name: Dept 1798851705190317000-6, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10aa864a0  session: 0x10aa4c6b0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,195 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4c6b0, at=17:01:45.196, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,196 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4c6b0, at=17:01:45.196, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,196 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4caf0, at=17:01:45.199, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,199 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705198700000-8, dept_id: 5, type: salaried, salary: 4000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705198700000-8, dept_id: 5, type: salaried, salary: 4000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705198700000-8, dept_id: 5, type: salaried, salary: 4000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705198700000-8, dept_id: 5, type: salaried, salary: 4000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 4000  (+8 not shown)
....Department[5] {Update - Adjusting dept: total_salary} id: 5, name: Dept 1798851705190317000-6, budget: 100000.00, total_salary:  [3000.00-->] 7000.00  row: 0x10aa856a0  session: 0x10aa4caf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,200 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4caf0, at=17:01:45.201, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,201 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4caf0, at=17:01:45.201, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,201 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4d040, at=17:01:45.205, user=u2, request=DELETE /api/Employee/8/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,205 - logic_logger - INFO
..Employee[8] {Delete - client}   (+18 not shown)
....Department[5] {Update - Adjusting dept: total_salary} id: 5, name: Dept 1798851705190317000-6, budget: 100000.00, total_salary:  [7000.00-->] 4000.00  row: 0x10a88aac0  session: 0x10aa4d040  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,205 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d040, at=17:01:45.206, user=u2, request=DELETE /api/Employee/8/)   										 - 2027-01-01 17:01:45,206 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d040, at=17:01:45.206, user=u2, request=DELETE /api/Employee/8/)   										 - 2027-01-01 17:01:45,206 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an Employee adjusts both Departments ✅ (0.02 s)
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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Moving an Employee adjusts both Departments (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4d590, at=17:01:45.215, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,215 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705214861000-10, dept_id: 6, type: salaried, salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705214861000-10, dept_id: 6, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705214861000-10, dept_id: 6, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705214861000-10, dept_id: 6, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+8 not shown)
....Department[6] {Update - Adjusting dept: total_salary} id: 6, name: Dept 1798851705212000000-9, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10aabc360  session: 0x10aa4d590  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,216 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d590, at=17:01:45.217, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,217 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d590, at=17:01:45.217, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,217 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4d590, at=17:01:45.224, user=u2, request=PATCH /api/Employee/10/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,224 - logic_logger - INFO
..Employee[10] {Update - client} dept_id:  [6-->] 7  (+17 not shown)
..Employee[10] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'type', 'base_salary', 'commission_total', 'salary']]} dept_id:  [6-->] 7  (+17 not shown)
..Employee[10] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} dept_id:  [6-->] 7  (+17 not shown)
..Employee[10] {Prune Formula: military_stipend [['service_years', 'military']]} dept_id:  [6-->] 7  (+17 not shown)
..Employee[10] {Prune Formula: total_compensation [['salary', 'military_stipend']]} dept_id:  [6-->] 7  (+17 not shown)
....Department[7] {Update - Adjusting dept: total_salary, total_salary} id: 7, name: Dept 1798851705219751000-11, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10a7fbee0  session: 0x10aa4d590  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,225 - logic_logger - INFO
....Department[6] {Update - Adjusting Old dept} id: 6, name: Dept 1798851705212000000-9, budget: 100000.00, total_salary:  [3000.00-->] 0.00  row: 0x10a7fbe70  session: 0x10aa4d590  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,225 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d590, at=17:01:45.226, user=u2, request=PATCH /api/Employee/10/)   										 - 2027-01-01 17:01:45,226 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d590, at=17:01:45.226, user=u2, request=PATCH /api/Employee/10/)   										 - 2027-01-01 17:01:45,226 - logic_logger - INFO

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Total salary at the budget is accepted (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4d040, at=17:01:45.239, user=s1, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,239 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705238412000-13, dept_id: 8, type: salaried, salary: 5000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705238412000-13, dept_id: 8, type: salaried, salary: 5000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705238412000-13, dept_id: 8, type: salaried, salary: 5000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705238412000-13, dept_id: 8, type: salaried, salary: 5000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 5000  (+8 not shown)
....Department[8] {Update - Adjusting dept: total_salary} id: 8, name: Dept 1798851705235520000-12, budget: 5000.00, total_salary:  [0.00-->] 5000.00  row: 0x10aa870e0  session: 0x10aa4d040  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,240 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d040, at=17:01:45.240, user=s1, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,240 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d040, at=17:01:45.241, user=s1, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,241 - logic_logger - INFO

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
    1. Constraint Department.budget_check  
    2. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    6. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Non-manager cannot exceed the budget (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4dd00, at=17:01:45.252, user=s1, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,252 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705250669000-15, dept_id: 9, type: salaried, salary: 6000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705250669000-15, dept_id: 9, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705250669000-15, dept_id: 9, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705250669000-15, dept_id: 9, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 6000  (+8 not shown)
....Department[9] {Update - Adjusting dept: total_salary} id: 9, name: Dept 1798851705247560000-14, budget: 5000.00, total_salary:  [0.00-->] 6000.00  row: 0x10aabc3d0  session: 0x10aa4dd00  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,252 - logic_logger - INFO
....Department[9] {Constraint Failure (Department.budget_check): Department Dept 1798851705247560000-14 total salary (6000.00) exceeds its budget (5000.00); only a manager may exceed it} id: 9, name: Dept 1798851705247560000-14, budget: 5000.00, total_salary:  [0.00-->] 6000.00  row: 0x10aabc3d0  session: 0x10aa4dd00  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,252 - logic_logger - INFO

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Manager may exceed the budget (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4d6a0, at=17:01:45.266, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,266 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705265164000-17, dept_id: 10, type: salaried, salary: 6000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705265164000-17, dept_id: 10, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705265164000-17, dept_id: 10, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705265164000-17, dept_id: 10, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 6000  (+8 not shown)
....Department[10] {Update - Adjusting dept: total_salary} id: 10, name: Dept 1798851705262051000-16, budget: 5000.00, total_salary:  [0.00-->] 6000.00  row: 0x10aa87850  session: 0x10aa4d6a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,267 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d6a0, at=17:01:45.267, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,267 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d6a0, at=17:01:45.268, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,268 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Employee Pay  

&nbsp;
&nbsp;

#### Scenario: Hourly salary is hours times rate ✅ (0.01 s)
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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Hourly salary is hours times rate (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4d590, at=17:01:45.278, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,278 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705277811000-19, dept_id: 11, type: hourly, hours_worked: 40.0, hourly_rate: 50.0  (+13 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705277811000-19, dept_id: 11, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705277811000-19, dept_id: 11, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705277811000-19, dept_id: 11, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705277811000-19, dept_id: 11, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+6 not shown)
....Department[11] {Update - Adjusting dept: total_salary} id: 11, name: Dept 1798851705274849000-18, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x10abb51d0  session: 0x10aa4d590  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,279 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d590, at=17:01:45.280, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,280 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d590, at=17:01:45.280, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,280 - logic_logger - INFO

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Hourly union dues are hours times dues rate (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4c380, at=17:01:45.296, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,296 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705295753000-22, dept_id: 12, type: hourly, hours_worked: 40.0, hourly_rate: 50.0, union_id: 2  (+12 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705295753000-22, dept_id: 12, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 2, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705295753000-22, dept_id: 12, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 2, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705295753000-22, dept_id: 12, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 2, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula union_dues} name: Emp 1798851705295753000-22, dept_id: 12, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 2, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705295753000-22, dept_id: 12, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 2, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+5 not shown)
....Department[12] {Update - Adjusting dept: total_salary} id: 12, name: Dept 1798851705289304000-20, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x10abb7d20  session: 0x10aa4c380  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,297 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4c380, at=17:01:45.298, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,298 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4c380, at=17:01:45.299, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,299 - logic_logger - INFO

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Changing hours re-derives salary (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4d260, at=17:01:45.312, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,312 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705311554000-25, dept_id: 13, type: hourly, hours_worked: 40.0, hourly_rate: 50.0, union_id: 3  (+12 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705311554000-25, dept_id: 13, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 3, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705311554000-25, dept_id: 13, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 3, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705311554000-25, dept_id: 13, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 3, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula union_dues} name: Emp 1798851705311554000-25, dept_id: 13, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 3, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705311554000-25, dept_id: 13, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 3, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+5 not shown)
....Department[13] {Update - Adjusting dept: total_salary} id: 13, name: Dept 1798851705305503000-23, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x10abb7e00  session: 0x10aa4d260  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,313 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d260, at=17:01:45.314, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,314 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d260, at=17:01:45.315, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,315 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4c6b0, at=17:01:45.319, user=u2, request=PATCH /api/Employee/15/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,319 - logic_logger - INFO
..Employee[15] {Update - client} hours_worked:  [40.0-->] 45.0  (+17 not shown)
..Employee[15] {Formula salary} salary:  [2000.00-->] 2250.00, hours_worked:  [40.0-->] 45.0  (+16 not shown)
..Employee[15] {Formula union_dues} salary:  [2000.00-->] 2250.00, hours_worked:  [40.0-->] 45.0, union_dues:  [60.00-->] 67.5  (+15 not shown)
..Employee[15] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [2000.00-->] 2250.00, hours_worked:  [40.0-->] 45.0, union_dues:  [60.00-->] 67.5  (+15 not shown)
..Employee[15] {Formula total_compensation} salary:  [2000.00-->] 2250.00, hours_worked:  [40.0-->] 45.0, union_dues:  [60.00-->] 67.5, total_compensation:  [2000.00-->] 2250.00  (+14 not shown)
....Department[13] {Update - Adjusting dept: total_salary} id: 13, name: Dept 1798851705305503000-23, budget: 100000.00, total_salary:  [2000.00-->] 2250.00  row: 0x10abb5fd0  session: 0x10aa4c6b0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,319 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4c6b0, at=17:01:45.321, user=u2, request=PATCH /api/Employee/15/)   										 - 2027-01-01 17:01:45,321 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4c6b0, at=17:01:45.321, user=u2, request=PATCH /api/Employee/15/)   										 - 2027-01-01 17:01:45,321 - logic_logger - INFO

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Hourly salary at the cap is accepted (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4d040, at=17:01:45.336, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,336 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705335429000-27, dept_id: 14, type: hourly, hours_worked: 50.0, hourly_rate: 100.0  (+13 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705335429000-27, dept_id: 14, type: hourly, salary: 0, hours_worked: 50.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705335429000-27, dept_id: 14, type: hourly, salary: 0, hours_worked: 50.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705335429000-27, dept_id: 14, type: hourly, salary: 5000.00, hours_worked: 50.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705335429000-27, dept_id: 14, type: hourly, salary: 5000.00, hours_worked: 50.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 5000.00  (+6 not shown)
....Department[14] {Update - Adjusting dept: total_salary} id: 14, name: Dept 1798851705332381000-26, budget: 100000.00, total_salary:  [0.00-->] 5000.00  row: 0x10abb70e0  session: 0x10aa4d040  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,337 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d040, at=17:01:45.338, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,338 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d040, at=17:01:45.338, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,338 - logic_logger - INFO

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
    2. Constraint Employee.hourly_salary_cap  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    6. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Hourly salary over the cap is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4e140, at=17:01:45.349, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,349 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705348592000-29, dept_id: 15, type: hourly, hours_worked: 60.0, hourly_rate: 100.0  (+13 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705348592000-29, dept_id: 15, type: hourly, salary: 0, hours_worked: 60.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705348592000-29, dept_id: 15, type: hourly, salary: 0, hours_worked: 60.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705348592000-29, dept_id: 15, type: hourly, salary: 6000.00, hours_worked: 60.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705348592000-29, dept_id: 15, type: hourly, salary: 6000.00, hours_worked: 60.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 6000.00  (+6 not shown)
....Department[15] {Update - Adjusting dept: total_salary} id: 15, name: Dept 1798851705345682000-28, budget: 100000.00, total_salary:  [0.00-->] 6000.00  row: 0x10abe17f0  session: 0x10aa4e140  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,350 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.hourly_salary_cap): Hourly salary (6000.00) exceeds the weekly maximum} name: Emp 1798851705348592000-29, dept_id: 15, type: hourly, salary: 6000.00, hours_worked: 60.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 6000.00  (+6 not shown)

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Constraint Employee.hourly_salary_cap  
```
**Logic Log** in Scenario: Raising hours over the cap is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4d260, at=17:01:45.360, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,360 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705359718000-31, dept_id: 16, type: hourly, hours_worked: 40.0, hourly_rate: 100.0  (+13 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705359718000-31, dept_id: 16, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705359718000-31, dept_id: 16, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705359718000-31, dept_id: 16, type: hourly, salary: 4000.00, hours_worked: 40.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705359718000-31, dept_id: 16, type: hourly, salary: 4000.00, hours_worked: 40.0, hourly_rate: 100.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 4000.00  (+6 not shown)
....Department[16] {Update - Adjusting dept: total_salary} id: 16, name: Dept 1798851705356173000-30, budget: 100000.00, total_salary:  [0.00-->] 4000.00  row: 0x10abb7c40  session: 0x10aa4d260  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,361 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d260, at=17:01:45.362, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,362 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d260, at=17:01:45.362, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,362 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4caf0, at=17:01:45.366, user=u2, request=PATCH /api/Employee/17/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,366 - logic_logger - INFO
..Employee[17] {Update - client} hours_worked:  [40.0-->] 60.0  (+17 not shown)
..Employee[17] {Formula salary} salary:  [4000.00-->] 6000.00, hours_worked:  [40.0-->] 60.0  (+16 not shown)
..Employee[17] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [4000.00-->] 6000.00, hours_worked:  [40.0-->] 60.0  (+16 not shown)
..Employee[17] {Formula total_compensation} salary:  [4000.00-->] 6000.00, hours_worked:  [40.0-->] 60.0, total_compensation:  [4000.00-->] 6000.00  (+15 not shown)
....Department[16] {Update - Adjusting dept: total_salary} id: 16, name: Dept 1798851705356173000-30, budget: 100000.00, total_salary:  [4000.00-->] 6000.00  row: 0x10abb78c0  session: 0x10aa4caf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,366 - logic_logger - INFO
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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
```
**Logic Log** in Scenario: Commissioned salary is base plus commission (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4e9c0, at=17:01:45.375, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,375 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705374879000-33, dept_id: 17, type: commissioned, base_salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705374879000-33, dept_id: 17, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705374879000-33, dept_id: 17, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705374879000-33, dept_id: 17, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705374879000-33, dept_id: 17, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[17] {Update - Adjusting dept: total_salary} id: 17, name: Dept 1798851705371952000-32, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10abb5470  session: 0x10aa4e9c0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,376 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4e9c0, at=17:01:45.377, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,377 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4e9c0, at=17:01:45.377, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,377 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4ead0, at=17:01:45.380, user=u2, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,380 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 18, customer_name: Customer 1798851705379796000-34, amount: 1200  row: 0x10abb4bb0  session: 0x10aa4ead0  ins_upd_dlt: ins, initial: ins - 2027-01-01 17:01:45,381 - logic_logger - INFO
....Employee[18] {Update - Adjusting employee: commission_total, order_count} commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[18] {Formula salary} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[18] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[18] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[18] {Formula total_compensation} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1, total_compensation:  [3000.00-->] 4200.00  (+14 not shown)
......Department[17] {Update - Adjusting dept: total_salary} id: 17, name: Dept 1798851705371952000-32, budget: 100000.00, total_salary:  [3000.00-->] 4200.00  row: 0x10abb4c20  session: 0x10aa4ead0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,382 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4ead0, at=17:01:45.383, user=u2, request=POST /api/Order/)   										 - 2027-01-01 17:01:45,383 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4ead0, at=17:01:45.383, user=u2, request=POST /api/Order/)   										 - 2027-01-01 17:01:45,383 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4e7a0, at=17:01:45.386, user=u2, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,386 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 18, customer_name: Customer 1798851705385533000-35, amount: 800  row: 0x10abb4a60  session: 0x10aa4e7a0  ins_upd_dlt: ins, initial: ins - 2027-01-01 17:01:45,386 - logic_logger - INFO
....Employee[18] {Update - Adjusting employee: commission_total, order_count} commission_total:  [1200.00-->] 2000.00, order_count:  [1-->] 2  (+16 not shown)
....Employee[18] {Formula salary} salary:  [4200.00-->] 5000.00, commission_total:  [1200.00-->] 2000.00, order_count:  [1-->] 2  (+15 not shown)
....Employee[18] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [4200.00-->] 5000.00, commission_total:  [1200.00-->] 2000.00, order_count:  [1-->] 2  (+15 not shown)
....Employee[18] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [4200.00-->] 5000.00, commission_total:  [1200.00-->] 2000.00, order_count:  [1-->] 2  (+15 not shown)
....Employee[18] {Formula total_compensation} salary:  [4200.00-->] 5000.00, commission_total:  [1200.00-->] 2000.00, order_count:  [1-->] 2, total_compensation:  [4200.00-->] 5000.00  (+14 not shown)
......Department[17] {Update - Adjusting dept: total_salary} id: 17, name: Dept 1798851705371952000-32, budget: 100000.00, total_salary:  [4200.00-->] 5000.00  row: 0x10abb7bd0  session: 0x10aa4e7a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,387 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4e7a0, at=17:01:45.388, user=u2, request=POST /api/Order/)   										 - 2027-01-01 17:01:45,388 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4e7a0, at=17:01:45.388, user=u2, request=POST /api/Order/)   										 - 2027-01-01 17:01:45,388 - logic_logger - INFO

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
```
**Logic Log** in Scenario: Changing an Order amount adjusts commission (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4d6a0, at=17:01:45.405, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,405 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705404406000-37, dept_id: 18, type: commissioned, base_salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705404406000-37, dept_id: 18, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705404406000-37, dept_id: 18, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705404406000-37, dept_id: 18, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705404406000-37, dept_id: 18, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[18] {Update - Adjusting dept: total_salary} id: 18, name: Dept 1798851705401486000-36, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10abb5470  session: 0x10aa4d6a0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,406 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d6a0, at=17:01:45.406, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,406 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d6a0, at=17:01:45.407, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,407 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4e690, at=17:01:45.410, user=u2, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,410 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 19, customer_name: Customer 1798851705409346000-38, amount: 1200  row: 0x10aa87690  session: 0x10aa4e690  ins_upd_dlt: ins, initial: ins - 2027-01-01 17:01:45,410 - logic_logger - INFO
....Employee[19] {Update - Adjusting employee: commission_total, order_count} commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[19] {Formula salary} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[19] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[19] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[19] {Formula total_compensation} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1, total_compensation:  [3000.00-->] 4200.00  (+14 not shown)
......Department[18] {Update - Adjusting dept: total_salary} id: 18, name: Dept 1798851705401486000-36, budget: 100000.00, total_salary:  [3000.00-->] 4200.00  row: 0x10abb6c80  session: 0x10aa4e690  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,411 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4e690, at=17:01:45.412, user=u2, request=POST /api/Order/)   										 - 2027-01-01 17:01:45,412 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4e690, at=17:01:45.412, user=u2, request=POST /api/Order/)   										 - 2027-01-01 17:01:45,412 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4ee00, at=17:01:45.415, user=u2, request=PATCH /api/Order/5/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,415 - logic_logger - INFO
..Order[5] {Update - client} id: 5, employee_id: 19, customer_name: Customer 1798851705409346000-38, amount:  [1200.00-->] 1500  row: 0x10abb6eb0  session: 0x10aa4ee00  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,415 - logic_logger - INFO
....Employee[19] {Update - Adjusting employee: commission_total} commission_total:  [1200.00-->] 1500.00  (+17 not shown)
....Employee[19] {Formula salary} salary:  [4200.00-->] 4500.00, commission_total:  [1200.00-->] 1500.00  (+16 not shown)
....Employee[19] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [4200.00-->] 4500.00, commission_total:  [1200.00-->] 1500.00  (+16 not shown)
....Employee[19] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [4200.00-->] 4500.00, commission_total:  [1200.00-->] 1500.00  (+16 not shown)
....Employee[19] {Formula total_compensation} salary:  [4200.00-->] 4500.00, commission_total:  [1200.00-->] 1500.00, total_compensation:  [4200.00-->] 4500.00  (+15 not shown)
......Department[18] {Update - Adjusting dept: total_salary} id: 18, name: Dept 1798851705401486000-36, budget: 100000.00, total_salary:  [4200.00-->] 4500.00  row: 0x10abb65f0  session: 0x10aa4ee00  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,416 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4ee00, at=17:01:45.417, user=u2, request=PATCH /api/Order/5/)   										 - 2027-01-01 17:01:45,417 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4ee00, at=17:01:45.417, user=u2, request=PATCH /api/Order/5/)   										 - 2027-01-01 17:01:45,417 - logic_logger - INFO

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
```
**Logic Log** in Scenario: Deleting an Order reduces commission (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4de10, at=17:01:45.430, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,430 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705429377000-40, dept_id: 19, type: commissioned, base_salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705429377000-40, dept_id: 19, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705429377000-40, dept_id: 19, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705429377000-40, dept_id: 19, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705429377000-40, dept_id: 19, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[19] {Update - Adjusting dept: total_salary} id: 19, name: Dept 1798851705426516000-39, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10aa87930  session: 0x10aa4de10  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,431 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4de10, at=17:01:45.431, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,431 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4de10, at=17:01:45.432, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,432 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4ef10, at=17:01:45.435, user=u2, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,435 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 20, customer_name: Customer 1798851705434059000-41, amount: 1200  row: 0x10abb73f0  session: 0x10aa4ef10  ins_upd_dlt: ins, initial: ins - 2027-01-01 17:01:45,435 - logic_logger - INFO
....Employee[20] {Update - Adjusting employee: commission_total, order_count} commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[20] {Formula salary} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[20] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[20] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[20] {Formula total_compensation} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1, total_compensation:  [3000.00-->] 4200.00  (+14 not shown)
......Department[19] {Update - Adjusting dept: total_salary} id: 19, name: Dept 1798851705426516000-39, budget: 100000.00, total_salary:  [3000.00-->] 4200.00  row: 0x10abe1b00  session: 0x10aa4ef10  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,435 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4ef10, at=17:01:45.436, user=u2, request=POST /api/Order/)   										 - 2027-01-01 17:01:45,436 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4ef10, at=17:01:45.437, user=u2, request=POST /api/Order/)   										 - 2027-01-01 17:01:45,437 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4de10, at=17:01:45.439, user=u2, request=DELETE /api/Order/6/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,439 - logic_logger - INFO
..Order[6] {Delete - client} id: 6, employee_id: 20, customer_name: Customer 1798851705434059000-41, amount: 1200.00  row: 0x10abb4c90  session: 0x10aa4de10  ins_upd_dlt: dlt, initial: dlt - 2027-01-01 17:01:45,440 - logic_logger - INFO
....Employee[20] {Update - Adjusting employee: commission_total, order_count} commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0  (+16 not shown)
....Employee[20] {Formula salary} salary:  [4200.00-->] 3000.00, commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0  (+15 not shown)
....Employee[20] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [4200.00-->] 3000.00, commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0  (+15 not shown)
....Employee[20] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [4200.00-->] 3000.00, commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0  (+15 not shown)
....Employee[20] {Formula total_compensation} salary:  [4200.00-->] 3000.00, commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0, total_compensation:  [4200.00-->] 3000.00  (+14 not shown)
......Department[19] {Update - Adjusting dept: total_salary} id: 19, name: Dept 1798851705426516000-39, budget: 100000.00, total_salary:  [4200.00-->] 3000.00  row: 0x10abb4280  session: 0x10aa4de10  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,440 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4de10, at=17:01:45.441, user=u2, request=DELETE /api/Order/6/)   										 - 2027-01-01 17:01:45,441 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4de10, at=17:01:45.441, user=u2, request=DELETE /api/Order/6/)   										 - 2027-01-01 17:01:45,441 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Joining a union sets dues ✅ (0.03 s)
&emsp;  Scenario: Joining a union sets dues  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a Union with dues rate 1.5  
&emsp;&emsp;    And a hourly Employee is added with hours_worked=40,hourly_rate=50  
&emsp;&emsp;    When the Employee is changed with union_id=union  
&emsp;&emsp;    Then it is accepted  
&emsp;&emsp;    And the Employee union_dues is 60  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Joining a union sets dues
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Joining a union sets dues (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4caf0, at=17:01:45.460, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,460 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705458633000-44, dept_id: 20, type: hourly, hours_worked: 40.0, hourly_rate: 50.0  (+13 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705458633000-44, dept_id: 20, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705458633000-44, dept_id: 20, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705458633000-44, dept_id: 20, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705458633000-44, dept_id: 20, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+6 not shown)
....Department[20] {Update - Adjusting dept: total_salary} id: 20, name: Dept 1798851705452060000-42, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x10abb4fa0  session: 0x10aa4caf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,460 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4caf0, at=17:01:45.461, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,461 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4caf0, at=17:01:45.462, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,462 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4f020, at=17:01:45.467, user=u2, request=PATCH /api/Employee/21/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,467 - logic_logger - INFO
..Employee[21] {Update - client} union_id:  [None-->] 4  (+17 not shown)
..Employee[21] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'type', 'base_salary', 'commission_total', 'salary']]} union_id:  [None-->] 4  (+17 not shown)
..Employee[21] {Formula union_dues} union_id:  [None-->] 4, union_dues:  [0.00-->] 60.0  (+16 not shown)
..Employee[21] {Prune Formula: military_stipend [['service_years', 'military']]} union_id:  [None-->] 4, union_dues:  [0.00-->] 60.0  (+16 not shown)
..Employee[21] {Prune Formula: total_compensation [['salary', 'military_stipend']]} union_id:  [None-->] 4, union_dues:  [0.00-->] 60.0  (+16 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10aa4f020, at=17:01:45.469, user=u2, request=PATCH /api/Employee/21/)   										 - 2027-01-01 17:01:45,469 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4f020, at=17:01:45.470, user=u2, request=PATCH /api/Employee/21/)   										 - 2027-01-01 17:01:45,470 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Leaving the union sets dues to 0 ✅ (0.03 s)
&emsp;  Scenario: Leaving the union sets dues to 0  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a Union with dues rate 1.5  
&emsp;&emsp;    And a hourly Employee is added with hours_worked=40,hourly_rate=50,union_id=union  
&emsp;&emsp;    When the Employee is changed with union_id=none  
&emsp;&emsp;    Then it is accepted  
&emsp;&emsp;    And the Employee union_dues is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Leaving the union sets dues to 0
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Leaving the union sets dues to 0 (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4e470, at=17:01:45.498, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,498 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705496425000-47, dept_id: 21, type: hourly, hours_worked: 40.0, hourly_rate: 50.0, union_id: 5  (+12 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705496425000-47, dept_id: 21, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 5, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705496425000-47, dept_id: 21, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 5, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705496425000-47, dept_id: 21, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 5, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula union_dues} name: Emp 1798851705496425000-47, dept_id: 21, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 5, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705496425000-47, dept_id: 21, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 5, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+5 not shown)
....Department[21] {Update - Adjusting dept: total_salary} id: 21, name: Dept 1798851705485274000-45, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x10abb7ee0  session: 0x10aa4e470  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,499 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4e470, at=17:01:45.500, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,500 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4e470, at=17:01:45.500, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,500 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4d590, at=17:01:45.505, user=u2, request=PATCH /api/Employee/22/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,505 - logic_logger - INFO
..Employee[22] {Update - client} union_id:  [5-->] None  (+17 not shown)
..Employee[22] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'type', 'base_salary', 'commission_total', 'salary']]} union_id:  [5-->] None  (+17 not shown)
..Employee[22] {Formula union_dues} union_id:  [5-->] None, union_dues:  [60.00-->] 0  (+16 not shown)
..Employee[22] {Prune Formula: military_stipend [['service_years', 'military']]} union_id:  [5-->] None, union_dues:  [60.00-->] 0  (+16 not shown)
..Employee[22] {Prune Formula: total_compensation [['salary', 'military_stipend']]} union_id:  [5-->] None, union_dues:  [60.00-->] 0  (+16 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d590, at=17:01:45.506, user=u2, request=PATCH /api/Employee/22/)   										 - 2027-01-01 17:01:45,506 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d590, at=17:01:45.506, user=u2, request=PATCH /api/Employee/22/)   										 - 2027-01-01 17:01:45,506 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: A new union dues rate re-derives members' dues ✅ (0.02 s)
&emsp;  Scenario: A new union dues rate re-derives members' dues  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a Union with dues rate 1.5  
&emsp;&emsp;    And a hourly Employee is added with hours_worked=40,hourly_rate=50,union_id=union  
&emsp;&emsp;    When the Union dues rate is changed to 2  
&emsp;&emsp;    Then the Employee union_dues is 80  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: A new union dues rate re-derives members' dues
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: A new union dues rate re-derives members' dues (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4caf0, at=17:01:45.522, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,522 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705521224000-50, dept_id: 22, type: hourly, hours_worked: 40.0, hourly_rate: 50.0, union_id: 6  (+12 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705521224000-50, dept_id: 22, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 6, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705521224000-50, dept_id: 22, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 6, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705521224000-50, dept_id: 22, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 6, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula union_dues} name: Emp 1798851705521224000-50, dept_id: 22, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 6, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705521224000-50, dept_id: 22, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 6, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+5 not shown)
....Department[22] {Update - Adjusting dept: total_salary} id: 22, name: Dept 1798851705514905000-48, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x10abb7bd0  session: 0x10aa4caf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,523 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4caf0, at=17:01:45.524, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,524 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4caf0, at=17:01:45.524, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,524 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4ecf0, at=17:01:45.528, user=u2, request=PATCH /api/LaborUnion/6/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,528 - logic_logger - INFO
..LaborUnion[6] {Update - client} id: 6, name: Union 1798851705518127000-49, dues_rate:  [1.5-->] 2.0  row: 0x10abb7000  session: 0x10aa4ecf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,528 - logic_logger - INFO
....Employee[23] {Update - Cascading union.dues_rate (,...)}   (+18 not shown)
....Employee[23] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'type', 'base_salary', 'commission_total', 'salary']]}   (+18 not shown)
....Employee[23] {Formula union_dues} union_dues:  [60.00-->] 80.0  (+17 not shown)
....Employee[23] {Prune Formula: military_stipend [['service_years', 'military']]} union_dues:  [60.00-->] 80.0  (+17 not shown)
....Employee[23] {Prune Formula: total_compensation [['salary', 'military_stipend']]} union_dues:  [60.00-->] 80.0  (+17 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10aa4ecf0, at=17:01:45.529, user=u2, request=PATCH /api/LaborUnion/6/)   										 - 2027-01-01 17:01:45,529 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4ecf0, at=17:01:45.530, user=u2, request=PATCH /api/LaborUnion/6/)   										 - 2027-01-01 17:01:45,530 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an Order adjusts both Employees ✅ (0.04 s)
&emsp;  Scenario: Moving an Order adjusts both Employees  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a commissioned Employee is added with base_salary=3000  
&emsp;&emsp;    And an Order of 1200 is added for the Employee  
&emsp;&emsp;    And a commissioned Employee is added with base_salary=1000  
&emsp;&emsp;    When the Order is moved to the second Employee  
&emsp;&emsp;    Then Employee 1 commission_total is 0  
&emsp;&emsp;    And Employee 1 order_count is 0  
&emsp;&emsp;    And Employee 1 salary is 3000  
&emsp;&emsp;    And Employee 2 commission_total is 1200  
&emsp;&emsp;    And Employee 2 order_count is 1  
&emsp;&emsp;    And Employee 2 salary is 2200  
&emsp;&emsp;    And the Department total salary is 5200  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an Order adjusts both Employees
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
```
**Logic Log** in Scenario: Moving an Order adjusts both Employees (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4ead0, at=17:01:45.541, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,541 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705540073000-52, dept_id: 23, type: commissioned, base_salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705540073000-52, dept_id: 23, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705540073000-52, dept_id: 23, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705540073000-52, dept_id: 23, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705540073000-52, dept_id: 23, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[23] {Update - Adjusting dept: total_salary} id: 23, name: Dept 1798851705537085000-51, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10aa87af0  session: 0x10aa4ead0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,542 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4ead0, at=17:01:45.542, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,543 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4ead0, at=17:01:45.543, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,543 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4d7b0, at=17:01:45.546, user=u2, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,546 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 24, customer_name: Customer 1798851705545298000-53, amount: 1200  row: 0x10a88a9e0  session: 0x10aa4d7b0  ins_upd_dlt: ins, initial: ins - 2027-01-01 17:01:45,546 - logic_logger - INFO
....Employee[24] {Update - Adjusting employee: commission_total, order_count} commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[24] {Formula salary} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[24] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[24] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[24] {Formula total_compensation} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1, total_compensation:  [3000.00-->] 4200.00  (+14 not shown)
......Department[23] {Update - Adjusting dept: total_salary} id: 23, name: Dept 1798851705537085000-51, budget: 100000.00, total_salary:  [3000.00-->] 4200.00  row: 0x10aabd6a0  session: 0x10aa4d7b0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,547 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d7b0, at=17:01:45.548, user=u2, request=POST /api/Order/)   										 - 2027-01-01 17:01:45,548 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d7b0, at=17:01:45.548, user=u2, request=POST /api/Order/)   										 - 2027-01-01 17:01:45,548 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4ecf0, at=17:01:45.551, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,551 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705550186000-54, dept_id: 23, type: commissioned, base_salary: 1000  (+14 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705550186000-54, dept_id: 23, type: commissioned, salary: 0, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705550186000-54, dept_id: 23, type: commissioned, salary: 0, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705550186000-54, dept_id: 23, type: commissioned, salary: 1000, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705550186000-54, dept_id: 23, type: commissioned, salary: 1000, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 1000  (+7 not shown)
....Department[23] {Update - Adjusting dept: total_salary} id: 23, name: Dept 1798851705537085000-51, budget: 100000.00, total_salary:  [4200.00-->] 5200.00  row: 0x10aabc1a0  session: 0x10aa4ecf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,552 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4ecf0, at=17:01:45.552, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,552 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4ecf0, at=17:01:45.553, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,553 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4caf0, at=17:01:45.556, user=u2, request=PATCH /api/Order/7/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,556 - logic_logger - INFO
..Order[7] {Update - client} id: 7, employee_id:  [24-->] 25, customer_name: Customer 1798851705545298000-53, amount: 1200.00  row: 0x10abb7770  session: 0x10aa4caf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,556 - logic_logger - INFO
....Employee[25] {Update - Adjusting employee: commission_total, commission_total, order_count, order_count} commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[25] {Formula salary} salary:  [1000.00-->] 2200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[25] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [1000.00-->] 2200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[25] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [1000.00-->] 2200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[25] {Formula total_compensation} salary:  [1000.00-->] 2200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1, total_compensation:  [1000.00-->] 2200.00  (+14 not shown)
......Department[23] {Update - Adjusting dept: total_salary} id: 23, name: Dept 1798851705537085000-51, budget: 100000.00, total_salary:  [5200.00-->] 6400.00  row: 0x10abb6ac0  session: 0x10aa4caf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,557 - logic_logger - INFO
....Employee[24] {Update - Adjusting Old employee} commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0  (+16 not shown)
....Employee[24] {Formula salary} salary:  [4200.00-->] 3000.00, commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0  (+15 not shown)
....Employee[24] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [4200.00-->] 3000.00, commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0  (+15 not shown)
....Employee[24] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [4200.00-->] 3000.00, commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0  (+15 not shown)
....Employee[24] {Formula total_compensation} salary:  [4200.00-->] 3000.00, commission_total:  [1200.00-->] 0.00, order_count:  [1-->] 0, total_compensation:  [4200.00-->] 3000.00  (+14 not shown)
......Department[23] {Update - Adjusting dept: total_salary} id: 23, name: Dept 1798851705537085000-51, budget: 100000.00, total_salary:  [6400.00-->] 5200.00  row: 0x10abb6ac0  session: 0x10aa4caf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,558 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4caf0, at=17:01:45.559, user=u2, request=PATCH /api/Order/7/)   										 - 2027-01-01 17:01:45,559 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4caf0, at=17:01:45.559, user=u2, request=PATCH /api/Order/7/)   										 - 2027-01-01 17:01:45,559 - logic_logger - INFO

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Salaried salary is entered (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4ecf0, at=17:01:45.583, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,583 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705582059000-56, dept_id: 24, type: salaried, salary: 6000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705582059000-56, dept_id: 24, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705582059000-56, dept_id: 24, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705582059000-56, dept_id: 24, type: salaried, salary: 6000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 6000  (+8 not shown)
....Department[24] {Update - Adjusting dept: total_salary} id: 24, name: Dept 1798851705579126000-55, budget: 100000.00, total_salary:  [0.00-->] 6000.00  row: 0x10abb6c80  session: 0x10aa4ecf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,583 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4ecf0, at=17:01:45.584, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,584 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4ecf0, at=17:01:45.584, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,584 - logic_logger - INFO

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
    3. Constraint Employee.valid_type  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    6. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Unknown type is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4d040, at=17:01:45.595, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,595 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705594477000-58, dept_id: 25, type: contractor, salary: 1000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705594477000-58, dept_id: 25, type: contractor, salary: 1000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705594477000-58, dept_id: 25, type: contractor, salary: 1000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705594477000-58, dept_id: 25, type: contractor, salary: 1000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 1000  (+8 not shown)
....Department[25] {Update - Adjusting dept: total_salary} id: 25, name: Dept 1798851705591496000-57, budget: 100000.00, total_salary:  [0.00-->] 1000.00  row: 0x10abb7af0  session: 0x10aa4d040  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,596 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.valid_type): Employee type must be salaried, hourly or commissioned, not contractor} name: Emp 1798851705594477000-58, dept_id: 25, type: contractor, salary: 1000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 1000  (+8 not shown)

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Constraint Employee.hourly_columns  
    6. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Salaried employee with an hourly rate is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4e8b0, at=17:01:45.605, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,605 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705604290000-60, dept_id: 26, type: salaried, salary: 3000, hourly_rate: 50.0  (+13 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705604290000-60, dept_id: 26, type: salaried, salary: 3000, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705604290000-60, dept_id: 26, type: salaried, salary: 3000, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705604290000-60, dept_id: 26, type: salaried, salary: 3000, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[26] {Update - Adjusting dept: total_salary} id: 26, name: Dept 1798851705601126000-59, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10aa872a0  session: 0x10aa4e8b0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,606 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.hourly_columns): Only hourly employees have hours worked and an hourly rate} name: Emp 1798851705604290000-60, dept_id: 26, type: salaried, salary: 3000, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing type keeps hourly columns is rejected ✅ (0.01 s)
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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Constraint Employee.hourly_columns  
```
**Logic Log** in Scenario: Changing type keeps hourly columns is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4ecf0, at=17:01:45.615, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,615 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705613868000-62, dept_id: 27, type: hourly, hours_worked: 40.0, hourly_rate: 50.0  (+13 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705613868000-62, dept_id: 27, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705613868000-62, dept_id: 27, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705613868000-62, dept_id: 27, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705613868000-62, dept_id: 27, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+6 not shown)
....Department[27] {Update - Adjusting dept: total_salary} id: 27, name: Dept 1798851705610798000-61, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x10aa87b60  session: 0x10aa4ecf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,615 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4ecf0, at=17:01:45.616, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,616 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4ecf0, at=17:01:45.616, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,616 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4caf0, at=17:01:45.620, user=u2, request=PATCH /api/Employee/27/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,620 - logic_logger - INFO
..Employee[27] {Update - client} type:  [hourly-->] salaried, salary:  [2000.00-->] 3000  (+16 not shown)
..Employee[27] {Prune Formula: military_stipend [['service_years', 'military']]} type:  [hourly-->] salaried, salary:  [2000.00-->] 3000  (+16 not shown)
..Employee[27] {Formula total_compensation} type:  [hourly-->] salaried, salary:  [2000.00-->] 3000, total_compensation:  [2000.00-->] 3000  (+15 not shown)
....Department[27] {Update - Adjusting dept: total_salary} id: 27, name: Dept 1798851705610798000-61, budget: 100000.00, total_salary:  [2000.00-->] 3000.00  row: 0x10abb4520  session: 0x10aa4caf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,621 - logic_logger - INFO
..Employee[27] {Constraint Failure (Employee.hourly_columns): Only hourly employees have hours worked and an hourly rate} type:  [hourly-->] salaried, salary:  [2000.00-->] 3000, total_compensation:  [2000.00-->] 3000  (+15 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Salaried employee with a union is rejected ✅ (0.01 s)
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
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    6. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Salaried employee with a union is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4dae0, at=17:01:45.632, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,632 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705631485000-65, dept_id: 28, type: salaried, salary: 3000, union_id: 7  (+13 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705631485000-65, dept_id: 28, type: salaried, salary: 3000, union_id: 7, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705631485000-65, dept_id: 28, type: salaried, salary: 3000, union_id: 7, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705631485000-65, dept_id: 28, type: salaried, salary: 3000, union_id: 7, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[28] {Update - Adjusting dept: total_salary} id: 28, name: Dept 1798851705625744000-63, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10abb7bd0  session: 0x10aa4dae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,633 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.union_hourly_only): Only hourly employees may have a union} name: Emp 1798851705631485000-65, dept_id: 28, type: salaried, salary: 3000, union_id: 7, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Constraint Employee.base_salary_commissioned_only  
```
**Logic Log** in Scenario: Hourly employee with a base salary is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4d9d0, at=17:01:45.642, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,642 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705640986000-67, dept_id: 29, type: hourly, hours_worked: 40.0, hourly_rate: 50.0, base_salary: 1000  (+12 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705640986000-67, dept_id: 29, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705640986000-67, dept_id: 29, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705640986000-67, dept_id: 29, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705640986000-67, dept_id: 29, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+5 not shown)
....Department[29] {Update - Adjusting dept: total_salary} id: 29, name: Dept 1798851705637889000-66, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x10aabc130  session: 0x10aa4d9d0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,642 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.base_salary_commissioned_only): Only commissioned employees have a base salary} name: Emp 1798851705640986000-67, dept_id: 29, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+5 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order for an hourly employee is rejected ✅ (0.01 s)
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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
    8. Constraint Employee.orders_commissioned_only  
```
**Logic Log** in Scenario: Order for an hourly employee is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4dbf0, at=17:01:45.651, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,651 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705650364000-69, dept_id: 30, type: hourly, hours_worked: 40.0, hourly_rate: 50.0  (+13 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705650364000-69, dept_id: 30, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705650364000-69, dept_id: 30, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705650364000-69, dept_id: 30, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705650364000-69, dept_id: 30, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+6 not shown)
....Department[30] {Update - Adjusting dept: total_salary} id: 30, name: Dept 1798851705647425000-68, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x10aa87a80  session: 0x10aa4dbf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,652 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4dbf0, at=17:01:45.652, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,653 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4dbf0, at=17:01:45.653, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,653 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4d370, at=17:01:45.656, user=u2, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,656 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 28, customer_name: Customer 1798851705655468000-70, amount: 500  row: 0x10aa87c40  session: 0x10aa4d370  ins_upd_dlt: ins, initial: ins - 2027-01-01 17:01:45,656 - logic_logger - INFO
....Employee[28] {Update - Adjusting employee: commission_total, order_count} commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[28] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[28] {Prune Formula: military_stipend [['service_years', 'military']]} commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[28] {Prune Formula: total_compensation [['salary', 'military_stipend']]} commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[28] {Constraint Failure (Employee.orders_commissioned_only): Only commissioned employees may have Orders} commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1  (+16 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing a commissioned employee with Orders to salaried is rejected ✅ (0.02 s)
&emsp;  Scenario: Changing a commissioned employee with Orders to salaried is rejected  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a commissioned Employee is added with base_salary=3000  
&emsp;&emsp;    And an Order of 1200 is added for the Employee  
&emsp;&emsp;    When the Employee is changed with Type=salaried,base_salary=none  
&emsp;&emsp;    Then it is rejected with "Only commissioned employees may have Orders"  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing a commissioned employee with Orders to salaried is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
    8. Constraint Employee.orders_commissioned_only  
```
**Logic Log** in Scenario: Changing a commissioned employee with Orders to salaried is rejected (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4ee00, at=17:01:45.665, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,665 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705664751000-72, dept_id: 31, type: commissioned, base_salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705664751000-72, dept_id: 31, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705664751000-72, dept_id: 31, type: commissioned, salary: 0, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705664751000-72, dept_id: 31, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705664751000-72, dept_id: 31, type: commissioned, salary: 3000, union_dues: 0, base_salary: 3000, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[31] {Update - Adjusting dept: total_salary} id: 31, name: Dept 1798851705661905000-71, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10abb6120  session: 0x10aa4ee00  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,666 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4ee00, at=17:01:45.667, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,667 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4ee00, at=17:01:45.667, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,667 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4e140, at=17:01:45.671, user=u2, request=POST /api/Order/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,671 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 29, customer_name: Customer 1798851705669829000-73, amount: 1200  row: 0x10abb6f90  session: 0x10aa4e140  ins_upd_dlt: ins, initial: ins - 2027-01-01 17:01:45,671 - logic_logger - INFO
....Employee[29] {Update - Adjusting employee: commission_total, order_count} commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+16 not shown)
....Employee[29] {Formula salary} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[29] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[29] {Prune Formula: military_stipend [['service_years', 'military']]} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1  (+15 not shown)
....Employee[29] {Formula total_compensation} salary:  [3000.00-->] 4200.00, commission_total:  [0.00-->] 1200.00, order_count:  [0-->] 1, total_compensation:  [3000.00-->] 4200.00  (+14 not shown)
......Department[31] {Update - Adjusting dept: total_salary} id: 31, name: Dept 1798851705661905000-71, budget: 100000.00, total_salary:  [3000.00-->] 4200.00  row: 0x10abb66d0  session: 0x10aa4e140  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,672 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4e140, at=17:01:45.672, user=u2, request=POST /api/Order/)   										 - 2027-01-01 17:01:45,672 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4e140, at=17:01:45.673, user=u2, request=POST /api/Order/)   										 - 2027-01-01 17:01:45,673 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4ef10, at=17:01:45.676, user=u2, request=PATCH /api/Employee/29/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,676 - logic_logger - INFO
..Employee[29] {Update - client} type:  [commissioned-->] salaried, base_salary:  [3000.00-->] None  (+16 not shown)
..Employee[29] {Prune Formula: military_stipend [['service_years', 'military']]} type:  [commissioned-->] salaried, base_salary:  [3000.00-->] None  (+16 not shown)
..Employee[29] {Prune Formula: total_compensation [['salary', 'military_stipend']]} type:  [commissioned-->] salaried, base_salary:  [3000.00-->] None  (+16 not shown)
..Employee[29] {Constraint Failure (Employee.orders_commissioned_only): Only commissioned employees may have Orders} type:  [commissioned-->] salaried, base_salary:  [3000.00-->] None  (+16 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Changing a union member to salaried is rejected ✅ (0.02 s)
&emsp;  Scenario: Changing a union member to salaried is rejected  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a Union with dues rate 1.5  
&emsp;&emsp;    And a hourly Employee is added with hours_worked=40,hourly_rate=50,union_id=union  
&emsp;&emsp;    When the Employee is changed with Type=salaried,hours_worked=none,hourly_rate=none  
&emsp;&emsp;    Then it is rejected with "Only hourly employees may have a union"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Changing a union member to salaried is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
    6. Constraint Employee.union_hourly_only  
```
**Logic Log** in Scenario: Changing a union member to salaried is rejected (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4ecf0, at=17:01:45.688, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,688 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705687310000-76, dept_id: 32, type: hourly, hours_worked: 40.0, hourly_rate: 50.0, union_id: 8  (+12 not shown)
..Employee[None] {server_defaults: salary union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705687310000-76, dept_id: 32, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 8, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705687310000-76, dept_id: 32, type: hourly, salary: 0, hours_worked: 40.0, hourly_rate: 50.0, union_id: 8, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula salary} name: Emp 1798851705687310000-76, dept_id: 32, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 8, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula union_dues} name: Emp 1798851705687310000-76, dept_id: 32, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 8, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705687310000-76, dept_id: 32, type: hourly, salary: 2000.00, hours_worked: 40.0, hourly_rate: 50.0, union_id: 8, union_dues: 60.0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 2000.00  (+5 not shown)
....Department[32] {Update - Adjusting dept: total_salary} id: 32, name: Dept 1798851705681578000-74, budget: 100000.00, total_salary:  [0.00-->] 2000.00  row: 0x10aa87a10  session: 0x10aa4ecf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,689 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4ecf0, at=17:01:45.690, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,690 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4ecf0, at=17:01:45.690, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,690 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4d260, at=17:01:45.694, user=u2, request=PATCH /api/Employee/30/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,694 - logic_logger - INFO
..Employee[30] {Update - client} type:  [hourly-->] salaried, hours_worked:  [40.0-->] None, hourly_rate:  [50.0-->] None  (+15 not shown)
..Employee[30] {Formula union_dues} type:  [hourly-->] salaried, hours_worked:  [40.0-->] None, hourly_rate:  [50.0-->] None, union_dues:  [60.00-->] 0  (+14 not shown)
..Employee[30] {Prune Formula: military_stipend [['service_years', 'military']]} type:  [hourly-->] salaried, hours_worked:  [40.0-->] None, hourly_rate:  [50.0-->] None, union_dues:  [60.00-->] 0  (+14 not shown)
..Employee[30] {Prune Formula: total_compensation [['salary', 'military_stipend']]} type:  [hourly-->] salaried, hours_worked:  [40.0-->] None, hourly_rate:  [50.0-->] None, union_dues:  [60.00-->] 0  (+14 not shown)
..Employee[30] {Constraint Failure (Employee.union_hourly_only): Only hourly employees may have a union} type:  [hourly-->] salaried, hours_worked:  [40.0-->] None, hourly_rate:  [50.0-->] None, union_dues:  [60.00-->] 0  (+14 not shown)

```
</details>

&nbsp;
&nbsp;

### Feature: Military Compensation  

&nbsp;
&nbsp;

#### Scenario: Military stipend is years times the rate ✅ (0.01 s)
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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Military stipend is years times the rate (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4df20, at=17:01:45.703, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,703 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705701886000-78, dept_id: 33, type: salaried, salary: 3000, military: yes, branch: Navy, rank: Lieutenant, service_years: 4  (+10 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } name: Emp 1798851705701886000-78, dept_id: 33, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Navy, rank: Lieutenant, service_years: 4, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705701886000-78, dept_id: 33, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Navy, rank: Lieutenant, service_years: 4, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula military_stipend} name: Emp 1798851705701886000-78, dept_id: 33, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Navy, rank: Lieutenant, service_years: 4, military_stipend: 400.00, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705701886000-78, dept_id: 33, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Navy, rank: Lieutenant, service_years: 4, military_stipend: 400.00, total_compensation: 3400.00  (+5 not shown)
....Department[33] {Update - Adjusting dept: total_salary} id: 33, name: Dept 1798851705698799000-77, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10abb7380  session: 0x10aa4df20  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,703 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4df20, at=17:01:45.704, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,704 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4df20, at=17:01:45.704, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,704 - logic_logger - INFO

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Changing service years re-derives the stipend (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4dae0, at=17:01:45.718, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,718 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705716950000-80, dept_id: 34, type: salaried, salary: 3000, military: yes, branch: Army, rank: Sergeant, service_years: 4  (+10 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } name: Emp 1798851705716950000-80, dept_id: 34, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Sergeant, service_years: 4, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705716950000-80, dept_id: 34, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Sergeant, service_years: 4, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula military_stipend} name: Emp 1798851705716950000-80, dept_id: 34, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Sergeant, service_years: 4, military_stipend: 400.00, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705716950000-80, dept_id: 34, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Sergeant, service_years: 4, military_stipend: 400.00, total_compensation: 3400.00  (+5 not shown)
....Department[34] {Update - Adjusting dept: total_salary} id: 34, name: Dept 1798851705714068000-79, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10abb6660  session: 0x10aa4dae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,719 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4dae0, at=17:01:45.719, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,719 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4dae0, at=17:01:45.720, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,720 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4d9d0, at=17:01:45.724, user=u2, request=PATCH /api/Employee/32/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,724 - logic_logger - INFO
..Employee[32] {Update - client} service_years:  [4-->] 6  (+17 not shown)
..Employee[32] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'type', 'base_salary', 'commission_total', 'salary']]} service_years:  [4-->] 6  (+17 not shown)
..Employee[32] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} service_years:  [4-->] 6  (+17 not shown)
..Employee[32] {Formula military_stipend} service_years:  [4-->] 6, military_stipend:  [400.00-->] 600.00  (+16 not shown)
..Employee[32] {Formula total_compensation} service_years:  [4-->] 6, military_stipend:  [400.00-->] 600.00, total_compensation:  [3400.00-->] 3600.00  (+15 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10aa4d9d0, at=17:01:45.725, user=u2, request=PATCH /api/Employee/32/)   										 - 2027-01-01 17:01:45,725 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4d9d0, at=17:01:45.725, user=u2, request=PATCH /api/Employee/32/)   										 - 2027-01-01 17:01:45,725 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Leaving military status clears the stipend ✅ (0.02 s)
&emsp;  Scenario: Leaving military status clears the stipend  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    And a salaried Employee is added with salary=3000,military=yes,branch=Army,rank=Sergeant,service_years=2  
&emsp;&emsp;    When the Employee is changed with military=no,branch=none,rank=none,service_years=none  
&emsp;&emsp;    Then it is accepted  
&emsp;&emsp;    And the Employee military_stipend is 0  
&emsp;&emsp;    And the Employee total_compensation is 3000  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Leaving military status clears the stipend
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Leaving military status clears the stipend (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4dae0, at=17:01:45.739, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,739 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705737914000-82, dept_id: 35, type: salaried, salary: 3000, military: yes, branch: Army, rank: Sergeant, service_years: 2  (+10 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } name: Emp 1798851705737914000-82, dept_id: 35, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Sergeant, service_years: 2, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705737914000-82, dept_id: 35, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Sergeant, service_years: 2, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula military_stipend} name: Emp 1798851705737914000-82, dept_id: 35, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Sergeant, service_years: 2, military_stipend: 200.00, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705737914000-82, dept_id: 35, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Sergeant, service_years: 2, military_stipend: 200.00, total_compensation: 3200.00  (+5 not shown)
....Department[35] {Update - Adjusting dept: total_salary} id: 35, name: Dept 1798851705734908000-81, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10aa87930  session: 0x10aa4dae0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,739 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4dae0, at=17:01:45.740, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,740 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4dae0, at=17:01:45.741, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,741 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10aa4df20, at=17:01:45.745, user=u2, request=PATCH /api/Employee/33/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,745 - logic_logger - INFO
..Employee[33] {Update - client} military:  [yes-->] no, branch:  [Army-->] None, rank:  [Sergeant-->] None, service_years:  [2-->] None  (+14 not shown)
..Employee[33] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'type', 'base_salary', 'commission_total', 'salary']]} military:  [yes-->] no, branch:  [Army-->] None, rank:  [Sergeant-->] None, service_years:  [2-->] None  (+14 not shown)
..Employee[33] {Prune Formula: union_dues [['hours_worked', 'union.dues_rate', 'type', 'union_id']]} military:  [yes-->] no, branch:  [Army-->] None, rank:  [Sergeant-->] None, service_years:  [2-->] None  (+14 not shown)
..Employee[33] {Formula military_stipend} military:  [yes-->] no, branch:  [Army-->] None, rank:  [Sergeant-->] None, service_years:  [2-->] None, military_stipend:  [200.00-->] 0  (+13 not shown)
..Employee[33] {Formula total_compensation} military:  [yes-->] no, branch:  [Army-->] None, rank:  [Sergeant-->] None, service_years:  [2-->] None, military_stipend:  [200.00-->] 0, total_compensation:  [3200.00-->] 3000.00  (+12 not shown)
Logic Phase:		COMMIT LOGIC		(session=0x10aa4df20, at=17:01:45.745, user=u2, request=PATCH /api/Employee/33/)   										 - 2027-01-01 17:01:45,745 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4df20, at=17:01:45.746, user=u2, request=PATCH /api/Employee/33/)   										 - 2027-01-01 17:01:45,746 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Non-military employee has no stipend ✅ (0.01 s)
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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Non-military employee has no stipend (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4df20, at=17:01:45.760, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,760 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705758870000-84, dept_id: 36, type: salaried, salary: 3000  (+14 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705758870000-84, dept_id: 36, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705758870000-84, dept_id: 36, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705758870000-84, dept_id: 36, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, military_stipend: 0, total_compensation: 3000  (+8 not shown)
....Department[36] {Update - Adjusting dept: total_salary} id: 36, name: Dept 1798851705755612000-83, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10abb6900  session: 0x10aa4df20  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,760 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10aa4df20, at=17:01:45.761, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,761 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10aa4df20, at=17:01:45.761, user=u2, request=POST /api/Employee/)   										 - 2027-01-01 17:01:45,761 - logic_logger - INFO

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
    2. Constraint Employee.valid_military  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    5. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    6. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Military flag must be yes or no (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4d7b0, at=17:01:45.774, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,774 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705773718000-86, dept_id: 37, type: salaried, salary: 3000, military: maybe  (+13 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } name: Emp 1798851705773718000-86, dept_id: 37, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: maybe, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705773718000-86, dept_id: 37, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: maybe, military_stipend: 0, total_compensation: 0  (+8 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705773718000-86, dept_id: 37, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: maybe, military_stipend: 0, total_compensation: 3000  (+8 not shown)
....Department[37] {Update - Adjusting dept: total_salary} id: 37, name: Dept 1798851705770830000-85, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10abb4520  session: 0x10aa4d7b0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,775 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.valid_military): Military must be yes or no, not maybe} name: Emp 1798851705773718000-86, dept_id: 37, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: maybe, military_stipend: 0, total_compensation: 3000  (+8 not shown)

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Constraint Employee.military_columns  
    6. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Non-military employee with a branch is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4e690, at=17:01:45.784, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,784 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705783160000-88, dept_id: 38, type: salaried, salary: 3000, branch: Navy  (+13 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military military_stipend total_compensation } name: Emp 1798851705783160000-88, dept_id: 38, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, branch: Navy, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705783160000-88, dept_id: 38, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, branch: Navy, military_stipend: 0, total_compensation: 0  (+7 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705783160000-88, dept_id: 38, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, branch: Navy, military_stipend: 0, total_compensation: 3000  (+7 not shown)
....Department[38] {Update - Adjusting dept: total_salary} id: 38, name: Dept 1798851705780209000-87, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10aa87ee0  session: 0x10aa4e690  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,785 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.military_columns): Only military employees have a branch, rank and service years} name: Emp 1798851705783160000-88, dept_id: 38, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: no, branch: Navy, military_stipend: 0, total_compensation: 3000  (+7 not shown)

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
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Constraint Employee.valid_branch  
    6. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Unknown branch is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4d150, at=17:01:45.794, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,794 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705792938000-90, dept_id: 39, type: salaried, salary: 3000, military: yes, branch: Space, rank: Captain, service_years: 2  (+10 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } name: Emp 1798851705792938000-90, dept_id: 39, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Space, rank: Captain, service_years: 2, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705792938000-90, dept_id: 39, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Space, rank: Captain, service_years: 2, military_stipend: 0, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula military_stipend} name: Emp 1798851705792938000-90, dept_id: 39, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Space, rank: Captain, service_years: 2, military_stipend: 200.00, total_compensation: 0  (+5 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705792938000-90, dept_id: 39, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Space, rank: Captain, service_years: 2, military_stipend: 200.00, total_compensation: 3200.00  (+5 not shown)
....Department[39] {Update - Adjusting dept: total_salary} id: 39, name: Dept 1798851705789767000-89, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10aa87000  session: 0x10aa4d150  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,794 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.valid_branch): Branch must be Army, Navy, Air Force, Marines or Coast Guard, not Space} name: Emp 1798851705792938000-90, dept_id: 39, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, branch: Space, rank: Captain, service_years: 2, military_stipend: 200.00, total_compensation: 3200.00  (+5 not shown)

```
</details>

&nbsp;
&nbsp;

#### Scenario: Military employee without a branch is rejected ✅ (0.01 s)
&emsp;  Scenario: Military employee without a branch is rejected  
&emsp;&emsp;    Given logged in as u2  
&emsp;&emsp;    And a Department with budget 100000  
&emsp;&emsp;    When a salaried Employee is added with salary=3000,military=yes,rank=Captain,service_years=2  
&emsp;&emsp;    Then it is rejected with "Branch must be"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Military employee without a branch is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.salary as Formula (1): <function>  
    3. Derive Employee.total_compensation as Formula (4): Rule.formula(derive=models.Employee.total_compens [...]  
    4. Derive Employee.union_dues as Formula (2): Rule.formula(derive=models.Employee.union_dues, a [...]  
    5. Constraint Employee.valid_branch  
    6. Derive Employee.military_stipend as Formula (3): Rule.formula(derive=models.Employee.military_stip [...]  
```
**Logic Log** in Scenario: Military employee without a branch is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10aa4ecf0, at=17:01:45.804, user=u2, request=POST /api/Employee/) (sqlalchemy before_flush)			 - 2027-01-01 17:01:45,804 - logic_logger - INFO
..Employee[None] {Insert - client} name: Emp 1798851705803435000-92, dept_id: 40, type: salaried, salary: 3000, military: yes, rank: Captain, service_years: 2  (+11 not shown)
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } name: Emp 1798851705803435000-92, dept_id: 40, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, rank: Captain, service_years: 2, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {server aggregate_defaults: commission_total order_count } name: Emp 1798851705803435000-92, dept_id: 40, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, rank: Captain, service_years: 2, military_stipend: 0, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula military_stipend} name: Emp 1798851705803435000-92, dept_id: 40, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, rank: Captain, service_years: 2, military_stipend: 200.00, total_compensation: 0  (+6 not shown)
..Employee[None] {Formula total_compensation} name: Emp 1798851705803435000-92, dept_id: 40, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, rank: Captain, service_years: 2, military_stipend: 200.00, total_compensation: 3200.00  (+6 not shown)
....Department[40] {Update - Adjusting dept: total_salary} id: 40, name: Dept 1798851705800340000-91, budget: 100000.00, total_salary:  [0.00-->] 3000.00  row: 0x10aa87380  session: 0x10aa4ecf0  ins_upd_dlt: upd, initial: upd - 2027-01-01 17:01:45,805 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee.valid_branch): Branch must be Army, Navy, Air Force, Marines or Coast Guard, not None} name: Emp 1798851705803435000-92, dept_id: 40, type: salaried, salary: 3000, union_dues: 0, commission_total: 0, order_count: 0, military: yes, rank: Captain, service_years: 2, military_stipend: 200.00, total_compensation: 3200.00  (+6 not shown)

```
</details>

&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/samples/data_modeling/demo_emp_types/test/api_logic_server_behave/behave_run.py completed at January 01, 2027 17:01:45  
Behave run time: 0.844 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | January 01, 2027 17:02 |
| Generator | `requirements_traceability_report.py` 2.45 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 327c8cc6bec2) |
| Tests last ran | January 01, 2027 17:01 |
| Project | demo_emp_types |
| Project created | December 30, 2026 21:51:10 |
| Requirement files read | `docs/requirements/department_budget/requirements.md` (sha256 a2d9e925)<br>`docs/requirements/employee_pay/requirements.md` (sha256 bcef22bb)<br>`docs/requirements/military_compensation/requirements.md` (sha256 bd32af9a) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

