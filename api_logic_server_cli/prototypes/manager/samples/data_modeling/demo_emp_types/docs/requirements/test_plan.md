# Test Plan: emp_types

One row per rule. Scenarios use fresh, timestamped Departments, Unions and Employees, through the API with logins on
(u2 is a manager, s1 is not). Column "Scenarios" was filled in after the tests were written.

| # | Rule | Kind | Planned coverage | Scenarios |
|---|---|---|---|---|
| 1 | Department.total_salary | sum | create, change, delete, move to another Department | Salary rolls up to the Department; Changing a salary adjusts the Department; Deleting an Employee reduces the Department; Moving an Employee adjusts both Departments |
| 2 | Department.budget_check | constraint | accepted, boundary, rejected for a non-manager, accepted for a manager | Total salary at the budget is accepted; Non-manager cannot exceed the budget; Manager may exceed the budget |
| 3 | Employee.salary | formula | each type, each input changes | Hourly salary is hours times rate; Changing hours re-derives salary; Commissioned salary is base plus commission; Salaried salary is entered |
| 4 | Employee.commission_total | sum | create, change, delete | Commissioned salary is base plus commission; Changing an Order amount adjusts commission; Deleting an Order reduces commission |
| 5 | Employee.order_count | count | create, delete | Commissioned salary is base plus commission; Deleting an Order reduces commission |
| 6 | Employee.union_dues | formula | union hourly, change hours, no union | Hourly union dues are hours times dues rate; Changing hours re-derives salary; Hourly salary is hours times rate |
| 7 | Employee.valid_type | constraint | rejected | Unknown type is rejected |
| 8 | Employee.hourly_salary_cap | constraint | boundary accepted, rejected on create, rejected on change | Hourly salary at the cap is accepted; Hourly salary over the cap is rejected; Raising hours over the cap is rejected |
| 9 | Employee.hourly_columns | constraint | rejected on create, rejected on a type change | Salaried employee with an hourly rate is rejected; Changing type keeps hourly columns is rejected |
| 10 | Employee.union_hourly_only | constraint | rejected | Salaried employee with a union is rejected |
| 11 | Employee.base_salary_commissioned_only | constraint | rejected | Hourly employee with a base salary is rejected |
| 12 | Employee.orders_commissioned_only | constraint | rejected | Order for an hourly employee is rejected |
| 13 | Employee.military_stipend | formula | military, change years, non-military | Military stipend is years times the rate; Changing service years re-derives the stipend; Non-military employee has no stipend |
| 14 | Employee.total_compensation | formula | salary plus stipend, salary change | Military stipend is years times the rate; Changing service years re-derives the stipend |
| 15 | Employee.valid_military | constraint | rejected | Military flag must be yes or no |
| 16 | Employee.military_columns | constraint | rejected | Non-military employee with a branch is rejected |
| 17 | Employee.valid_branch | constraint | rejected | Unknown branch is rejected |

NOT covered: none. Not tested here: the Admin App's show_when (a UI behavior; checked once by reading the served admin.yaml).
