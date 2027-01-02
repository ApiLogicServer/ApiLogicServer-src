# Test Plan: emp_types

One row per rule. Scenarios use fresh, timestamped Departments, Unions and Employees, through the API with logins on
(u2 is a manager, s1 is not). Column "Scenarios" was filled in after the tests were written.

| # | Rule | Kind | Planned coverage | Scenarios |
|---|---|---|---|---|
| 1 | Department.total_salary | sum | create, change, delete, move to another Department, derived salaries | Salary rolls up to the Department; Changing a salary adjusts the Department; Deleting an Employee reduces the Department; Moving an Employee adjusts both Departments; Changing hours re-derives salary; Commissioned salary is base plus commission; Moving an Order adjusts both Employees |
| 2 | Department.budget_check | constraint | accepted, boundary, rejected for a non-manager, accepted for a manager | Total salary at the budget is accepted; Non-manager cannot exceed the budget; Manager may exceed the budget |
| 3 | Employee.salary | formula | each type, each input changes | Hourly salary is hours times rate; Changing hours re-derives salary; Commissioned salary is base plus commission; Salaried salary is entered |
| 4 | Employee.commission_total | sum | create, change, delete, move to another Employee | Commissioned salary is base plus commission; Changing an Order amount adjusts commission; Deleting an Order reduces commission; Moving an Order adjusts both Employees |
| 5 | Employee.order_count | count | create, delete, move | Commissioned salary is base plus commission; Deleting an Order reduces commission; Moving an Order adjusts both Employees |
| 6 | Employee.union_dues | formula | union hourly, change hours, no union, join, leave, the union's dues_rate changes | Hourly union dues are hours times dues rate; Changing hours re-derives salary; Hourly salary is hours times rate; Joining a union sets dues; Leaving the union sets dues to 0; A new union dues rate re-derives members' dues |
| 7 | Employee.valid_type | constraint | rejected | Unknown type is rejected |
| 8 | Employee.hourly_salary_cap | constraint | boundary accepted, rejected on create, rejected on change | Hourly salary at the cap is accepted; Hourly salary over the cap is rejected; Raising hours over the cap is rejected |
| 9 | Employee.hourly_columns | constraint | rejected on create, rejected on a type change | Salaried employee with an hourly rate is rejected; Changing type keeps hourly columns is rejected |
| 10 | Employee.union_hourly_only | constraint | rejected on create, rejected on a type change | Salaried employee with a union is rejected; Changing a union member to salaried is rejected |
| 11 | Employee.base_salary_commissioned_only | constraint | rejected | Hourly employee with a base salary is rejected |
| 12 | Employee.orders_commissioned_only | constraint | rejected on an Order, rejected on a type change | Order for an hourly employee is rejected; Changing a commissioned employee with Orders to salaried is rejected |
| 13 | Employee.military_stipend | formula | military, change years, non-military, leaving military status | Military stipend is years times the rate; Changing service years re-derives the stipend; Non-military employee has no stipend; Leaving military status clears the stipend |
| 14 | Employee.total_compensation | formula | salary plus stipend, stipend change, non-military | Military stipend is years times the rate; Changing service years re-derives the stipend; Non-military employee has no stipend; Leaving military status clears the stipend |
| 15 | Employee.valid_military | constraint | rejected | Military flag must be yes or no |
| 16 | Employee.military_columns | constraint | rejected on create, accepted when leaving military status | Non-military employee with a branch is rejected; Leaving military status clears the stipend |
| 17 | Employee.valid_branch | constraint | rejected: unknown, missing | Unknown branch is rejected; Military employee without a branch is rejected |

NOT covered (no scenario yet):

- budget_check on a change: a non-manager raising a salary, or moving an Employee, into a Department over its budget.
- valid_type, valid_military, base_salary_commissioned_only and valid_branch on a change (each is tested on create only).
- military_columns rejected on a change (military=no while keeping a branch).
- A sys_config rate change (by design it does not re-derive existing employees; see ad-libs).
- Security grants other than the manager exception (what s1 may read or write).

Not tested here: the Admin App's show_when (a UI behavior; checked once by reading the served admin.yaml).
