# Ad-libs: emp_types

**Summary:** 17 rules in 3 logic files; 10 items to review, 8 FYI (the Patterns recognized rows included, as the report counts them).

## Walkthrough

Built by claude-opus-5-5 (Claude Code), as a trial of `create` + "implement reqs" in place of Method 4. Requirements:
[project_creation_prompt.md](project_creation_prompt.md) (the prompt `samples/prompts/emp_types.prompt`, `//` lines removed). Checked through the
API with SQL logins: u2 (manager) and s1 (sales). 12 checks, all as expected (each refusal gave its rule's message).

## Pre-Coding Analysis

| Requirement | Schema | Rules |
|---|---|---|
| Department budget | department(budget, total_salary) | sum of Employee.salary; constraint with a manager exception |
| Employee types | employee.type TEXT discriminator (single table) | salary formula by type; valid type |
| Hourly | hours_worked, hourly_rate, union_id, union_dues; labor_union(dues_rate); sys_config.max_hourly_weekly_salary | salary, union dues, cap; null-exclusion constraints |
| Commissioned | base_salary, commission_total, order_count; "order"(employee_id, customer_name, amount) | sum, count; orders only for commissioned |
| Military | military TEXT yes/no, branch, rank, service_years, military_stipend, total_compensation; sys_config.military_stipend_per_year | stipend, total compensation; branch list |

## Patterns recognized

| Pattern | Phrase | Applied as |
|---|---|---|
| 🟡 Subtypes (single table) | "Hourly employees are employees with ..." | one employee table, `type` discriminator, null-exclusion constraints (the Admin App hides each type's columns from them) |
| 🟡 Settings (sys_config) | "5000 per week", "service_years * 100" | `max_hourly_weekly_salary`, `military_stipend_per_year` |

## Why not rules

None: every requirement is built with rules.

## 🔴 Review Required

| Item | What I did | Action |
|---|---|---|
| Manager exception | `Security.current_user_has_role('manager')` at the save: a manager's change may exceed the budget; the budget is still checked on every other user's change, so a department already over budget refuses any later raise by a non-manager | Confirm that is what "may exceed" means |
| Salaried salary | Entered directly; no rule derives it. An employee changed from hourly or commissioned to salaried keeps the last derived salary as the entered one | Confirm |
| Pay periods | "5000 per week" makes an hourly salary weekly pay; salaried and commissioned salaries have no stated period, and Department.total_salary adds them all up, against one budget | Confirm the pay period of each type, and whether total_salary should compare like with like |
| Settings changes | The rates (5000 per week, 100 per service year) are in `sys_config`, read with `SysConfig.current()`: changing one does not re-derive existing employees; each picks up the new rate the next time it is saved | Confirm, or ask for a recompute |
| Commission | commission_total is the sum of all the employee's Orders ever, at 100% of the amount (as written: salary = base_salary + commission_total); no period and no commission rate | Confirm there is no commission rate or period |
| Department required | `employee.dept_id` is NOT NULL: every employee belongs to a department | Confirm an employee cannot exist without one |
| Unique names | `department.name` and `labor_union.name` are UNIQUE (the spec does not say) | Confirm |
| Customer name required | `order.customer_name` is NOT NULL | Confirm an Order needs a customer name |
| Branch required | A military employee must have a branch: `valid_branch` rejects an empty one (rank and service years may be empty) | Confirm |
| Floor constraints | Not added (the spec does not state them): hours_worked >= 0, hourly_rate >= 0, Order.amount > 0, budget >= 0, dues_rate >= 0, service_years >= 0 | Say which you want |

## 🟡 FYI

- "5000 per week" is the weekly cap on the hourly salary; salary is treated as weekly for hourly employees.
- Non-applicable derived columns are 0, not empty (union dues, commission, stipend).
- `military` is TEXT yes/no (a pure-letter name, so the Admin App can hide the military columns).
- The table for unions is `labor_union` (UNION is a reserved word).
- No SQLAlchemy subclasses: all rules are on Employee, with the type tested in each.
- The seed script needed the project-root path line (`ModuleNotFoundError: config` without it).

## Execution Metrics

| | |
|---|---|
| Started | 2026-12-31T05:51:10Z |
| Active Time | 2 min |
| Model | claude-opus-5-5 |
| AI Responses | 12 |
| Output Tokens | 10,838 |

(Measured by ai_usage.py from the session record; the earlier part of the build, before a context summary, may be under-counted.)

## Tests and report

- Test plan: [test_plan.md](test_plan.md), one row per rule (17), with what is NOT covered. show_when, a UI behavior, was
  checked by reading the served admin.yaml.
- 37 scenarios in 3 features (Department Budget 7, Employee Pay 22, Military Compensation 8), all pass. Eight were
  added Jan 2027 from a fresh build of the same prompt: moving an Order between employees, a commissioned employee with
  Orders (or a union member) changed to salaried, joining and leaving a union, a union's dues_rate change, leaving
  military status, and a military employee without a branch.
- The Requirements Traceability Report, diagrams and the ontology are generated (rdflib is not installed, so the
  ontology was not validated).
