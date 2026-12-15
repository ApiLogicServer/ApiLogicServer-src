# Requirements Traceability Report (RTR)

*Unlike most requirements documents, this one is derived from the running system, so it cannot drift from what the system does. That is possible because the logic is rules, not code: declarations you can read, enforced on every update. Each requirement is shown with the rules that implement it and the tests that prove it.*


**Project:** demo_emp_types &nbsp;|&nbsp; **Generated:** December 15, 2026 09:44 &nbsp;|&nbsp; **Rules:** 18 &nbsp;|&nbsp; **Test scenarios:** 38 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.41

**Last test run:** December 15, 2026 07:26, took 0.52 s (2h 18m before this report; test results and logic logs below are from that run)


&nbsp;
&nbsp;

## At a Glance


&nbsp;

### Executive Summary

**✅ all 5 requirements implemented; all tested; all 38 scenarios pass.**

| Item | Status |
|---|---|
| Last test run | ✅ 38 passed, 0 failed (December 15, 2026 07:26, 2h 18m ago); took 0.52 s |
| Rules | 18 (11 declarative, 6 Python functions, 1 Python event) |
| Rule coverage | 17 of 18 rules ran in tests; 1 cannot be checked from the log (see [Rule coverage by tests](#rule-coverage-by-tests)) |
| AI judgment calls | **7 to review** 🔴, 9 FYI 🟡: the assumptions the AI made beyond the requirements ([ad-libs.md](ad-libs.md)) |
| Security | not enabled; 10 roles, 0 row-level grants |

_Status: ✅ every requirement is implemented and tested, all scenarios pass, and the results are current. ⚠ a requirement is untested or unimplemented, there is no test run, or files changed since the last run. ❌ a scenario failed. This reports what was traced and tested, not that the system is correct._

**About this project** _(from [readme_standard.md](../../readme_standard.md))_

This is a Department and Employee system with two independent classification axes on one Employee table: employment type (salaried, hourly, commissioned) and military status. Eighteen declarative rules derive each employee's salary by type, union dues, commission totals, military stipend and total compensation, roll salaries up to the department, and enforce the department budget, the weekly cap for hourly pay, and which employee types may have a union or orders. Two constants (the hourly cap and the stipend per year of service) live in `sys_config`.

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
| Requirements | 5 |
| Implemented (at least one file) | 5 of 5 |
| Tested (at least one scenario) | 5 of 5 |
| Implementation not traced to a requirement | `security/declare_security.py` |
| Tests not traced to a requirement | none |
| Test results (last run) | ✅ 38 passed, 0 failed; took 0.52 s |
| Scenarios with a logic log | 38 of 38 |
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
<summary>Show the matrix: 5 requirements, the files that implement them, and their tests</summary>

| Requirement | Implemented by | Rules | Tests |
|---|---|---|---|
| Commissioned Employees | [logic/logic_discovery/commissioned_employees.py](../../logic/logic_discovery/commissioned_employees.py) | 4 | ✅ 7 scenarios: 7 passed |
| Department Budget | [logic/logic_discovery/department_budget.py](../../logic/logic_discovery/department_budget.py) | 2 | ✅ 6 scenarios: 6 passed |
| Employee Types | [logic/logic_discovery/employee_types.py](../../logic/logic_discovery/employee_types.py) | 2 | ✅ 7 scenarios: 7 passed |
| Hourly Employees | [logic/logic_discovery/hourly_employees.py](../../logic/logic_discovery/hourly_employees.py) | 4 | ✅ 10 scenarios: 10 passed |
| Military Employees | [logic/logic_discovery/military_employees.py](../../logic/logic_discovery/military_employees.py) | 5 | ✅ 8 scenarios: 8 passed |

</details>



&nbsp;

### Rule coverage by tests

**17 of 18 rules** shown running in a test's logic log.


<details markdown>
<summary>Show each rule, its requirement, and the scenarios where it ran</summary>

| Rule | Requirement | Seen in |
|---|---|---|
| `Employee.commission_total = sum(Order.amount)` | Commissioned Employees | 6: Order raises commission_total and order_count; Order amount change adjusts commission_total; Deleting an order lowers commission_total and order_count; +3 more |
| `Employee.order_count = count(Order)` | Commissioned Employees | 6: Order raises commission_total and order_count; Order amount change adjusts commission_total; Deleting an order lowers commission_total and order_count; +3 more |
| `Employee: type == 'commissioned' or order_count == 0` | Commissioned Employees | 9: Salaried employee may not have orders; Hourly employee may not have base_salary; Unknown employee type is rejected; +6 more |
| `Employee: type == 'commissioned' or base_salary is None` | Commissioned Employees | 9: Salaried employee may not have orders; Hourly employee may not have base_salary; Unknown employee type is rejected; +6 more |
| `Department.total_salary = sum(Employee.salary)` | Department Budget | 38: Order raises commission_total and order_count; Order amount change adjusts commission_total; Deleting an order lowers commission_total and order_count; +35 more |
| `Department: _total_salary_within_budget()` | Department Budget | 1: Total salary over the budget is rejected |
| `Employee.salary = _salary()` | Employee Types | 38: Order raises commission_total and order_count; Order amount change adjusts commission_total; Deleting an order lowers commission_total and order_count; +35 more |
| `Employee: type in ('salaried', 'hourly', 'commissioned')` | Employee Types | 9: Salaried employee may not have orders; Hourly employee may not have base_salary; Unknown employee type is rejected; +6 more |
| `Employee.union_dues = _union_dues()` | Hourly Employees | 38: Order raises commission_total and order_count; Order amount change adjusts commission_total; Deleting an order lowers commission_total and order_count; +35 more |
| `Employee: _hourly_salary_within_cap()` | Hourly Employees | 9: Salaried employee may not have orders; Hourly employee may not have base_salary; Unknown employee type is rejected; +6 more |
| `Employee: type == 'hourly' or union_id is None` | Hourly Employees | 9: Salaried employee may not have orders; Hourly employee may not have base_salary; Unknown employee type is rejected; +6 more |
| `Employee: type == 'hourly' or (hours_worked is None and hourly_rate is None)` | Hourly Employees | 9: Salaried employee may not have orders; Hourly employee may not have base_salary; Unknown employee type is rejected; +6 more |
| `Employee.military_stipend = _military_stipend()` | Military Employees | 38: Order raises commission_total and order_count; Order amount change adjusts commission_total; Deleting an order lowers commission_total and order_count; +35 more |
| `Employee.total_compensation = salary + military_stipend if military == "yes" else salary` | Military Employees | 38: Order raises commission_total and order_count; Order amount change adjusts commission_total; Deleting an order lowers commission_total and order_count; +35 more |
| `Employee: _military_valid()` | Military Employees | 9: Salaried employee may not have orders; Hourly employee may not have base_salary; Unknown employee type is rejected; +6 more |
| `Employee: branch is None or branch in BRANCHES` | Military Employees | 9: Salaried employee may not have orders; Hourly employee may not have base_salary; Unknown employee type is rejected; +6 more |
| `Employee: military == "yes" or (branch is None and rank is None and service_years is None)` | Military Employees | 9: Salaried employee may not have orders; Hourly employee may not have base_salary; Unknown employee type is rejected; +6 more |
| `all classes.early_row_event → handle_all()` | (none) | n/a - cannot be matched to the engine's log |

</details>


_"Seen" means the engine's log shows the rule ran, not proof that it took effect._

<details markdown>
<summary>How to read this table</summary>

"Seen" means the engine reported running the rule in that scenario's logic log. A scenario can only contribute if it has a log (see the coverage summary): a test that does not open one writes into whichever log was open last, and its rules are then credited to that scenario, or to the shared log. An event's function runs on every commit of its class, and its own condition decides whether it acts, so seen does not mean it took effect. A constraint appears in the log only when it rejects a transaction, so it is seen only in scenarios that make it reject. "Not seen" therefore means no log shows it, not that no test ran it.

</details>



&nbsp;

### Requirements in detail

**18 rules implement these requirements** (11 declarative, 6 backed by a Python function, 1 Python event).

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
python system/ApiLogicServer-Internal-Dev/logic_diagram_gv.py samples/data_modeling/demo_emp_types --each
```

Each diagram is saved under `docs/requirements/<name>/logic_diagrams/`. Then regenerate this report (`python requirements_traceability_report.py run`, from `test/api_logic_server_behave`).

</details>

&nbsp;


#### Commissioned Employees

Tests: ✅ 7 scenarios: 7 passed

```
Feature: Commissioned Employees

Commissioned employees are employees who can have Orders; only Commissioned employees may have Orders. Each Order has an amount and a customer name. Commissioned employees: commission_total = sum of Order.amount.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Employee.commission_total = sum(Order.amount)` | sum | declarative |  | [commissioned_employees.py](../../logic/logic_discovery/commissioned_employees.py) |
| `Employee.order_count = count(Order)` | count | declarative |  | [commissioned_employees.py](../../logic/logic_discovery/commissioned_employees.py) |
| `Employee: type == 'commissioned' or order_count == 0` | constraint | declarative | Error: Only commissioned employees may have Orders | [commissioned_employees.py](../../logic/logic_discovery/commissioned_employees.py) |
| `Employee: type == 'commissioned' or base_salary is None` | constraint | declarative | Error: base_salary applies only to commissioned employees | [commissioned_employees.py](../../logic/logic_discovery/commissioned_employees.py) |

<details markdown>
<summary>Logic diagram: commissioned_employees</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: commissioned_employees](commissioned_employees/logic_diagrams/logic_diagram_commissioned_employees.svg)

</td>
<td width="35%">

**Rules**

1. `commission_total = sum(amount)`<br>
2. `order_count = count(Order)`<br>
3. constraint: `Employee`

</td>
</tr></table>

</details>

#### Department Budget

Tests: ✅ 6 scenarios: 6 passed

```
Feature: Department Budget

Departments have a name and a budget. Department.total_salary = sum of Employee.salary (all types). Department.total_salary must not exceed Department.budget. A user with the manager role may exceed the budget; other users may not.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Department.total_salary = sum(Employee.salary)` | sum | declarative |  | [department_budget.py](../../logic/logic_discovery/department_budget.py) |
| `Department: _total_salary_within_budget()` | constraint | Python function | Department constraint: total_salary must not exceed budget, unless the user has the manager role. | [department_budget.py](../../logic/logic_discovery/department_budget.py) |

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

#### Employee Types

Tests: ✅ 7 scenarios: 7 passed

```
Feature: Employee Types

Employees have a name, dept, and salary. Employees have a type that is one of: 'salaried', 'hourly', or 'commissioned'.

Hourly employees: salary = hours_worked * hourly_rate.

Commissioned employees: salary = base_salary + commission_total.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Employee.salary = _salary()` | formula | Python function | Derive salary: hourly = hours_worked * hourly_rate; commissioned = base_salary + commission_total; salaried = as entered. | [employee_types.py](../../logic/logic_discovery/employee_types.py) |
| `Employee: type in ('salaried', 'hourly', 'commissioned')` | constraint | declarative | Error: Employee type ({row.type}) must be salaried, hourly or commissioned | [employee_types.py](../../logic/logic_discovery/employee_types.py) |

<details markdown>
<summary>Logic diagram: employee_types</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: employee_types](employee_types/logic_diagrams/logic_diagram_employee_types.svg)

</td>
<td width="35%">

**Rules**

1. `salary = _salary(row)` — Derive salary: hourly = hours_worked * hourly_rate; commissioned = base_salary + commission_total; salaried = as entered.<br>
2. constraint: `Employee`

</td>
</tr></table>

</details>

#### Hourly Employees

Tests: ✅ 10 scenarios: 10 passed

```
Feature: Hourly Employees

Hourly employees are employees with hours_worked (REAL) and hourly_rate (REAL). Hourly employees: salary must not exceed 5000 per week. Hourly employees may be assigned to a Union (optional); only Hourly employees may have a union_id. Unions have a name and a dues_rate (REAL). Hourly employees: union_dues = hours_worked * union.dues_rate (0 if no union assigned).
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Employee.union_dues = _union_dues()` | formula | Python function | Derive union_dues: hours_worked * union dues_rate for hourly employees (0 if no union, or not hourly). | [hourly_employees.py](../../logic/logic_discovery/hourly_employees.py) |
| `Employee: _hourly_salary_within_cap()` | constraint | Python function | Employee constraint: an hourly employee's weekly salary must not exceed SysConfig max_hourly_weekly_salary. | [hourly_employees.py](../../logic/logic_discovery/hourly_employees.py) |
| `Employee: type == 'hourly' or union_id is None` | constraint | declarative | Error: Only hourly employees may have a union_id | [hourly_employees.py](../../logic/logic_discovery/hourly_employees.py) |
| `Employee: type == 'hourly' or (hours_worked is None and hourly_rate is None)` | constraint | declarative | Error: hours_worked and hourly_rate apply only to hourly employees | [hourly_employees.py](../../logic/logic_discovery/hourly_employees.py) |

<details markdown>
<summary>Logic diagram: hourly_employees</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: hourly_employees](hourly_employees/logic_diagrams/logic_diagram_hourly_employees.svg)

</td>
<td width="35%">

**Rules**

1. `union_dues = _union_dues(row)` — Derive union_dues: hours_worked * union dues_rate for hourly employees (0 if no union, or not hourly).<br>
2. constraint: `Employee`

</td>
</tr></table>

</details>

#### Military Employees

Tests: ✅ 8 scenarios: 8 passed

```
Feature: Military Employees

Employees may also have a military classification, independent of employment type. Military employees have a branch (TEXT: 'Army', 'Navy', 'Air Force', 'Marines', 'Coast Guard'), a rank (TEXT), and service_years (INTEGER). Military employees receive a military_stipend (REAL) = service_years * 100. Total compensation for military employees = salary + military_stipend. Total compensation for non-military employees = salary.
```

| Rule / item | Type | Logic | Description | Where |
|---|---|---|---|---|
| `Employee.military_stipend = _military_stipend()` | formula | Python function | Derive military_stipend: service_years * SysConfig military_stipend_per_year for military employees, 0 otherwise. | [military_employees.py](../../logic/logic_discovery/military_employees.py) |
| `Employee.total_compensation = salary + military_stipend if military == "yes" else salary` | formula | declarative |  | [military_employees.py](../../logic/logic_discovery/military_employees.py) |
| `Employee: _military_valid()` | constraint | Python function | Employee constraint: the military classification must be yes or no. | [military_employees.py](../../logic/logic_discovery/military_employees.py) |
| `Employee: branch is None or branch in BRANCHES` | constraint | declarative | Error: branch ({row.branch}) must be Army, Navy, Air Force, Marines or Coast Guard | [military_employees.py](../../logic/logic_discovery/military_employees.py) |
| `Employee: military == "yes" or (branch is None and rank is None and service_years is None)` | constraint | declarative | Error: branch, rank and service_years apply only to military employees | [military_employees.py](../../logic/logic_discovery/military_employees.py) |

<details markdown>
<summary>Logic diagram: military_employees</summary>

<table><tr valign="top">
<td width="65%">

![logic diagram: military_employees](military_employees/logic_diagrams/logic_diagram_military_employees.svg)

</td>
<td width="35%">

**Rules**

1. `total_compensation = salary + military_stipend if military == "yes" else salary`<br>
2. `military_stipend = _military_stipend(row)` — Derive military_stipend: service_years * SysConfig military_stipend_per_year for military employees, 0 otherwise.<br>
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
| Employee | commission_total | sum | `Employee.commission_total = sum(Order.amount)` |
| Employee | order_count | count | `Employee.order_count = count(Order)` |
| Department | total_salary | sum | `Department.total_salary = sum(Employee.salary)` |
| Employee | salary | formula | `Employee.salary = _salary()` |
| Employee | union_dues | formula | `Employee.union_dues = _union_dues()` |
| Employee | military_stipend | formula | `Employee.military_stipend = _military_stipend()` |
| Employee | total_compensation | formula | `Employee.total_compensation = salary + military_stipend if military == "yes" else salary` |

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

**✅ 38 scenarios: 38 passed, 0 failed; took 0.52 s** (from the last run, `logs/behave.log`).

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
- Commissioned Employees
- Department Budget
- Employee Types
- Hourly Employees
- Military Employees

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
<summary>Show the 38 scenarios, each with the rules it ran and its logic log</summary>


&nbsp;
&nbsp;

### Feature: Commissioned Employees  

&nbsp;
&nbsp;

#### Scenario: Order raises commission_total and order_count ✅ (0.03 s)
&emsp;  Scenario: Order raises commission_total and order_count  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And an employee of type commissioned with name="Comm Add" base_salary=1000  
&emsp;&emsp;    When an order of 500 is added for the employee  
&emsp;&emsp;    Then the employee commission_total is 500  
&emsp;&emsp;    And the employee order_count is 1  
&emsp;&emsp;    And the employee salary is 1500  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order raises commission_total and order_count
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
```
**Logic Log** in Scenario: Order raises commission_total and order_count (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e40fed0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,173 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: commissioned, name: Comm Add 1797348362172, dept_id: 81, salary: None, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: 1000, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e4a2f30  session: 0x10e40fed0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,173 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: commissioned, name: Comm Add 1797348362172, dept_id: 81, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e4a2f30  session: 0x10e40fed0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,173 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: commissioned, name: Comm Add 1797348362172, dept_id: 81, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e4a2f30  session: 0x10e40fed0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,173 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: commissioned, name: Comm Add 1797348362172, dept_id: 81, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e4a2f30  session: 0x10e40fed0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,174 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: commissioned, name: Comm Add 1797348362172, dept_id: 81, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e4a2f30  session: 0x10e40fed0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,174 - logic_logger - INFO
....Department[81] {Update - Adjusting dept: total_salary} id: 81, name: Dept 1797348362165, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e4ba510  session: 0x10e40fed0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,174 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e40fed0)   										 - 2026-12-15 07:26:02,175 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e40fed0)   										 - 2026-12-15 07:26:02,176 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e4d10f0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,179 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 66, amount: 500, customer_name: Customer 1797348362178  row: 0x10e4bab30  session: 0x10e4d10f0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,179 - logic_logger - INFO
....Employee[66] {Update - Adjusting employee: commission_total, order_count} id: 66, type: commissioned, name: Comm Add 1797348362172, dept_id: 81, salary: 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e4a2f30  session: 0x10e4d10f0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,180 - logic_logger - INFO
....Employee[66] {Formula salary} id: 66, type: commissioned, name: Comm Add 1797348362172, dept_id: 81, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e4a2f30  session: 0x10e4d10f0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,180 - logic_logger - INFO
....Employee[66] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 66, type: commissioned, name: Comm Add 1797348362172, dept_id: 81, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e4a2f30  session: 0x10e4d10f0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,180 - logic_logger - INFO
....Employee[66] {Prune Formula: military_stipend [['military', 'service_years']]} id: 66, type: commissioned, name: Comm Add 1797348362172, dept_id: 81, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e4a2f30  session: 0x10e4d10f0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,180 - logic_logger - INFO
....Employee[66] {Formula total_compensation} id: 66, type: commissioned, name: Comm Add 1797348362172, dept_id: 81, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [1000.00-->] 1500.00  row: 0x10e4a2f30  session: 0x10e4d10f0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,180 - logic_logger - INFO
......Department[81] {Update - Adjusting dept: total_salary} id: 81, name: Dept 1797348362165, budget: 1000000.00, total_salary:  [1000.00-->] 1500.00  row: 0x10e4bb1c0  session: 0x10e4d10f0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,181 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4d10f0)   										 - 2026-12-15 07:26:02,181 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4d10f0)   										 - 2026-12-15 07:26:02,182 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Order amount change adjusts commission_total ✅ (0.02 s)
&emsp;  Scenario: Order amount change adjusts commission_total  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And an employee of type commissioned with name="Comm Change" base_salary=1000  
&emsp;&emsp;    And an order of 500 is added for the employee  
&emsp;&emsp;    When the order amount is changed to 800  
&emsp;&emsp;    Then the employee commission_total is 800  
&emsp;&emsp;    And the employee salary is 1800  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Order amount change adjusts commission_total
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
```
**Logic Log** in Scenario: Order amount change adjusts commission_total (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e4c3ac0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,194 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary: None, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: 1000, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1220  session: 0x10e4c3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,194 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1220  session: 0x10e4c3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,194 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1220  session: 0x10e4c3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,194 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1220  session: 0x10e4c3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,194 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f1220  session: 0x10e4c3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,195 - logic_logger - INFO
....Department[82] {Update - Adjusting dept: total_salary} id: 82, name: Dept 1797348362190, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e4ba970  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,195 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3ac0)   										 - 2026-12-15 07:26:02,195 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3ac0)   										 - 2026-12-15 07:26:02,196 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e4c39b0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,198 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 67, amount: 500, customer_name: Customer 1797348362197  row: 0x10e4bbcb0  session: 0x10e4c39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,198 - logic_logger - INFO
....Employee[67] {Update - Adjusting employee: commission_total, order_count} id: 67, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary: 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f19a0  session: 0x10e4c39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,198 - logic_logger - INFO
....Employee[67] {Formula salary} id: 67, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f19a0  session: 0x10e4c39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,199 - logic_logger - INFO
....Employee[67] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 67, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f19a0  session: 0x10e4c39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,199 - logic_logger - INFO
....Employee[67] {Prune Formula: military_stipend [['military', 'service_years']]} id: 67, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f19a0  session: 0x10e4c39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,199 - logic_logger - INFO
....Employee[67] {Formula total_compensation} id: 67, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [1000.00-->] 1500.00  row: 0x10e5f19a0  session: 0x10e4c39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,199 - logic_logger - INFO
......Department[82] {Update - Adjusting dept: total_salary} id: 82, name: Dept 1797348362190, budget: 1000000.00, total_salary:  [1000.00-->] 1500.00  row: 0x10e4bb9a0  session: 0x10e4c39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,199 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c39b0)   										 - 2026-12-15 07:26:02,200 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c39b0)   										 - 2026-12-15 07:26:02,200 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e4c38a0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,203 - logic_logger - INFO
..Order[14] {Update - client} id: 14, employee_id: 67, amount:  [500.00-->] 800, customer_name: Customer 1797348362197  row: 0x10e620210  session: 0x10e4c38a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,203 - logic_logger - INFO
....Employee[67] {Update - Adjusting employee: commission_total} id: 67, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary: 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 800.00, order_count: 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f1040  session: 0x10e4c38a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,203 - logic_logger - INFO
....Employee[67] {Formula salary} id: 67, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary:  [1500.00-->] 1800.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 800.00, order_count: 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f1040  session: 0x10e4c38a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,203 - logic_logger - INFO
....Employee[67] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 67, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary:  [1500.00-->] 1800.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 800.00, order_count: 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f1040  session: 0x10e4c38a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,203 - logic_logger - INFO
....Employee[67] {Prune Formula: military_stipend [['military', 'service_years']]} id: 67, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary:  [1500.00-->] 1800.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 800.00, order_count: 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f1040  session: 0x10e4c38a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,203 - logic_logger - INFO
....Employee[67] {Formula total_compensation} id: 67, type: commissioned, name: Comm Change 1797348362193, dept_id: 82, salary:  [1500.00-->] 1800.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 800.00, order_count: 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [1500.00-->] 1800.00  row: 0x10e5f1040  session: 0x10e4c38a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,203 - logic_logger - INFO
......Department[82] {Update - Adjusting dept: total_salary} id: 82, name: Dept 1797348362190, budget: 1000000.00, total_salary:  [1500.00-->] 1800.00  row: 0x10e620440  session: 0x10e4c38a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,203 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c38a0)   										 - 2026-12-15 07:26:02,204 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c38a0)   										 - 2026-12-15 07:26:02,205 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting an order lowers commission_total and order_count ✅ (0.02 s)
&emsp;  Scenario: Deleting an order lowers commission_total and order_count  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And an employee of type commissioned with name="Comm Delete" base_salary=1000  
&emsp;&emsp;    And an order of 500 is added for the employee  
&emsp;&emsp;    When the order is deleted  
&emsp;&emsp;    Then the employee commission_total is 0  
&emsp;&emsp;    And the employee order_count is 0  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting an order lowers commission_total and order_count
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
```
**Logic Log** in Scenario: Deleting an order lowers commission_total and order_count (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e4c3f00) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,214 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary: None, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: 1000, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f0b90  session: 0x10e4c3f00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,214 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f0b90  session: 0x10e4c3f00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,214 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f0b90  session: 0x10e4c3f00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,214 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f0b90  session: 0x10e4c3f00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,214 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f0b90  session: 0x10e4c3f00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,214 - logic_logger - INFO
....Department[83] {Update - Adjusting dept: total_salary} id: 83, name: Dept 1797348362210, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e620600  session: 0x10e4c3f00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,214 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3f00)   										 - 2026-12-15 07:26:02,215 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3f00)   										 - 2026-12-15 07:26:02,215 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e630380) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,218 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 68, amount: 500, customer_name: Customer 1797348362217  row: 0x10e4bbc40  session: 0x10e630380  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,218 - logic_logger - INFO
....Employee[68] {Update - Adjusting employee: commission_total, order_count} id: 68, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary: 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1b80  session: 0x10e630380  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,218 - logic_logger - INFO
....Employee[68] {Formula salary} id: 68, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1b80  session: 0x10e630380  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,218 - logic_logger - INFO
....Employee[68] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 68, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1b80  session: 0x10e630380  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,218 - logic_logger - INFO
....Employee[68] {Prune Formula: military_stipend [['military', 'service_years']]} id: 68, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1b80  session: 0x10e630380  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,218 - logic_logger - INFO
....Employee[68] {Formula total_compensation} id: 68, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [1000.00-->] 1500.00  row: 0x10e5f1b80  session: 0x10e630380  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,218 - logic_logger - INFO
......Department[83] {Update - Adjusting dept: total_salary} id: 83, name: Dept 1797348362210, budget: 1000000.00, total_salary:  [1000.00-->] 1500.00  row: 0x10e620a60  session: 0x10e630380  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,219 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e630380)   										 - 2026-12-15 07:26:02,219 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e630380)   										 - 2026-12-15 07:26:02,220 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e630490) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,222 - logic_logger - INFO
..Order[15] {Delete - client} id: 15, employee_id: 68, amount: 500.00, customer_name: Customer 1797348362217  row: 0x10e620c20  session: 0x10e630490  ins_upd_dlt: dlt, initial: dlt - 2026-12-15 07:26:02,222 - logic_logger - INFO
....Employee[68] {Update - Adjusting employee: commission_total, order_count} id: 68, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary: 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 0.00, order_count:  [1-->] 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f1e50  session: 0x10e630490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,222 - logic_logger - INFO
....Employee[68] {Formula salary} id: 68, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary:  [1500.00-->] 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 0.00, order_count:  [1-->] 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f1e50  session: 0x10e630490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,222 - logic_logger - INFO
....Employee[68] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 68, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary:  [1500.00-->] 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 0.00, order_count:  [1-->] 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f1e50  session: 0x10e630490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,222 - logic_logger - INFO
....Employee[68] {Prune Formula: military_stipend [['military', 'service_years']]} id: 68, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary:  [1500.00-->] 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 0.00, order_count:  [1-->] 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f1e50  session: 0x10e630490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,223 - logic_logger - INFO
....Employee[68] {Formula total_compensation} id: 68, type: commissioned, name: Comm Delete 1797348362213, dept_id: 83, salary:  [1500.00-->] 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 0.00, order_count:  [1-->] 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [1500.00-->] 1000.00  row: 0x10e5f1e50  session: 0x10e630490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,223 - logic_logger - INFO
......Department[83] {Update - Adjusting dept: total_salary} id: 83, name: Dept 1797348362210, budget: 1000000.00, total_salary:  [1500.00-->] 1000.00  row: 0x10e620d00  session: 0x10e630490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,223 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e630490)   										 - 2026-12-15 07:26:02,223 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e630490)   										 - 2026-12-15 07:26:02,224 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an order adjusts both employees ✅ (0.03 s)
&emsp;  Scenario: Moving an order adjusts both employees  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And an employee of type commissioned with name="Comm From" base_salary=1000  
&emsp;&emsp;    And another employee of type commissioned with name="Comm To" base_salary=2000  
&emsp;&emsp;    And an order of 500 is added for the employee  
&emsp;&emsp;    When the order is moved to the other employee  
&emsp;&emsp;    Then the employee commission_total is 0  
&emsp;&emsp;    And the other employee commission_total is 500  
&emsp;&emsp;    And the other employee order_count is 1  

<details markdown>
<summary>Rules exercised and logic log (4 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an order adjusts both employees
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
```
**Logic Log** in Scenario: Moving an order adjusts both employees (4 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e4c3f00) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,232 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary: None, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: 1000, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f0e60  session: 0x10e4c3f00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,232 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f0e60  session: 0x10e4c3f00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,232 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f0e60  session: 0x10e4c3f00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,232 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f0e60  session: 0x10e4c3f00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,233 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f0e60  session: 0x10e4c3f00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,233 - logic_logger - INFO
....Department[84] {Update - Adjusting dept: total_salary} id: 84, name: Dept 1797348362229, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e4bb770  session: 0x10e4c3f00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,233 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3f00)   										 - 2026-12-15 07:26:02,234 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3f00)   										 - 2026-12-15 07:26:02,234 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e4c38a0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,236 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: commissioned, name: Comm To 1797348362236, dept_id: 84, salary: None, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: 2000, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f15e0  session: 0x10e4c38a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,237 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: commissioned, name: Comm To 1797348362236, dept_id: 84, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 2000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f15e0  session: 0x10e4c38a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,237 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: commissioned, name: Comm To 1797348362236, dept_id: 84, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 2000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f15e0  session: 0x10e4c38a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,237 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: commissioned, name: Comm To 1797348362236, dept_id: 84, salary: 2000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 2000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f15e0  session: 0x10e4c38a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,237 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: commissioned, name: Comm To 1797348362236, dept_id: 84, salary: 2000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 2000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 2000  row: 0x10e5f15e0  session: 0x10e4c38a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,237 - logic_logger - INFO
....Department[84] {Update - Adjusting dept: total_salary} id: 84, name: Dept 1797348362229, budget: 1000000.00, total_salary:  [1000.00-->] 3000.00  row: 0x10e620bb0  session: 0x10e4c38a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,237 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c38a0)   										 - 2026-12-15 07:26:02,238 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c38a0)   										 - 2026-12-15 07:26:02,238 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e4c39b0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,241 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 69, amount: 500, customer_name: Customer 1797348362240  row: 0x10e4bbe00  session: 0x10e4c39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,241 - logic_logger - INFO
....Employee[69] {Update - Adjusting employee: commission_total, order_count} id: 69, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary: 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f0b90  session: 0x10e4c39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,241 - logic_logger - INFO
....Employee[69] {Formula salary} id: 69, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f0b90  session: 0x10e4c39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,241 - logic_logger - INFO
....Employee[69] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 69, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f0b90  session: 0x10e4c39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,241 - logic_logger - INFO
....Employee[69] {Prune Formula: military_stipend [['military', 'service_years']]} id: 69, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f0b90  session: 0x10e4c39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,241 - logic_logger - INFO
....Employee[69] {Formula total_compensation} id: 69, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [1000.00-->] 1500.00  row: 0x10e5f0b90  session: 0x10e4c39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,241 - logic_logger - INFO
......Department[84] {Update - Adjusting dept: total_salary} id: 84, name: Dept 1797348362229, budget: 1000000.00, total_salary:  [3000.00-->] 3500.00  row: 0x10e6207c0  session: 0x10e4c39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,242 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c39b0)   										 - 2026-12-15 07:26:02,242 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c39b0)   										 - 2026-12-15 07:26:02,243 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e4c3ac0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,245 - logic_logger - INFO
..Order[16] {Update - client} id: 16, employee_id:  [69-->] 70, amount: 500.00, customer_name: Customer 1797348362240  row: 0x10e620d00  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,245 - logic_logger - INFO
....Employee[70] {Update - Adjusting employee: commission_total, commission_total, order_count, order_count} id: 70, type: commissioned, name: Comm To 1797348362236, dept_id: 84, salary: 2000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 2000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 2000.00  row: 0x10e5f1040  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,246 - logic_logger - INFO
....Employee[70] {Formula salary} id: 70, type: commissioned, name: Comm To 1797348362236, dept_id: 84, salary:  [2000.00-->] 2500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 2000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 2000.00  row: 0x10e5f1040  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,246 - logic_logger - INFO
....Employee[70] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 70, type: commissioned, name: Comm To 1797348362236, dept_id: 84, salary:  [2000.00-->] 2500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 2000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 2000.00  row: 0x10e5f1040  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,246 - logic_logger - INFO
....Employee[70] {Prune Formula: military_stipend [['military', 'service_years']]} id: 70, type: commissioned, name: Comm To 1797348362236, dept_id: 84, salary:  [2000.00-->] 2500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 2000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 2000.00  row: 0x10e5f1040  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,246 - logic_logger - INFO
....Employee[70] {Formula total_compensation} id: 70, type: commissioned, name: Comm To 1797348362236, dept_id: 84, salary:  [2000.00-->] 2500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 2000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [2000.00-->] 2500.00  row: 0x10e5f1040  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,246 - logic_logger - INFO
......Department[84] {Update - Adjusting dept: total_salary} id: 84, name: Dept 1797348362229, budget: 1000000.00, total_salary:  [3500.00-->] 4000.00  row: 0x10e620c20  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,246 - logic_logger - INFO
....Employee[69] {Update - Adjusting Old employee} id: 69, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary: 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 0.00, order_count:  [1-->] 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f0f50  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,247 - logic_logger - INFO
....Employee[69] {Formula salary} id: 69, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary:  [1500.00-->] 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 0.00, order_count:  [1-->] 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f0f50  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,247 - logic_logger - INFO
....Employee[69] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 69, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary:  [1500.00-->] 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 0.00, order_count:  [1-->] 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f0f50  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,247 - logic_logger - INFO
....Employee[69] {Prune Formula: military_stipend [['military', 'service_years']]} id: 69, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary:  [1500.00-->] 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 0.00, order_count:  [1-->] 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f0f50  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,247 - logic_logger - INFO
....Employee[69] {Formula total_compensation} id: 69, type: commissioned, name: Comm From 1797348362231, dept_id: 84, salary:  [1500.00-->] 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [500.00-->] 0.00, order_count:  [1-->] 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [1500.00-->] 1000.00  row: 0x10e5f0f50  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,247 - logic_logger - INFO
......Department[84] {Update - Adjusting dept: total_salary} id: 84, name: Dept 1797348362229, budget: 1000000.00, total_salary:  [4000.00-->] 3500.00  row: 0x10e620c20  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,247 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3ac0)   										 - 2026-12-15 07:26:02,247 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3ac0)   										 - 2026-12-15 07:26:02,248 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Base salary change adjusts salary ✅ (0.02 s)
&emsp;  Scenario: Base salary change adjusts salary  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And an employee of type commissioned with name="Comm Base" base_salary=1000  
&emsp;&emsp;    And an order of 500 is added for the employee  
&emsp;&emsp;    When the employee base_salary is changed to 2000  
&emsp;&emsp;    Then the employee salary is 2500  

<details markdown>
<summary>Rules exercised and logic log (3 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Base salary change adjusts salary
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
    6. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    7. Derive Employee.order_count as Count(Order Where  - None)  
```
**Logic Log** in Scenario: Base salary change adjusts salary (3 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e4c3240) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,258 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary: None, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: 1000, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1c70  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,258 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1c70  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,258 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1c70  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,258 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1c70  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,259 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f1c70  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,259 - logic_logger - INFO
....Department[85] {Update - Adjusting dept: total_salary} id: 85, name: Dept 1797348362255, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e620600  session: 0x10e4c3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,259 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3240)   										 - 2026-12-15 07:26:02,259 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3240)   										 - 2026-12-15 07:26:02,260 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e630490) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,262 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 71, amount: 500, customer_name: Customer 1797348362261  row: 0x10e4bbd90  session: 0x10e630490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,262 - logic_logger - INFO
....Employee[71] {Update - Adjusting employee: commission_total, order_count} id: 71, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary: 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1220  session: 0x10e630490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,262 - logic_logger - INFO
....Employee[71] {Formula salary} id: 71, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1220  session: 0x10e630490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,263 - logic_logger - INFO
....Employee[71] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 71, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1220  session: 0x10e630490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,263 - logic_logger - INFO
....Employee[71] {Prune Formula: military_stipend [['military', 'service_years']]} id: 71, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1220  session: 0x10e630490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,263 - logic_logger - INFO
....Employee[71] {Formula total_compensation} id: 71, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary:  [1000.00-->] 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: 1000.00, commission_total:  [0.00-->] 500.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [1000.00-->] 1500.00  row: 0x10e5f1220  session: 0x10e630490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,263 - logic_logger - INFO
......Department[85] {Update - Adjusting dept: total_salary} id: 85, name: Dept 1797348362255, budget: 1000000.00, total_salary:  [1000.00-->] 1500.00  row: 0x10e620440  session: 0x10e630490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,263 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e630490)   										 - 2026-12-15 07:26:02,264 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e630490)   										 - 2026-12-15 07:26:02,264 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e630050) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,266 - logic_logger - INFO
..Employee[71] {Update - client} id: 71, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary: 1500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary:  [1000.00-->] 2000, commission_total: 500.00, order_count: 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f17c0  session: 0x10e630050  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,266 - logic_logger - INFO
..Employee[71] {Formula salary} id: 71, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary:  [1500.00-->] 2500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary:  [1000.00-->] 2000, commission_total: 500.00, order_count: 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f17c0  session: 0x10e630050  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,266 - logic_logger - INFO
..Employee[71] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 71, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary:  [1500.00-->] 2500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary:  [1000.00-->] 2000, commission_total: 500.00, order_count: 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f17c0  session: 0x10e630050  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,266 - logic_logger - INFO
..Employee[71] {Prune Formula: military_stipend [['military', 'service_years']]} id: 71, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary:  [1500.00-->] 2500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary:  [1000.00-->] 2000, commission_total: 500.00, order_count: 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1500.00  row: 0x10e5f17c0  session: 0x10e630050  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,266 - logic_logger - INFO
..Employee[71] {Formula total_compensation} id: 71, type: commissioned, name: Comm Base 1797348362257, dept_id: 85, salary:  [1500.00-->] 2500.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary:  [1000.00-->] 2000, commission_total: 500.00, order_count: 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [1500.00-->] 2500.00  row: 0x10e5f17c0  session: 0x10e630050  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,267 - logic_logger - INFO
....Department[85] {Update - Adjusting dept: total_salary} id: 85, name: Dept 1797348362255, budget: 1000000.00, total_salary:  [1500.00-->] 2500.00  row: 0x10e6204b0  session: 0x10e630050  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,267 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e630050)   										 - 2026-12-15 07:26:02,267 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e630050)   										 - 2026-12-15 07:26:02,268 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Salaried employee may not have orders ✅ (0.01 s)
&emsp;  Scenario: Salaried employee may not have orders  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And an employee of type salaried with name="Order Sal" salary=1000  
&emsp;&emsp;    When an order of 100 is added for the employee  
&emsp;&emsp;    Then the request is rejected with "Only commissioned employees may have Orders"  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Salaried employee may not have orders
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
    6. Constraint Function: None  
    7. Derive Employee.commission_total as Sum(Order.amount Where  - None)  
    8. Derive Employee.order_count as Count(Order Where  - None)  
```
**Logic Log** in Scenario: Salaried employee may not have orders (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e6305a0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,275 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Order Sal 1797348362274, dept_id: 86, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1e50  session: 0x10e6305a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,275 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Order Sal 1797348362274, dept_id: 86, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1e50  session: 0x10e6305a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,275 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Order Sal 1797348362274, dept_id: 86, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1e50  session: 0x10e6305a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,275 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Order Sal 1797348362274, dept_id: 86, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f1e50  session: 0x10e6305a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,276 - logic_logger - INFO
....Department[86] {Update - Adjusting dept: total_salary} id: 86, name: Dept 1797348362272, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e621390  session: 0x10e6305a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,276 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e6305a0)   										 - 2026-12-15 07:26:02,276 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e6305a0)   										 - 2026-12-15 07:26:02,277 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e6309e0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,279 - logic_logger - INFO
..Order[None] {Insert - client} id: None, employee_id: 72, amount: 100, customer_name: Customer 1797348362278  row: 0x10e620520  session: 0x10e6309e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,279 - logic_logger - INFO
....Employee[72] {Update - Adjusting employee: commission_total, order_count} id: 72, type: salaried, name: Order Sal 1797348362274, dept_id: 86, salary: 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total:  [0.00-->] 100.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1400  session: 0x10e6309e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,280 - logic_logger - INFO
....Employee[72] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 72, type: salaried, name: Order Sal 1797348362274, dept_id: 86, salary: 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total:  [0.00-->] 100.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1400  session: 0x10e6309e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,280 - logic_logger - INFO
....Employee[72] {Prune Formula: military_stipend [['military', 'service_years']]} id: 72, type: salaried, name: Order Sal 1797348362274, dept_id: 86, salary: 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total:  [0.00-->] 100.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1400  session: 0x10e6309e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,280 - logic_logger - INFO
....Employee[72] {Prune Formula: total_compensation [['salary', 'military_stipend', 'military', 'salary']]} id: 72, type: salaried, name: Order Sal 1797348362274, dept_id: 86, salary: 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total:  [0.00-->] 100.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1400  session: 0x10e6309e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,280 - logic_logger - INFO
....Employee[72] {Constraint Failure: Only commissioned employees may have Orders} id: 72, type: salaried, name: Order Sal 1797348362274, dept_id: 86, salary: 1000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total:  [0.00-->] 100.00, order_count:  [0-->] 1, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1400  session: 0x10e6309e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,280 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Hourly employee may not have base_salary ✅ (0.01 s)
&emsp;  Scenario: Hourly employee may not have base_salary  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type hourly is created with name="Base Hour" hours_worked=1 hourly_rate=1 base_salary=100  
&emsp;&emsp;    Then the request is rejected with "base_salary applies only to commissioned employees"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hourly employee may not have base_salary
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Constraint Function: None  
    5. Derive Employee.military_stipend as Formula (3): <function>  
    6. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Hourly employee may not have base_salary (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e631480) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,287 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: hourly, name: Base Hour 1797348362287, dept_id: 87, salary: None, hours_worked: 1.0, hourly_rate: 1.0, union_id: None, union_dues: None, base_salary: 100, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1310  session: 0x10e631480  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,288 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: hourly, name: Base Hour 1797348362287, dept_id: 87, salary: 0, hours_worked: 1.0, hourly_rate: 1.0, union_id: None, union_dues: 0, base_salary: 100, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1310  session: 0x10e631480  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,288 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: hourly, name: Base Hour 1797348362287, dept_id: 87, salary: 0, hours_worked: 1.0, hourly_rate: 1.0, union_id: None, union_dues: 0, base_salary: 100, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1310  session: 0x10e631480  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,288 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: hourly, name: Base Hour 1797348362287, dept_id: 87, salary: 1.00, hours_worked: 1.0, hourly_rate: 1.0, union_id: None, union_dues: 0, base_salary: 100, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1310  session: 0x10e631480  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,288 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: hourly, name: Base Hour 1797348362287, dept_id: 87, salary: 1.00, hours_worked: 1.0, hourly_rate: 1.0, union_id: None, union_dues: 0, base_salary: 100, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1.00  row: 0x10e5f1310  session: 0x10e631480  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,288 - logic_logger - INFO
....Department[87] {Update - Adjusting dept: total_salary} id: 87, name: Dept 1797348362284, budget: 1000000.00, total_salary:  [0.00-->] 1.00  row: 0x10e621a90  session: 0x10e631480  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,288 - logic_logger - INFO
..Employee[None] {Constraint Failure: base_salary applies only to commissioned employees} id: None, type: hourly, name: Base Hour 1797348362287, dept_id: 87, salary: 1.00, hours_worked: 1.0, hourly_rate: 1.0, union_id: None, union_dues: 0, base_salary: 100, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1.00  row: 0x10e5f1310  session: 0x10e631480  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,289 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Department Budget  

&nbsp;
&nbsp;

#### Scenario: Employee added to a department raises total_salary ✅ (0.01 s)
&emsp;  Scenario: Employee added to a department raises total_salary  
&emsp;&emsp;    Given a department with budget 100000  
&emsp;&emsp;    When an employee of type salaried is created with name="Add Emp" salary=40000  
&emsp;&emsp;    Then the department total_salary is 40000  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Employee added to a department raises total_salary
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Employee added to a department raises total_salary (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e631040) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,295 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Add Emp 1797348362294, dept_id: 88, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1130  session: 0x10e631040  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,295 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Add Emp 1797348362294, dept_id: 88, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1130  session: 0x10e631040  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,295 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Add Emp 1797348362294, dept_id: 88, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1130  session: 0x10e631040  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,295 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Add Emp 1797348362294, dept_id: 88, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 40000  row: 0x10e5f1130  session: 0x10e631040  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,295 - logic_logger - INFO
....Department[88] {Update - Adjusting dept: total_salary} id: 88, name: Dept 1797348362291, budget: 100000.00, total_salary:  [0.00-->] 40000.00  row: 0x10e4ba970  session: 0x10e631040  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,296 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e631040)   										 - 2026-12-15 07:26:02,296 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e631040)   										 - 2026-12-15 07:26:02,297 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Salary change adjusts the department total ✅ (0.01 s)
&emsp;  Scenario: Salary change adjusts the department total  
&emsp;&emsp;    Given a department with budget 100000  
&emsp;&emsp;    And an employee of type salaried with name="Raise Emp" salary=40000  
&emsp;&emsp;    When the employee salary is changed to 55000  
&emsp;&emsp;    Then the department total_salary is 55000  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Salary change adjusts the department total
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Salary change adjusts the department total (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e4c3790) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,304 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Raise Emp 1797348362303, dept_id: 89, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f2210  session: 0x10e4c3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,304 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Raise Emp 1797348362303, dept_id: 89, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2210  session: 0x10e4c3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,304 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Raise Emp 1797348362303, dept_id: 89, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2210  session: 0x10e4c3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,304 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Raise Emp 1797348362303, dept_id: 89, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 40000  row: 0x10e5f2210  session: 0x10e4c3790  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,304 - logic_logger - INFO
....Department[89] {Update - Adjusting dept: total_salary} id: 89, name: Dept 1797348362301, budget: 100000.00, total_salary:  [0.00-->] 40000.00  row: 0x10e621c50  session: 0x10e4c3790  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,304 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3790)   										 - 2026-12-15 07:26:02,305 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3790)   										 - 2026-12-15 07:26:02,305 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e4c3ac0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,308 - logic_logger - INFO
..Employee[74] {Update - client} id: 74, type: salaried, name: Raise Emp 1797348362303, dept_id: 89, salary:  [40000.00-->] 55000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 40000.00  row: 0x10e5f23f0  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,308 - logic_logger - INFO
..Employee[74] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 74, type: salaried, name: Raise Emp 1797348362303, dept_id: 89, salary:  [40000.00-->] 55000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 40000.00  row: 0x10e5f23f0  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,308 - logic_logger - INFO
..Employee[74] {Prune Formula: military_stipend [['military', 'service_years']]} id: 74, type: salaried, name: Raise Emp 1797348362303, dept_id: 89, salary:  [40000.00-->] 55000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 40000.00  row: 0x10e5f23f0  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,308 - logic_logger - INFO
..Employee[74] {Formula total_compensation} id: 74, type: salaried, name: Raise Emp 1797348362303, dept_id: 89, salary:  [40000.00-->] 55000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [40000.00-->] 55000  row: 0x10e5f23f0  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,308 - logic_logger - INFO
....Department[89] {Update - Adjusting dept: total_salary} id: 89, name: Dept 1797348362301, budget: 100000.00, total_salary:  [40000.00-->] 55000.00  row: 0x10e621a20  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,308 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3ac0)   										 - 2026-12-15 07:26:02,309 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3ac0)   										 - 2026-12-15 07:26:02,310 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Deleting an employee lowers total_salary ✅ (0.01 s)
&emsp;  Scenario: Deleting an employee lowers total_salary  
&emsp;&emsp;    Given a department with budget 100000  
&emsp;&emsp;    And an employee of type salaried with name="Delete Emp" salary=40000  
&emsp;&emsp;    When the employee is deleted  
&emsp;&emsp;    Then the department total_salary is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Deleting an employee lowers total_salary
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Deleting an employee lowers total_salary (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e4c3680) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,317 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Delete Emp 1797348362316, dept_id: 90, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1310  session: 0x10e4c3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,317 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Delete Emp 1797348362316, dept_id: 90, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1310  session: 0x10e4c3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,317 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Delete Emp 1797348362316, dept_id: 90, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1310  session: 0x10e4c3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,317 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Delete Emp 1797348362316, dept_id: 90, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 40000  row: 0x10e5f1310  session: 0x10e4c3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,317 - logic_logger - INFO
....Department[90] {Update - Adjusting dept: total_salary} id: 90, name: Dept 1797348362314, budget: 100000.00, total_salary:  [0.00-->] 40000.00  row: 0x10e6214e0  session: 0x10e4c3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,317 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3680)   										 - 2026-12-15 07:26:02,318 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3680)   										 - 2026-12-15 07:26:02,319 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e4c3f00) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,321 - logic_logger - INFO
..Employee[75] {Delete - client} id: 75, type: salaried, name: Delete Emp 1797348362316, dept_id: 90, salary: 40000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 40000.00  row: 0x10e5f14f0  session: 0x10e4c3f00  ins_upd_dlt: dlt, initial: dlt - 2026-12-15 07:26:02,321 - logic_logger - INFO
....Department[90] {Update - Adjusting dept: total_salary} id: 90, name: Dept 1797348362314, budget: 100000.00, total_salary:  [40000.00-->] 0.00  row: 0x10e621780  session: 0x10e4c3f00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,321 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3f00)   										 - 2026-12-15 07:26:02,322 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3f00)   										 - 2026-12-15 07:26:02,323 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Moving an employee adjusts both departments ✅ (0.02 s)
&emsp;  Scenario: Moving an employee adjusts both departments  
&emsp;&emsp;    Given a department with budget 100000  
&emsp;&emsp;    And another department with budget 100000  
&emsp;&emsp;    And an employee of type salaried with name="Move Emp" salary=40000  
&emsp;&emsp;    When the employee is moved to the other department  
&emsp;&emsp;    Then the department total_salary is 0  
&emsp;&emsp;    And the other department total_salary is 40000  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Moving an employee adjusts both departments
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Moving an employee adjusts both departments (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e631150) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,332 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Move Emp 1797348362331, dept_id: 91, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f17c0  session: 0x10e631150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,332 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Move Emp 1797348362331, dept_id: 91, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f17c0  session: 0x10e631150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,332 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Move Emp 1797348362331, dept_id: 91, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f17c0  session: 0x10e631150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,333 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Move Emp 1797348362331, dept_id: 91, salary: 40000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 40000  row: 0x10e5f17c0  session: 0x10e631150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,333 - logic_logger - INFO
....Department[91] {Update - Adjusting dept: total_salary} id: 91, name: Dept 1797348362326, budget: 100000.00, total_salary:  [0.00-->] 40000.00  row: 0x10e621390  session: 0x10e631150  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,333 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e631150)   										 - 2026-12-15 07:26:02,334 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e631150)   										 - 2026-12-15 07:26:02,334 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e631590) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,337 - logic_logger - INFO
..Employee[76] {Update - client} id: 76, type: salaried, name: Move Emp 1797348362331, dept_id:  [91-->] 92, salary: 40000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 40000.00  row: 0x10e5f1220  session: 0x10e631590  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,338 - logic_logger - INFO
..Employee[76] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'base_salary', 'commission_total', 'salary']]} id: 76, type: salaried, name: Move Emp 1797348362331, dept_id:  [91-->] 92, salary: 40000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 40000.00  row: 0x10e5f1220  session: 0x10e631590  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,338 - logic_logger - INFO
..Employee[76] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 76, type: salaried, name: Move Emp 1797348362331, dept_id:  [91-->] 92, salary: 40000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 40000.00  row: 0x10e5f1220  session: 0x10e631590  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,338 - logic_logger - INFO
..Employee[76] {Prune Formula: military_stipend [['military', 'service_years']]} id: 76, type: salaried, name: Move Emp 1797348362331, dept_id:  [91-->] 92, salary: 40000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 40000.00  row: 0x10e5f1220  session: 0x10e631590  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,338 - logic_logger - INFO
..Employee[76] {Prune Formula: total_compensation [['salary', 'military_stipend', 'military', 'salary']]} id: 76, type: salaried, name: Move Emp 1797348362331, dept_id:  [91-->] 92, salary: 40000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 40000.00  row: 0x10e5f1220  session: 0x10e631590  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,338 - logic_logger - INFO
....Department[92] {Update - Adjusting dept: total_salary, total_salary} id: 92, name: Other Dept 1797348362329, budget: 100000.00, total_salary:  [0.00-->] 40000.00  row: 0x10e6204b0  session: 0x10e631590  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,338 - logic_logger - INFO
....Department[91] {Update - Adjusting Old dept} id: 91, name: Dept 1797348362326, budget: 100000.00, total_salary:  [40000.00-->] 0.00  row: 0x10e621240  session: 0x10e631590  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,339 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e631590)   										 - 2026-12-15 07:26:02,339 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e631590)   										 - 2026-12-15 07:26:02,340 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Total salary equal to the budget is accepted ✅ (0.01 s)
&emsp;  Scenario: Total salary equal to the budget is accepted  
&emsp;&emsp;    Given a department with budget 50000  
&emsp;&emsp;    When an employee of type salaried is created with name="Boundary Emp" salary=50000  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the department total_salary is 50000  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Total salary equal to the budget is accepted
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Total salary equal to the budget is accepted (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e6309e0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,350 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Boundary Emp 1797348362349, dept_id: 93, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f2120  session: 0x10e6309e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,350 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Boundary Emp 1797348362349, dept_id: 93, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2120  session: 0x10e6309e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,350 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Boundary Emp 1797348362349, dept_id: 93, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2120  session: 0x10e6309e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,351 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Boundary Emp 1797348362349, dept_id: 93, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 50000  row: 0x10e5f2120  session: 0x10e6309e0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,351 - logic_logger - INFO
....Department[93] {Update - Adjusting dept: total_salary} id: 93, name: Dept 1797348362347, budget: 50000.00, total_salary:  [0.00-->] 50000.00  row: 0x10e620600  session: 0x10e6309e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,351 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e6309e0)   										 - 2026-12-15 07:26:02,352 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e6309e0)   										 - 2026-12-15 07:26:02,352 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Total salary over the budget is rejected ✅ (0.01 s)
&emsp;  Scenario: Total salary over the budget is rejected  
&emsp;&emsp;    Given a department with budget 50000  
&emsp;&emsp;    When an employee of type salaried is created with name="Over Emp" salary=50001  
&emsp;&emsp;    Then the request is rejected with "exceeds budget"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Total salary over the budget is rejected
```
  Department  
    1. Constraint Department._total_salary_within_budget Function: _total_salary_within_budget  
    2. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    3. Derive Employee.union_dues as Formula (2): <function>  
    4. Derive Employee.salary as Formula (1): <function>  
    5. Derive Employee.military_stipend as Formula (3): <function>  
    6. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Total salary over the budget is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e6305a0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,360 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Over Emp 1797348362359, dept_id: 94, salary: 50001, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1e50  session: 0x10e6305a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,360 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Over Emp 1797348362359, dept_id: 94, salary: 50001, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1e50  session: 0x10e6305a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,360 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Over Emp 1797348362359, dept_id: 94, salary: 50001, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1e50  session: 0x10e6305a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,360 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Over Emp 1797348362359, dept_id: 94, salary: 50001, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 50001  row: 0x10e5f1e50  session: 0x10e6305a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,360 - logic_logger - INFO
....Department[94] {Update - Adjusting dept: total_salary} id: 94, name: Dept 1797348362356, budget: 50000.00, total_salary:  [0.00-->] 50001.00  row: 0x10e620750  session: 0x10e6305a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,360 - logic_logger - INFO
....Department[94] {Constraint Failure (Department._total_salary_within_budget): Department total_salary (50001.00) exceeds budget (50000.00)} id: 94, name: Dept 1797348362356, budget: 50000.00, total_salary:  [0.00-->] 50001.00  row: 0x10e620750  session: 0x10e6305a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,361 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Employee Types  

&nbsp;
&nbsp;

#### Scenario: Salaried salary is the entered value ✅ (0.01 s)
&emsp;  Scenario: Salaried salary is the entered value  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type salaried is created with name="Sal Emp" salary=70000  
&emsp;&emsp;    Then the employee salary is 70000  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Salaried salary is the entered value
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Salaried salary is the entered value (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e630270) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,367 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Sal Emp 1797348362366, dept_id: 95, salary: 70000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1b80  session: 0x10e630270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,367 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Sal Emp 1797348362366, dept_id: 95, salary: 70000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1b80  session: 0x10e630270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,367 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Sal Emp 1797348362366, dept_id: 95, salary: 70000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1b80  session: 0x10e630270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,367 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Sal Emp 1797348362366, dept_id: 95, salary: 70000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 70000  row: 0x10e5f1b80  session: 0x10e630270  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,368 - logic_logger - INFO
....Department[95] {Update - Adjusting dept: total_salary} id: 95, name: Dept 1797348362364, budget: 1000000.00, total_salary:  [0.00-->] 70000.00  row: 0x10e74cf30  session: 0x10e630270  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,368 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e630270)   										 - 2026-12-15 07:26:02,368 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e630270)   										 - 2026-12-15 07:26:02,369 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Salaried salary change is kept ✅ (0.01 s)
&emsp;  Scenario: Salaried salary change is kept  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And an employee of type salaried with name="Sal Change" salary=70000  
&emsp;&emsp;    When the employee salary is changed to 72000  
&emsp;&emsp;    Then the employee salary is 72000  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Salaried salary change is kept
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Salaried salary change is kept (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e4c39b0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,376 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Sal Change 1797348362375, dept_id: 96, salary: 70000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f24e0  session: 0x10e4c39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,376 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Sal Change 1797348362375, dept_id: 96, salary: 70000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f24e0  session: 0x10e4c39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,376 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Sal Change 1797348362375, dept_id: 96, salary: 70000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f24e0  session: 0x10e4c39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,376 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Sal Change 1797348362375, dept_id: 96, salary: 70000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 70000  row: 0x10e5f24e0  session: 0x10e4c39b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,377 - logic_logger - INFO
....Department[96] {Update - Adjusting dept: total_salary} id: 96, name: Dept 1797348362373, budget: 1000000.00, total_salary:  [0.00-->] 70000.00  row: 0x10e620bb0  session: 0x10e4c39b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,377 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c39b0)   										 - 2026-12-15 07:26:02,378 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c39b0)   										 - 2026-12-15 07:26:02,378 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e4c3df0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,380 - logic_logger - INFO
..Employee[79] {Update - client} id: 79, type: salaried, name: Sal Change 1797348362375, dept_id: 96, salary:  [70000.00-->] 72000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 70000.00  row: 0x10e5f15e0  session: 0x10e4c3df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,380 - logic_logger - INFO
..Employee[79] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 79, type: salaried, name: Sal Change 1797348362375, dept_id: 96, salary:  [70000.00-->] 72000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 70000.00  row: 0x10e5f15e0  session: 0x10e4c3df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,380 - logic_logger - INFO
..Employee[79] {Prune Formula: military_stipend [['military', 'service_years']]} id: 79, type: salaried, name: Sal Change 1797348362375, dept_id: 96, salary:  [70000.00-->] 72000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 70000.00  row: 0x10e5f15e0  session: 0x10e4c3df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,381 - logic_logger - INFO
..Employee[79] {Formula total_compensation} id: 79, type: salaried, name: Sal Change 1797348362375, dept_id: 96, salary:  [70000.00-->] 72000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [70000.00-->] 72000  row: 0x10e5f15e0  session: 0x10e4c3df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,381 - logic_logger - INFO
....Department[96] {Update - Adjusting dept: total_salary} id: 96, name: Dept 1797348362373, budget: 1000000.00, total_salary:  [70000.00-->] 72000.00  row: 0x10e621a90  session: 0x10e4c3df0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,381 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3df0)   										 - 2026-12-15 07:26:02,381 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3df0)   										 - 2026-12-15 07:26:02,382 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Hourly salary is hours_worked times hourly_rate ✅ (0.01 s)
&emsp;  Scenario: Hourly salary is hours_worked times hourly_rate  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type hourly is created with name="Hour Emp" hours_worked=40 hourly_rate=25  
&emsp;&emsp;    Then the employee salary is 1000  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hourly salary is hours_worked times hourly_rate
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Hourly salary is hours_worked times hourly_rate (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e4c3240) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,389 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: hourly, name: Hour Emp 1797348362388, dept_id: 97, salary: None, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f0f50  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,389 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: hourly, name: Hour Emp 1797348362388, dept_id: 97, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f0f50  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,389 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: hourly, name: Hour Emp 1797348362388, dept_id: 97, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f0f50  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,389 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: hourly, name: Hour Emp 1797348362388, dept_id: 97, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f0f50  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,389 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: hourly, name: Hour Emp 1797348362388, dept_id: 97, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000.00  row: 0x10e5f0f50  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,389 - logic_logger - INFO
....Department[97] {Update - Adjusting dept: total_salary} id: 97, name: Dept 1797348362386, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e621400  session: 0x10e4c3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,390 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3240)   										 - 2026-12-15 07:26:02,390 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3240)   										 - 2026-12-15 07:26:02,391 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Hourly salary follows a change of hours_worked ✅ (0.01 s)
&emsp;  Scenario: Hourly salary follows a change of hours_worked  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And an employee of type hourly with name="Hour Hours" hours_worked=40 hourly_rate=25  
&emsp;&emsp;    When the employee hours_worked is changed to 20  
&emsp;&emsp;    Then the employee salary is 500  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hourly salary follows a change of hours_worked
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Hourly salary follows a change of hours_worked (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e630f30) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,411 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary: None, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1e50  session: 0x10e630f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,411 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1e50  session: 0x10e630f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,411 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1e50  session: 0x10e630f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,411 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1e50  session: 0x10e630f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,412 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000.00  row: 0x10e5f1e50  session: 0x10e630f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,412 - logic_logger - INFO
....Department[99] {Update - Adjusting dept: total_salary} id: 99, name: Dept 1797348362408, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e620e50  session: 0x10e630f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,412 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e630f30)   										 - 2026-12-15 07:26:02,413 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e630f30)   										 - 2026-12-15 07:26:02,413 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e630c00) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,415 - logic_logger - INFO
..Employee[82] {Update - client} id: 82, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary: 1000.00, hours_worked: 40.0, hourly_rate:  [25.0-->] 30.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1220  session: 0x10e630c00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,415 - logic_logger - INFO
..Employee[82] {Formula salary} id: 82, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary:  [1000.00-->] 1200.00, hours_worked: 40.0, hourly_rate:  [25.0-->] 30.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1220  session: 0x10e630c00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,415 - logic_logger - INFO
..Employee[82] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 82, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary:  [1000.00-->] 1200.00, hours_worked: 40.0, hourly_rate:  [25.0-->] 30.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1220  session: 0x10e630c00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,416 - logic_logger - INFO
..Employee[82] {Prune Formula: military_stipend [['military', 'service_years']]} id: 82, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary:  [1000.00-->] 1200.00, hours_worked: 40.0, hourly_rate:  [25.0-->] 30.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1220  session: 0x10e630c00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,416 - logic_logger - INFO
..Employee[82] {Formula total_compensation} id: 82, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary:  [1000.00-->] 1200.00, hours_worked: 40.0, hourly_rate:  [25.0-->] 30.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [1000.00-->] 1200.00  row: 0x10e5f1220  session: 0x10e630c00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,416 - logic_logger - INFO
....Department[99] {Update - Adjusting dept: total_salary} id: 99, name: Dept 1797348362408, budget: 1000000.00, total_salary:  [1000.00-->] 1200.00  row: 0x10e6203d0  session: 0x10e630c00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,416 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e630c00)   										 - 2026-12-15 07:26:02,417 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e630c00)   										 - 2026-12-15 07:26:02,417 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Hourly salary follows a change of hourly_rate ✅ (0.01 s)
&emsp;  Scenario: Hourly salary follows a change of hourly_rate  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And an employee of type hourly with name="Hour Rate" hours_worked=40 hourly_rate=25  
&emsp;&emsp;    When the employee hourly_rate is changed to 30  
&emsp;&emsp;    Then the employee salary is 1200  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hourly salary follows a change of hourly_rate
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Hourly salary follows a change of hourly_rate (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e630f30) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,411 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary: None, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1e50  session: 0x10e630f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,411 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1e50  session: 0x10e630f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,411 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1e50  session: 0x10e630f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,411 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1e50  session: 0x10e630f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,412 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000.00  row: 0x10e5f1e50  session: 0x10e630f30  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,412 - logic_logger - INFO
....Department[99] {Update - Adjusting dept: total_salary} id: 99, name: Dept 1797348362408, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e620e50  session: 0x10e630f30  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,412 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e630f30)   										 - 2026-12-15 07:26:02,413 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e630f30)   										 - 2026-12-15 07:26:02,413 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e630c00) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,415 - logic_logger - INFO
..Employee[82] {Update - client} id: 82, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary: 1000.00, hours_worked: 40.0, hourly_rate:  [25.0-->] 30.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1220  session: 0x10e630c00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,415 - logic_logger - INFO
..Employee[82] {Formula salary} id: 82, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary:  [1000.00-->] 1200.00, hours_worked: 40.0, hourly_rate:  [25.0-->] 30.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1220  session: 0x10e630c00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,415 - logic_logger - INFO
..Employee[82] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 82, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary:  [1000.00-->] 1200.00, hours_worked: 40.0, hourly_rate:  [25.0-->] 30.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1220  session: 0x10e630c00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,416 - logic_logger - INFO
..Employee[82] {Prune Formula: military_stipend [['military', 'service_years']]} id: 82, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary:  [1000.00-->] 1200.00, hours_worked: 40.0, hourly_rate:  [25.0-->] 30.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f1220  session: 0x10e630c00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,416 - logic_logger - INFO
..Employee[82] {Formula total_compensation} id: 82, type: hourly, name: Hour Rate 1797348362410, dept_id: 99, salary:  [1000.00-->] 1200.00, hours_worked: 40.0, hourly_rate:  [25.0-->] 30.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation:  [1000.00-->] 1200.00  row: 0x10e5f1220  session: 0x10e630c00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,416 - logic_logger - INFO
....Department[99] {Update - Adjusting dept: total_salary} id: 99, name: Dept 1797348362408, budget: 1000000.00, total_salary:  [1000.00-->] 1200.00  row: 0x10e6203d0  session: 0x10e630c00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,416 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e630c00)   										 - 2026-12-15 07:26:02,417 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e630c00)   										 - 2026-12-15 07:26:02,417 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Each employee type is accepted ✅ (0.01 s)
&emsp;  Scenario: Each employee type is accepted  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type commissioned is created with name="Type Comm" base_salary=1000  
&emsp;&emsp;    Then the request is accepted  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Each employee type is accepted
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Each employee type is accepted (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e631590) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,424 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: commissioned, name: Type Comm 1797348362423, dept_id: 100, salary: None, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: 1000, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f17c0  session: 0x10e631590  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,424 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: commissioned, name: Type Comm 1797348362423, dept_id: 100, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f17c0  session: 0x10e631590  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,424 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: commissioned, name: Type Comm 1797348362423, dept_id: 100, salary: 0, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f17c0  session: 0x10e631590  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,424 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: commissioned, name: Type Comm 1797348362423, dept_id: 100, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f17c0  session: 0x10e631590  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,425 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: commissioned, name: Type Comm 1797348362423, dept_id: 100, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: 1000, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f17c0  session: 0x10e631590  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,425 - logic_logger - INFO
....Department[100] {Update - Adjusting dept: total_salary} id: 100, name: Dept 1797348362421, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e621e10  session: 0x10e631590  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,425 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e631590)   										 - 2026-12-15 07:26:02,426 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e631590)   										 - 2026-12-15 07:26:02,426 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Unknown employee type is rejected ✅ (0.01 s)
&emsp;  Scenario: Unknown employee type is rejected  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type contractor is created with name="Type Bad" salary=1000  
&emsp;&emsp;    Then the request is rejected with "must be salaried, hourly or commissioned"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Unknown employee type is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
    6. Constraint Function: None  
```
**Logic Log** in Scenario: Unknown employee type is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e6318c0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,432 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: contractor, name: Type Bad 1797348362431, dept_id: 101, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1310  session: 0x10e6318c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,432 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: contractor, name: Type Bad 1797348362431, dept_id: 101, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1310  session: 0x10e6318c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,432 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: contractor, name: Type Bad 1797348362431, dept_id: 101, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1310  session: 0x10e6318c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,432 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: contractor, name: Type Bad 1797348362431, dept_id: 101, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f1310  session: 0x10e6318c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,432 - logic_logger - INFO
....Department[101] {Update - Adjusting dept: total_salary} id: 101, name: Dept 1797348362429, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e621a20  session: 0x10e6318c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,433 - logic_logger - INFO
..Employee[None] {Constraint Failure: Employee type (contractor) must be salaried, hourly or commissioned} id: None, type: contractor, name: Type Bad 1797348362431, dept_id: 101, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f1310  session: 0x10e6318c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,433 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Hourly Employees  

&nbsp;
&nbsp;

#### Scenario: Union dues are hours_worked times the union dues_rate ✅ (0.01 s)
&emsp;  Scenario: Union dues are hours_worked times the union dues_rate  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And a union with dues rate 2.5  
&emsp;&emsp;    When an employee of type hourly is created with name="Dues Emp" hours_worked=40 hourly_rate=25 union_id=@union  
&emsp;&emsp;    Then the employee union_dues is 100  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Union dues are hours_worked times the union dues_rate
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Union dues are hours_worked times the union dues_rate (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e632140) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,442 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: hourly, name: Dues Emp 1797348362441, dept_id: 102, salary: None, hours_worked: 40.0, hourly_rate: 25.0, union_id: 14, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f2990  session: 0x10e632140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,442 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: hourly, name: Dues Emp 1797348362441, dept_id: 102, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: 14, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2990  session: 0x10e632140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,442 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: hourly, name: Dues Emp 1797348362441, dept_id: 102, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: 14, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2990  session: 0x10e632140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,442 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: hourly, name: Dues Emp 1797348362441, dept_id: 102, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 14, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2990  session: 0x10e632140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,443 - logic_logger - INFO
..Employee[None] {Formula union_dues} id: None, type: hourly, name: Dues Emp 1797348362441, dept_id: 102, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 14, union_dues: 100.00, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2990  session: 0x10e632140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,443 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: hourly, name: Dues Emp 1797348362441, dept_id: 102, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 14, union_dues: 100.00, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000.00  row: 0x10e5f2990  session: 0x10e632140  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,443 - logic_logger - INFO
....Department[102] {Update - Adjusting dept: total_salary} id: 102, name: Dept 1797348362436, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e4bbe70  session: 0x10e632140  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,443 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e632140)   										 - 2026-12-15 07:26:02,444 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e632140)   										 - 2026-12-15 07:26:02,444 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Union dues follow a change of hours_worked ✅ (0.02 s)
&emsp;  Scenario: Union dues follow a change of hours_worked  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And a union with dues rate 2.5  
&emsp;&emsp;    And an employee of type hourly with name="Dues Hours" hours_worked=40 hourly_rate=25 union_id=@union  
&emsp;&emsp;    When the employee hours_worked is changed to 10  
&emsp;&emsp;    Then the employee union_dues is 25  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Union dues follow a change of hours_worked
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Union dues follow a change of hours_worked (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e631d00) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,470 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: None, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f2120  session: 0x10e631d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,470 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2120  session: 0x10e631d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,471 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2120  session: 0x10e631d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,471 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2120  session: 0x10e631d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,471 - logic_logger - INFO
..Employee[None] {Formula union_dues} id: None, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 100.00, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2120  session: 0x10e631d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,471 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 100.00, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000.00  row: 0x10e5f2120  session: 0x10e631d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,471 - logic_logger - INFO
....Department[104] {Update - Adjusting dept: total_salary} id: 104, name: Dept 1797348362465, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e621860  session: 0x10e631d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,471 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e631d00)   										 - 2026-12-15 07:26:02,472 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e631d00)   										 - 2026-12-15 07:26:02,472 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e631f20) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,475 - logic_logger - INFO
..LaborUnion[16] {Update - client} id: 16, name: Union 1797348362467, dues_rate:  [2.5-->] 5.0  row: 0x10e6217f0  session: 0x10e631f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,475 - logic_logger - INFO
....Employee[86] {Update - Cascading union.dues_rate (,...)} id: 86, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 100.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f15e0  session: 0x10e631f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,476 - logic_logger - INFO
....Employee[86] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'base_salary', 'commission_total', 'salary']]} id: 86, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 100.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f15e0  session: 0x10e631f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,476 - logic_logger - INFO
....Employee[86] {Formula union_dues} id: 86, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues:  [100.00-->] 200.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f15e0  session: 0x10e631f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,476 - logic_logger - INFO
....Employee[86] {Prune Formula: military_stipend [['military', 'service_years']]} id: 86, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues:  [100.00-->] 200.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f15e0  session: 0x10e631f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,476 - logic_logger - INFO
....Employee[86] {Prune Formula: total_compensation [['salary', 'military_stipend', 'military', 'salary']]} id: 86, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues:  [100.00-->] 200.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f15e0  session: 0x10e631f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,476 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e631f20)   										 - 2026-12-15 07:26:02,476 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e631f20)   										 - 2026-12-15 07:26:02,477 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Union dues follow a change of the union dues_rate ✅ (0.02 s)
&emsp;  Scenario: Union dues follow a change of the union dues_rate  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And a union with dues rate 2.5  
&emsp;&emsp;    And an employee of type hourly with name="Dues Rate" hours_worked=40 hourly_rate=25 union_id=@union  
&emsp;&emsp;    When the union dues_rate is changed to 5  
&emsp;&emsp;    Then the employee union_dues is 200  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Union dues follow a change of the union dues_rate
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Union dues follow a change of the union dues_rate (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e631d00) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,470 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: None, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f2120  session: 0x10e631d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,470 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2120  session: 0x10e631d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,471 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2120  session: 0x10e631d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,471 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2120  session: 0x10e631d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,471 - logic_logger - INFO
..Employee[None] {Formula union_dues} id: None, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 100.00, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2120  session: 0x10e631d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,471 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 100.00, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000.00  row: 0x10e5f2120  session: 0x10e631d00  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,471 - logic_logger - INFO
....Department[104] {Update - Adjusting dept: total_salary} id: 104, name: Dept 1797348362465, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e621860  session: 0x10e631d00  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,471 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e631d00)   										 - 2026-12-15 07:26:02,472 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e631d00)   										 - 2026-12-15 07:26:02,472 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e631f20) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,475 - logic_logger - INFO
..LaborUnion[16] {Update - client} id: 16, name: Union 1797348362467, dues_rate:  [2.5-->] 5.0  row: 0x10e6217f0  session: 0x10e631f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,475 - logic_logger - INFO
....Employee[86] {Update - Cascading union.dues_rate (,...)} id: 86, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 100.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f15e0  session: 0x10e631f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,476 - logic_logger - INFO
....Employee[86] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'base_salary', 'commission_total', 'salary']]} id: 86, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues: 100.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f15e0  session: 0x10e631f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,476 - logic_logger - INFO
....Employee[86] {Formula union_dues} id: 86, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues:  [100.00-->] 200.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f15e0  session: 0x10e631f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,476 - logic_logger - INFO
....Employee[86] {Prune Formula: military_stipend [['military', 'service_years']]} id: 86, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues:  [100.00-->] 200.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f15e0  session: 0x10e631f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,476 - logic_logger - INFO
....Employee[86] {Prune Formula: total_compensation [['salary', 'military_stipend', 'military', 'salary']]} id: 86, type: hourly, name: Dues Rate 1797348362470, dept_id: 104, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 16, union_dues:  [100.00-->] 200.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f15e0  session: 0x10e631f20  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,476 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e631f20)   										 - 2026-12-15 07:26:02,476 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e631f20)   										 - 2026-12-15 07:26:02,477 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Hourly employee with no union pays no dues ✅ (0.01 s)
&emsp;  Scenario: Hourly employee with no union pays no dues  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type hourly is created with name="No Union" hours_worked=40 hourly_rate=25  
&emsp;&emsp;    Then the employee union_dues is 0  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hourly employee with no union pays no dues
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Hourly employee with no union pays no dues (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e631150) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,484 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: hourly, name: No Union 1797348362483, dept_id: 105, salary: None, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1c70  session: 0x10e631150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,484 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: hourly, name: No Union 1797348362483, dept_id: 105, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1c70  session: 0x10e631150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,484 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: hourly, name: No Union 1797348362483, dept_id: 105, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1c70  session: 0x10e631150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,484 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: hourly, name: No Union 1797348362483, dept_id: 105, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1c70  session: 0x10e631150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,484 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: hourly, name: No Union 1797348362483, dept_id: 105, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000.00  row: 0x10e5f1c70  session: 0x10e631150  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,484 - logic_logger - INFO
....Department[105] {Update - Adjusting dept: total_salary} id: 105, name: Dept 1797348362481, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e6200c0  session: 0x10e631150  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,484 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e631150)   										 - 2026-12-15 07:26:02,485 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e631150)   										 - 2026-12-15 07:26:02,486 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Removing the union resets dues to zero ✅ (0.01 s)
&emsp;  Scenario: Removing the union resets dues to zero  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And a union with dues rate 2.5  
&emsp;&emsp;    And an employee of type hourly with name="Leave Union" hours_worked=40 hourly_rate=25 union_id=@union  
&emsp;&emsp;    When the employee union_id is changed to null  
&emsp;&emsp;    Then the employee union_dues is 0  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Removing the union resets dues to zero
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Removing the union resets dues to zero (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e631260) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,495 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: hourly, name: Leave Union 1797348362494, dept_id: 106, salary: None, hours_worked: 40.0, hourly_rate: 25.0, union_id: 17, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f2c60  session: 0x10e631260  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,495 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: hourly, name: Leave Union 1797348362494, dept_id: 106, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: 17, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2c60  session: 0x10e631260  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,495 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: hourly, name: Leave Union 1797348362494, dept_id: 106, salary: 0, hours_worked: 40.0, hourly_rate: 25.0, union_id: 17, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2c60  session: 0x10e631260  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,495 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: hourly, name: Leave Union 1797348362494, dept_id: 106, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 17, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2c60  session: 0x10e631260  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,496 - logic_logger - INFO
..Employee[None] {Formula union_dues} id: None, type: hourly, name: Leave Union 1797348362494, dept_id: 106, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 17, union_dues: 100.00, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2c60  session: 0x10e631260  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,496 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: hourly, name: Leave Union 1797348362494, dept_id: 106, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id: 17, union_dues: 100.00, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000.00  row: 0x10e5f2c60  session: 0x10e631260  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,496 - logic_logger - INFO
....Department[106] {Update - Adjusting dept: total_salary} id: 106, name: Dept 1797348362489, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e621a90  session: 0x10e631260  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,496 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e631260)   										 - 2026-12-15 07:26:02,497 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e631260)   										 - 2026-12-15 07:26:02,497 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e6309e0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,499 - logic_logger - INFO
..Employee[88] {Update - client} id: 88, type: hourly, name: Leave Union 1797348362494, dept_id: 106, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id:  [17-->] None, union_dues: 100.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f24e0  session: 0x10e6309e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,499 - logic_logger - INFO
..Employee[88] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'base_salary', 'commission_total', 'salary']]} id: 88, type: hourly, name: Leave Union 1797348362494, dept_id: 106, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id:  [17-->] None, union_dues: 100.00, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f24e0  session: 0x10e6309e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,499 - logic_logger - INFO
..Employee[88] {Formula union_dues} id: 88, type: hourly, name: Leave Union 1797348362494, dept_id: 106, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id:  [17-->] None, union_dues:  [100.00-->] 0, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f24e0  session: 0x10e6309e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,500 - logic_logger - INFO
..Employee[88] {Prune Formula: military_stipend [['military', 'service_years']]} id: 88, type: hourly, name: Leave Union 1797348362494, dept_id: 106, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id:  [17-->] None, union_dues:  [100.00-->] 0, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f24e0  session: 0x10e6309e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,500 - logic_logger - INFO
..Employee[88] {Prune Formula: total_compensation [['salary', 'military_stipend', 'military', 'salary']]} id: 88, type: hourly, name: Leave Union 1797348362494, dept_id: 106, salary: 1000.00, hours_worked: 40.0, hourly_rate: 25.0, union_id:  [17-->] None, union_dues:  [100.00-->] 0, base_salary: None, commission_total: 0.00, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0.00, total_compensation: 1000.00  row: 0x10e5f24e0  session: 0x10e6309e0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,500 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e6309e0)   										 - 2026-12-15 07:26:02,500 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e6309e0)   										 - 2026-12-15 07:26:02,500 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Hourly salary equal to 5000 is accepted ✅ (0.01 s)
&emsp;  Scenario: Hourly salary equal to 5000 is accepted  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type hourly is created with name="Cap Emp" hours_worked=100 hourly_rate=50  
&emsp;&emsp;    Then the request is accepted  
&emsp;&emsp;    And the employee salary is 5000  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hourly salary equal to 5000 is accepted
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Hourly salary equal to 5000 is accepted (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e6307c0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,508 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: hourly, name: Cap Emp 1797348362507, dept_id: 107, salary: None, hours_worked: 100.0, hourly_rate: 50.0, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1e50  session: 0x10e6307c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,508 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: hourly, name: Cap Emp 1797348362507, dept_id: 107, salary: 0, hours_worked: 100.0, hourly_rate: 50.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1e50  session: 0x10e6307c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,508 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: hourly, name: Cap Emp 1797348362507, dept_id: 107, salary: 0, hours_worked: 100.0, hourly_rate: 50.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1e50  session: 0x10e6307c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,508 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: hourly, name: Cap Emp 1797348362507, dept_id: 107, salary: 5000.00, hours_worked: 100.0, hourly_rate: 50.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1e50  session: 0x10e6307c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,508 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: hourly, name: Cap Emp 1797348362507, dept_id: 107, salary: 5000.00, hours_worked: 100.0, hourly_rate: 50.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 5000.00  row: 0x10e5f1e50  session: 0x10e6307c0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,508 - logic_logger - INFO
....Department[107] {Update - Adjusting dept: total_salary} id: 107, name: Dept 1797348362504, budget: 1000000.00, total_salary:  [0.00-->] 5000.00  row: 0x10e74cec0  session: 0x10e6307c0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,508 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e6307c0)   										 - 2026-12-15 07:26:02,509 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e6307c0)   										 - 2026-12-15 07:26:02,510 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Hourly salary above 5000 is rejected ✅ (0.01 s)
&emsp;  Scenario: Hourly salary above 5000 is rejected  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type hourly is created with name="Cap Over" hours_worked=100 hourly_rate=50.01  
&emsp;&emsp;    Then the request is rejected with "Hourly salary"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hourly salary above 5000 is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Constraint Employee._hourly_salary_within_cap Function: _hourly_salary_within_cap  
    5. Derive Employee.military_stipend as Formula (3): <function>  
    6. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Hourly salary above 5000 is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e4c3bd0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,517 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: hourly, name: Cap Over 1797348362516, dept_id: 108, salary: None, hours_worked: 100.0, hourly_rate: 50.01, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f2e40  session: 0x10e4c3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,517 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: hourly, name: Cap Over 1797348362516, dept_id: 108, salary: 0, hours_worked: 100.0, hourly_rate: 50.01, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2e40  session: 0x10e4c3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,517 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: hourly, name: Cap Over 1797348362516, dept_id: 108, salary: 0, hours_worked: 100.0, hourly_rate: 50.01, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2e40  session: 0x10e4c3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,517 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: hourly, name: Cap Over 1797348362516, dept_id: 108, salary: 5001.00, hours_worked: 100.0, hourly_rate: 50.01, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2e40  session: 0x10e4c3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,518 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: hourly, name: Cap Over 1797348362516, dept_id: 108, salary: 5001.00, hours_worked: 100.0, hourly_rate: 50.01, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 5001.00  row: 0x10e5f2e40  session: 0x10e4c3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,518 - logic_logger - INFO
....Department[108] {Update - Adjusting dept: total_salary} id: 108, name: Dept 1797348362514, budget: 1000000.00, total_salary:  [0.00-->] 5001.00  row: 0x10e620360  session: 0x10e4c3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,518 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee._hourly_salary_within_cap): Hourly salary (5001.00) exceeds the weekly maximum} id: None, type: hourly, name: Cap Over 1797348362516, dept_id: 108, salary: 5001.00, hours_worked: 100.0, hourly_rate: 50.01, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 5001.00  row: 0x10e5f2e40  session: 0x10e4c3bd0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,519 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Only hourly employees may have a union ✅ (0.01 s)
&emsp;  Scenario: Only hourly employees may have a union  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And a union with dues rate 2.5  
&emsp;&emsp;    When an employee of type salaried is created with name="Union Sal" salary=1000 union_id=@union  
&emsp;&emsp;    Then the request is rejected with "Only hourly employees may have a union_id"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Only hourly employees may have a union
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Constraint Function: None  
    5. Derive Employee.military_stipend as Formula (3): <function>  
    6. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Only hourly employees may have a union (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e4c3240) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,526 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Union Sal 1797348362526, dept_id: 109, salary: 1000, hours_worked: None, hourly_rate: None, union_id: 18, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f15e0  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,526 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Union Sal 1797348362526, dept_id: 109, salary: 1000, hours_worked: None, hourly_rate: None, union_id: 18, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f15e0  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,527 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Union Sal 1797348362526, dept_id: 109, salary: 1000, hours_worked: None, hourly_rate: None, union_id: 18, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f15e0  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,527 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Union Sal 1797348362526, dept_id: 109, salary: 1000, hours_worked: None, hourly_rate: None, union_id: 18, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f15e0  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,527 - logic_logger - INFO
....Department[109] {Update - Adjusting dept: total_salary} id: 109, name: Dept 1797348362521, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e6214e0  session: 0x10e4c3240  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,527 - logic_logger - INFO
..Employee[None] {Constraint Failure: Only hourly employees may have a union_id} id: None, type: salaried, name: Union Sal 1797348362526, dept_id: 109, salary: 1000, hours_worked: None, hourly_rate: None, union_id: 18, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f15e0  session: 0x10e4c3240  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,528 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Hourly employee may have a union ✅ (0.01 s)
&emsp;  Scenario: Hourly employee may have a union  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And a union with dues rate 2.5  
&emsp;&emsp;    When an employee of type hourly is created with name="Union Hour" hours_worked=1 hourly_rate=1 union_id=@union  
&emsp;&emsp;    Then the request is accepted  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hourly employee may have a union
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Hourly employee may have a union (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e631480) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,536 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: hourly, name: Union Hour 1797348362535, dept_id: 110, salary: None, hours_worked: 1.0, hourly_rate: 1.0, union_id: 19, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f2d50  session: 0x10e631480  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,536 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: hourly, name: Union Hour 1797348362535, dept_id: 110, salary: 0, hours_worked: 1.0, hourly_rate: 1.0, union_id: 19, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2d50  session: 0x10e631480  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,536 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: hourly, name: Union Hour 1797348362535, dept_id: 110, salary: 0, hours_worked: 1.0, hourly_rate: 1.0, union_id: 19, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2d50  session: 0x10e631480  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,536 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: hourly, name: Union Hour 1797348362535, dept_id: 110, salary: 1.00, hours_worked: 1.0, hourly_rate: 1.0, union_id: 19, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2d50  session: 0x10e631480  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,536 - logic_logger - INFO
..Employee[None] {Formula union_dues} id: None, type: hourly, name: Union Hour 1797348362535, dept_id: 110, salary: 1.00, hours_worked: 1.0, hourly_rate: 1.0, union_id: 19, union_dues: 2.50, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f2d50  session: 0x10e631480  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,536 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: hourly, name: Union Hour 1797348362535, dept_id: 110, salary: 1.00, hours_worked: 1.0, hourly_rate: 1.0, union_id: 19, union_dues: 2.50, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1.00  row: 0x10e5f2d50  session: 0x10e631480  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,536 - logic_logger - INFO
....Department[110] {Update - Adjusting dept: total_salary} id: 110, name: Dept 1797348362530, budget: 1000000.00, total_salary:  [0.00-->] 1.00  row: 0x10e621b00  session: 0x10e631480  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,536 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e631480)   										 - 2026-12-15 07:26:02,537 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e631480)   										 - 2026-12-15 07:26:02,538 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Hours worked are rejected for a non-hourly employee ✅ (0.01 s)
&emsp;  Scenario: Hours worked are rejected for a non-hourly employee  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type salaried is created with name="Hours Sal" salary=1000 hours_worked=5  
&emsp;&emsp;    Then the request is rejected with "apply only to hourly employees"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Hours worked are rejected for a non-hourly employee
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Constraint Function: None  
    6. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Hours worked are rejected for a non-hourly employee (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e6319d0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,544 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Hours Sal 1797348362543, dept_id: 111, salary: 1000, hours_worked: 5.0, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f14f0  session: 0x10e6319d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,544 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Hours Sal 1797348362543, dept_id: 111, salary: 1000, hours_worked: 5.0, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f14f0  session: 0x10e6319d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,544 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Hours Sal 1797348362543, dept_id: 111, salary: 1000, hours_worked: 5.0, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f14f0  session: 0x10e6319d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,544 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Hours Sal 1797348362543, dept_id: 111, salary: 1000, hours_worked: 5.0, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f14f0  session: 0x10e6319d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,544 - logic_logger - INFO
....Department[111] {Update - Adjusting dept: total_salary} id: 111, name: Dept 1797348362540, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e621940  session: 0x10e6319d0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,544 - logic_logger - INFO
..Employee[None] {Constraint Failure: hours_worked and hourly_rate apply only to hourly employees} id: None, type: salaried, name: Hours Sal 1797348362543, dept_id: 111, salary: 1000, hours_worked: 5.0, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f14f0  session: 0x10e6319d0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,545 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

### Feature: Military Employees  

&nbsp;
&nbsp;

#### Scenario: Military stipend is service_years times 100 ✅ (0.01 s)
&emsp;  Scenario: Military stipend is service_years times 100  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type salaried is created with name="Mil Emp" salary=50000 military="yes" branch="Navy" rank="Captain" service_years=8  
&emsp;&emsp;    Then the employee military_stipend is 800  
&emsp;&emsp;    And the employee total_compensation is 50800  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Military stipend is service_years times 100
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Military stipend is service_years times 100 (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e631bf0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,551 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Mil Emp 1797348362550, dept_id: 112, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: yes, branch: Navy, rank: Captain, service_years: 8, military_stipend: None, total_compensation: None  row: 0x10e5f3110  session: 0x10e631bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,551 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Mil Emp 1797348362550, dept_id: 112, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Navy, rank: Captain, service_years: 8, military_stipend: 0, total_compensation: 0  row: 0x10e5f3110  session: 0x10e631bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,551 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Mil Emp 1797348362550, dept_id: 112, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Navy, rank: Captain, service_years: 8, military_stipend: 0, total_compensation: 0  row: 0x10e5f3110  session: 0x10e631bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,551 - logic_logger - INFO
..Employee[None] {Formula military_stipend} id: None, type: salaried, name: Mil Emp 1797348362550, dept_id: 112, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Navy, rank: Captain, service_years: 8, military_stipend: 800.00, total_compensation: 0  row: 0x10e5f3110  session: 0x10e631bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,552 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Mil Emp 1797348362550, dept_id: 112, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Navy, rank: Captain, service_years: 8, military_stipend: 800.00, total_compensation: 50800.00  row: 0x10e5f3110  session: 0x10e631bf0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,552 - logic_logger - INFO
....Department[112] {Update - Adjusting dept: total_salary} id: 112, name: Dept 1797348362548, budget: 1000000.00, total_salary:  [0.00-->] 50000.00  row: 0x10e74d7f0  session: 0x10e631bf0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,552 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e631bf0)   										 - 2026-12-15 07:26:02,552 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e631bf0)   										 - 2026-12-15 07:26:02,553 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Stipend follows a change of service_years ✅ (0.01 s)
&emsp;  Scenario: Stipend follows a change of service_years  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And an employee of type salaried with name="Mil Years" salary=50000 military="yes" branch="Army" rank="Major" service_years=8  
&emsp;&emsp;    When the employee service_years is changed to 10  
&emsp;&emsp;    Then the employee military_stipend is 1000  
&emsp;&emsp;    And the employee total_compensation is 51000  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Stipend follows a change of service_years
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Stipend follows a change of service_years (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e630490) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,561 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Mil Years 1797348362560, dept_id: 113, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: yes, branch: Army, rank: Major, service_years: 8, military_stipend: None, total_compensation: None  row: 0x10e5f32f0  session: 0x10e630490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,561 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Mil Years 1797348362560, dept_id: 113, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Major, service_years: 8, military_stipend: 0, total_compensation: 0  row: 0x10e5f32f0  session: 0x10e630490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,561 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Mil Years 1797348362560, dept_id: 113, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Major, service_years: 8, military_stipend: 0, total_compensation: 0  row: 0x10e5f32f0  session: 0x10e630490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,561 - logic_logger - INFO
..Employee[None] {Formula military_stipend} id: None, type: salaried, name: Mil Years 1797348362560, dept_id: 113, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Major, service_years: 8, military_stipend: 800.00, total_compensation: 0  row: 0x10e5f32f0  session: 0x10e630490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,562 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Mil Years 1797348362560, dept_id: 113, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Army, rank: Major, service_years: 8, military_stipend: 800.00, total_compensation: 50800.00  row: 0x10e5f32f0  session: 0x10e630490  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,562 - logic_logger - INFO
....Department[113] {Update - Adjusting dept: total_salary} id: 113, name: Dept 1797348362558, budget: 1000000.00, total_salary:  [0.00-->] 50000.00  row: 0x10e74da20  session: 0x10e630490  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,562 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e630490)   										 - 2026-12-15 07:26:02,563 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e630490)   										 - 2026-12-15 07:26:02,563 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e632250) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,565 - logic_logger - INFO
..Employee[92] {Update - client} id: 92, type: salaried, name: Mil Years 1797348362560, dept_id: 113, salary: 50000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: yes, branch: Army, rank: Major, service_years:  [8-->] 10, military_stipend: 800.00, total_compensation: 50800.00  row: 0x10e5f34d0  session: 0x10e632250  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,565 - logic_logger - INFO
..Employee[92] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'base_salary', 'commission_total', 'salary']]} id: 92, type: salaried, name: Mil Years 1797348362560, dept_id: 113, salary: 50000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: yes, branch: Army, rank: Major, service_years:  [8-->] 10, military_stipend: 800.00, total_compensation: 50800.00  row: 0x10e5f34d0  session: 0x10e632250  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,565 - logic_logger - INFO
..Employee[92] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 92, type: salaried, name: Mil Years 1797348362560, dept_id: 113, salary: 50000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: yes, branch: Army, rank: Major, service_years:  [8-->] 10, military_stipend: 800.00, total_compensation: 50800.00  row: 0x10e5f34d0  session: 0x10e632250  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,565 - logic_logger - INFO
..Employee[92] {Formula military_stipend} id: 92, type: salaried, name: Mil Years 1797348362560, dept_id: 113, salary: 50000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: yes, branch: Army, rank: Major, service_years:  [8-->] 10, military_stipend:  [800.00-->] 1000.00, total_compensation: 50800.00  row: 0x10e5f34d0  session: 0x10e632250  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,566 - logic_logger - INFO
..Employee[92] {Formula total_compensation} id: 92, type: salaried, name: Mil Years 1797348362560, dept_id: 113, salary: 50000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: yes, branch: Army, rank: Major, service_years:  [8-->] 10, military_stipend:  [800.00-->] 1000.00, total_compensation:  [50800.00-->] 51000.00  row: 0x10e5f34d0  session: 0x10e632250  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,566 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e632250)   										 - 2026-12-15 07:26:02,566 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e632250)   										 - 2026-12-15 07:26:02,566 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Leaving the military removes the stipend ✅ (0.01 s)
&emsp;  Scenario: Leaving the military removes the stipend  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And an employee of type salaried with name="Mil Leave" salary=50000 military="yes" branch="Marines" rank="Sergeant" service_years=4  
&emsp;&emsp;    When the employee leaves the military  
&emsp;&emsp;    Then the employee military_stipend is 0  
&emsp;&emsp;    And the employee total_compensation is 50000  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Leaving the military removes the stipend
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Leaving the military removes the stipend (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e6327a0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,575 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Mil Leave 1797348362574, dept_id: 114, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: yes, branch: Marines, rank: Sergeant, service_years: 4, military_stipend: None, total_compensation: None  row: 0x10e5f35c0  session: 0x10e6327a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,575 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Mil Leave 1797348362574, dept_id: 114, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Marines, rank: Sergeant, service_years: 4, military_stipend: 0, total_compensation: 0  row: 0x10e5f35c0  session: 0x10e6327a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,575 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Mil Leave 1797348362574, dept_id: 114, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Marines, rank: Sergeant, service_years: 4, military_stipend: 0, total_compensation: 0  row: 0x10e5f35c0  session: 0x10e6327a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,575 - logic_logger - INFO
..Employee[None] {Formula military_stipend} id: None, type: salaried, name: Mil Leave 1797348362574, dept_id: 114, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Marines, rank: Sergeant, service_years: 4, military_stipend: 400.00, total_compensation: 0  row: 0x10e5f35c0  session: 0x10e6327a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,576 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Mil Leave 1797348362574, dept_id: 114, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Marines, rank: Sergeant, service_years: 4, military_stipend: 400.00, total_compensation: 50400.00  row: 0x10e5f35c0  session: 0x10e6327a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,576 - logic_logger - INFO
....Department[114] {Update - Adjusting dept: total_salary} id: 114, name: Dept 1797348362571, budget: 1000000.00, total_salary:  [0.00-->] 50000.00  row: 0x10e4bbd20  session: 0x10e6327a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,576 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e6327a0)   										 - 2026-12-15 07:26:02,577 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e6327a0)   										 - 2026-12-15 07:26:02,577 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e4c2470) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,579 - logic_logger - INFO
..Employee[93] {Update - client} id: 93, type: salaried, name: Mil Leave 1797348362574, dept_id: 114, salary: 50000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military:  [yes-->] no, branch:  [Marines-->] None, rank:  [Sergeant-->] None, service_years:  [4-->] None, military_stipend: 400.00, total_compensation: 50400.00  row: 0x10e5f33e0  session: 0x10e4c2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,580 - logic_logger - INFO
..Employee[93] {Prune Formula: salary [['type', 'hours_worked', 'hourly_rate', 'base_salary', 'commission_total', 'salary']]} id: 93, type: salaried, name: Mil Leave 1797348362574, dept_id: 114, salary: 50000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military:  [yes-->] no, branch:  [Marines-->] None, rank:  [Sergeant-->] None, service_years:  [4-->] None, military_stipend: 400.00, total_compensation: 50400.00  row: 0x10e5f33e0  session: 0x10e4c2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,580 - logic_logger - INFO
..Employee[93] {Prune Formula: union_dues [['type', 'hours_worked', 'union', 'union.dues_rate']]} id: 93, type: salaried, name: Mil Leave 1797348362574, dept_id: 114, salary: 50000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military:  [yes-->] no, branch:  [Marines-->] None, rank:  [Sergeant-->] None, service_years:  [4-->] None, military_stipend: 400.00, total_compensation: 50400.00  row: 0x10e5f33e0  session: 0x10e4c2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,580 - logic_logger - INFO
..Employee[93] {Formula military_stipend} id: 93, type: salaried, name: Mil Leave 1797348362574, dept_id: 114, salary: 50000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military:  [yes-->] no, branch:  [Marines-->] None, rank:  [Sergeant-->] None, service_years:  [4-->] None, military_stipend:  [400.00-->] 0, total_compensation: 50400.00  row: 0x10e5f33e0  session: 0x10e4c2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,580 - logic_logger - INFO
..Employee[93] {Formula total_compensation} id: 93, type: salaried, name: Mil Leave 1797348362574, dept_id: 114, salary: 50000.00, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military:  [yes-->] no, branch:  [Marines-->] None, rank:  [Sergeant-->] None, service_years:  [4-->] None, military_stipend:  [400.00-->] 0, total_compensation:  [50400.00-->] 50000.00  row: 0x10e5f33e0  session: 0x10e4c2470  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,580 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c2470)   										 - 2026-12-15 07:26:02,580 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c2470)   										 - 2026-12-15 07:26:02,581 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Non-military total compensation equals salary ✅ (0.01 s)
&emsp;  Scenario: Non-military total compensation equals salary  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type salaried is created with name="Civ Emp" salary=50000  
&emsp;&emsp;    Then the employee total_compensation is 50000  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Non-military total compensation equals salary
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Non-military total compensation equals salary (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e4c3ac0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,588 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Civ Emp 1797348362588, dept_id: 115, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f36b0  session: 0x10e4c3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,588 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Civ Emp 1797348362588, dept_id: 115, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f36b0  session: 0x10e4c3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,589 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Civ Emp 1797348362588, dept_id: 115, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f36b0  session: 0x10e4c3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,589 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Civ Emp 1797348362588, dept_id: 115, salary: 50000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 50000  row: 0x10e5f36b0  session: 0x10e4c3ac0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,589 - logic_logger - INFO
....Department[115] {Update - Adjusting dept: total_salary} id: 115, name: Dept 1797348362585, budget: 1000000.00, total_salary:  [0.00-->] 50000.00  row: 0x10e6204b0  session: 0x10e4c3ac0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,589 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3ac0)   										 - 2026-12-15 07:26:02,590 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3ac0)   										 - 2026-12-15 07:26:02,590 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Military total compensation follows a salary change ✅ (0.01 s)
&emsp;  Scenario: Military total compensation follows a salary change  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    And an employee of type hourly with name="Mil Hourly" hours_worked=10 hourly_rate=10 military="yes" branch="Air Force" rank="Airman" service_years=2  
&emsp;&emsp;    When the employee hours_worked is changed to 20  
&emsp;&emsp;    Then the employee total_compensation is 400  

<details markdown>
<summary>Rules exercised and logic log (2 transactions)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Military total compensation follows a salary change
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Military total compensation follows a salary change (2 transactions)
```
Logic Phase:		ROW LOGIC		(session=0x10e4c3680) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,597 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: hourly, name: Mil Hourly 1797348362596, dept_id: 116, salary: None, hours_worked: 10.0, hourly_rate: 10.0, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: yes, branch: Air Force, rank: Airman, service_years: 2, military_stipend: None, total_compensation: None  row: 0x10e5f3890  session: 0x10e4c3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,597 - logic_logger - INFO
..Employee[None] {server_defaults: salary union_dues commission_total order_count military_stipend total_compensation } id: None, type: hourly, name: Mil Hourly 1797348362596, dept_id: 116, salary: 0, hours_worked: 10.0, hourly_rate: 10.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Air Force, rank: Airman, service_years: 2, military_stipend: 0, total_compensation: 0  row: 0x10e5f3890  session: 0x10e4c3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,597 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: hourly, name: Mil Hourly 1797348362596, dept_id: 116, salary: 0, hours_worked: 10.0, hourly_rate: 10.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Air Force, rank: Airman, service_years: 2, military_stipend: 0, total_compensation: 0  row: 0x10e5f3890  session: 0x10e4c3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,597 - logic_logger - INFO
..Employee[None] {Formula salary} id: None, type: hourly, name: Mil Hourly 1797348362596, dept_id: 116, salary: 100.00, hours_worked: 10.0, hourly_rate: 10.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Air Force, rank: Airman, service_years: 2, military_stipend: 0, total_compensation: 0  row: 0x10e5f3890  session: 0x10e4c3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,598 - logic_logger - INFO
..Employee[None] {Formula military_stipend} id: None, type: hourly, name: Mil Hourly 1797348362596, dept_id: 116, salary: 100.00, hours_worked: 10.0, hourly_rate: 10.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Air Force, rank: Airman, service_years: 2, military_stipend: 200.00, total_compensation: 0  row: 0x10e5f3890  session: 0x10e4c3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,598 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: hourly, name: Mil Hourly 1797348362596, dept_id: 116, salary: 100.00, hours_worked: 10.0, hourly_rate: 10.0, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Air Force, rank: Airman, service_years: 2, military_stipend: 200.00, total_compensation: 300.00  row: 0x10e5f3890  session: 0x10e4c3680  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,598 - logic_logger - INFO
....Department[116] {Update - Adjusting dept: total_salary} id: 116, name: Dept 1797348362594, budget: 1000000.00, total_salary:  [0.00-->] 100.00  row: 0x10e621780  session: 0x10e4c3680  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,598 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3680)   										 - 2026-12-15 07:26:02,599 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3680)   										 - 2026-12-15 07:26:02,599 - logic_logger - INFO


Logic Phase:		ROW LOGIC		(session=0x10e4c3bd0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,602 - logic_logger - INFO
..Employee[95] {Update - client} id: 95, type: hourly, name: Mil Hourly 1797348362596, dept_id: 116, salary: 100.00, hours_worked:  [10.0-->] 20.0, hourly_rate: 10.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: yes, branch: Air Force, rank: Airman, service_years: 2, military_stipend: 200.00, total_compensation: 300.00  row: 0x10e5f32f0  session: 0x10e4c3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,602 - logic_logger - INFO
..Employee[95] {Formula salary} id: 95, type: hourly, name: Mil Hourly 1797348362596, dept_id: 116, salary:  [100.00-->] 200.00, hours_worked:  [10.0-->] 20.0, hourly_rate: 10.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: yes, branch: Air Force, rank: Airman, service_years: 2, military_stipend: 200.00, total_compensation: 300.00  row: 0x10e5f32f0  session: 0x10e4c3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,602 - logic_logger - INFO
..Employee[95] {Prune Formula: military_stipend [['military', 'service_years']]} id: 95, type: hourly, name: Mil Hourly 1797348362596, dept_id: 116, salary:  [100.00-->] 200.00, hours_worked:  [10.0-->] 20.0, hourly_rate: 10.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: yes, branch: Air Force, rank: Airman, service_years: 2, military_stipend: 200.00, total_compensation: 300.00  row: 0x10e5f32f0  session: 0x10e4c3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,602 - logic_logger - INFO
..Employee[95] {Formula total_compensation} id: 95, type: hourly, name: Mil Hourly 1797348362596, dept_id: 116, salary:  [100.00-->] 200.00, hours_worked:  [10.0-->] 20.0, hourly_rate: 10.0, union_id: None, union_dues: 0.00, base_salary: None, commission_total: 0.00, order_count: 0, military: yes, branch: Air Force, rank: Airman, service_years: 2, military_stipend: 200.00, total_compensation:  [300.00-->] 400.00  row: 0x10e5f32f0  session: 0x10e4c3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,602 - logic_logger - INFO
....Department[116] {Update - Adjusting dept: total_salary} id: 116, name: Dept 1797348362594, budget: 1000000.00, total_salary:  [100.00-->] 200.00  row: 0x10e6216a0  session: 0x10e4c3bd0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,602 - logic_logger - INFO
Logic Phase:		COMMIT LOGIC		(session=0x10e4c3bd0)   										 - 2026-12-15 07:26:02,603 - logic_logger - INFO
Logic Phase:		AFTER_FLUSH LOGIC	(session=0x10e4c3bd0)   										 - 2026-12-15 07:26:02,603 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Unknown branch is rejected ✅ (0.01 s)
&emsp;  Scenario: Unknown branch is rejected  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type salaried is created with name="Bad Branch" salary=1000 military="yes" branch="Space Force" rank="Cadet" service_years=1  
&emsp;&emsp;    Then the request is rejected with "must be Army, Navy"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Unknown branch is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
    6. Constraint Function: None  
```
**Logic Log** in Scenario: Unknown branch is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e632360) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,610 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Bad Branch 1797348362610, dept_id: 117, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: yes, branch: Space Force, rank: Cadet, service_years: 1, military_stipend: None, total_compensation: None  row: 0x10e5f37a0  session: 0x10e632360  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,611 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Bad Branch 1797348362610, dept_id: 117, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Space Force, rank: Cadet, service_years: 1, military_stipend: 0, total_compensation: 0  row: 0x10e5f37a0  session: 0x10e632360  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,611 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Bad Branch 1797348362610, dept_id: 117, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Space Force, rank: Cadet, service_years: 1, military_stipend: 0, total_compensation: 0  row: 0x10e5f37a0  session: 0x10e632360  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,611 - logic_logger - INFO
..Employee[None] {Formula military_stipend} id: None, type: salaried, name: Bad Branch 1797348362610, dept_id: 117, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Space Force, rank: Cadet, service_years: 1, military_stipend: 100.00, total_compensation: 0  row: 0x10e5f37a0  session: 0x10e632360  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,611 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Bad Branch 1797348362610, dept_id: 117, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Space Force, rank: Cadet, service_years: 1, military_stipend: 100.00, total_compensation: 1100.00  row: 0x10e5f37a0  session: 0x10e632360  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,611 - logic_logger - INFO
....Department[117] {Update - Adjusting dept: total_salary} id: 117, name: Dept 1797348362607, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e621240  session: 0x10e632360  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,611 - logic_logger - INFO
..Employee[None] {Constraint Failure: branch (Space Force) must be Army, Navy, Air Force, Marines or Coast Guard} id: None, type: salaried, name: Bad Branch 1797348362610, dept_id: 117, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: yes, branch: Space Force, rank: Cadet, service_years: 1, military_stipend: 100.00, total_compensation: 1100.00  row: 0x10e5f37a0  session: 0x10e632360  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,612 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Military columns on a non-military employee are rejected ✅ (0.01 s)
&emsp;  Scenario: Military columns on a non-military employee are rejected  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type salaried is created with name="Civ Branch" salary=1000 branch="Navy"  
&emsp;&emsp;    Then the request is rejected with "apply only to military employees"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Military columns on a non-military employee are rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Derive Employee.military_stipend as Formula (3): <function>  
    5. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
    6. Constraint Function: None  
```
**Logic Log** in Scenario: Military columns on a non-military employee are rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e6316a0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,618 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Civ Branch 1797348362617, dept_id: 118, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: None, branch: Navy, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f3020  session: 0x10e6316a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,618 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Civ Branch 1797348362617, dept_id: 118, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: Navy, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f3020  session: 0x10e6316a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,618 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Civ Branch 1797348362617, dept_id: 118, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: Navy, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f3020  session: 0x10e6316a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,618 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Civ Branch 1797348362617, dept_id: 118, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: Navy, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f3020  session: 0x10e6316a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,618 - logic_logger - INFO
....Department[118] {Update - Adjusting dept: total_salary} id: 118, name: Dept 1797348362614, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e621a90  session: 0x10e6316a0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,619 - logic_logger - INFO
..Employee[None] {Constraint Failure: branch, rank and service_years apply only to military employees} id: None, type: salaried, name: Civ Branch 1797348362617, dept_id: 118, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: None, branch: Navy, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f3020  session: 0x10e6316a0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,619 - logic_logger - INFO

```
</details>

&nbsp;
&nbsp;

#### Scenario: Unknown military value is rejected ✅ (0.01 s)
&emsp;  Scenario: Unknown military value is rejected  
&emsp;&emsp;    Given a department with budget 1000000  
&emsp;&emsp;    When an employee of type salaried is created with name="Bad Mil" salary=1000 military="maybe"  
&emsp;&emsp;    Then the request is rejected with "military must be yes or no"  

<details markdown>
<summary>Rules exercised and logic log (1 transaction)</summary>


&nbsp;
&nbsp;


**Rules Used** in Scenario: Unknown military value is rejected
```
  Department  
    1. Derive Department.total_salary as Sum(Employee.salary Where  - None)  
  Employee  
    2. Derive Employee.union_dues as Formula (2): <function>  
    3. Derive Employee.salary as Formula (1): <function>  
    4. Constraint Employee._military_valid Function: _military_valid  
    5. Derive Employee.military_stipend as Formula (3): <function>  
    6. Derive Employee.total_compensation as Formula (4): as_expression=lambda row: row.salary + row.milita [...]  
```
**Logic Log** in Scenario: Unknown military value is rejected (1 transaction)
```
Logic Phase:		ROW LOGIC		(session=0x10e6317b0) (sqlalchemy before_flush)			 - 2026-12-15 07:26:02,625 - logic_logger - INFO
..Employee[None] {Insert - client} id: None, type: salaried, name: Bad Mil 1797348362624, dept_id: 119, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: None, base_salary: None, commission_total: None, order_count: None, military: maybe, branch: None, rank: None, service_years: None, military_stipend: None, total_compensation: None  row: 0x10e5f1c70  session: 0x10e6317b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,625 - logic_logger - INFO
..Employee[None] {server_defaults: union_dues commission_total order_count military_stipend total_compensation } id: None, type: salaried, name: Bad Mil 1797348362624, dept_id: 119, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: maybe, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1c70  session: 0x10e6317b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,625 - logic_logger - INFO
..Employee[None] {server aggregate_defaults: commission_total order_count } id: None, type: salaried, name: Bad Mil 1797348362624, dept_id: 119, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: maybe, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 0  row: 0x10e5f1c70  session: 0x10e6317b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,625 - logic_logger - INFO
..Employee[None] {Formula total_compensation} id: None, type: salaried, name: Bad Mil 1797348362624, dept_id: 119, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: maybe, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f1c70  session: 0x10e6317b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,625 - logic_logger - INFO
....Department[119] {Update - Adjusting dept: total_salary} id: 119, name: Dept 1797348362622, budget: 1000000.00, total_salary:  [0.00-->] 1000.00  row: 0x10e74d240  session: 0x10e6317b0  ins_upd_dlt: upd, initial: upd - 2026-12-15 07:26:02,626 - logic_logger - INFO
..Employee[None] {Constraint Failure (Employee._military_valid): military must be yes or no} id: None, type: salaried, name: Bad Mil 1797348362624, dept_id: 119, salary: 1000, hours_worked: None, hourly_rate: None, union_id: None, union_dues: 0, base_salary: None, commission_total: 0, order_count: 0, military: maybe, branch: None, rank: None, service_years: None, military_stipend: 0, total_compensation: 1000  row: 0x10e5f1c70  session: 0x10e6317b0  ins_upd_dlt: ins, initial: ins - 2026-12-15 07:26:02,626 - logic_logger - INFO

```
</details>

&nbsp;&nbsp;  
/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/samples/data_modeling/demo_emp_types/test/api_logic_server_behave/behave_run.py completed at December 15, 2026 07:26:02  
Behave run time: 0.517 s  

</details>



&nbsp;
&nbsp;

## Provenance

| Item | Value |
|---|---|
| Generated | December 15, 2026 09:44 |
| Generator | `requirements_traceability_report.py` 2.41 |
| Report text from | reports/Requirements Traceability Report Template.md (sha256 41a5610aa4f5) |
| Tests last ran | December 15, 2026 07:26 |
| Project | demo_emp_types |
| Source commit | d0273b60 (uncommitted changes) |
| Project created | November 07, 2026 16:48:14 |
| Requirement files read | `docs/requirements/commissioned_employees/requirements.md` (sha256 803ea47d)<br>`docs/requirements/department_budget/requirements.md` (sha256 5fb1d5be)<br>`docs/requirements/employee_types/requirements.md` (sha256 e1db62b0)<br>`docs/requirements/hourly_employees/requirements.md` (sha256 cbcf40c7)<br>`docs/requirements/military_employees/requirements.md` (sha256 84868c7a) |
| Regenerate | `python requirements_traceability_report.py run`, from `test/api_logic_server_behave` |

_The report is derived from the project's files and the last test run; nothing in it is stored anywhere else, so regenerating it always reflects the project as it is now._

