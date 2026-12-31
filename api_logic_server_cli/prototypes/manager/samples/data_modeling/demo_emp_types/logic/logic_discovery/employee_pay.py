"""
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

version: 1.0
created: 2026-12-31T05:55:00Z
created_by: claude-opus-5-5 (implement reqs trial, demo_emp_types)
"""

from decimal import Decimal
from logic_bank.logic_bank import Rule
from database import models


def _salary(row: models.Employee, old_row, logic_row):
    """Derive salary: hourly = hours_worked * hourly_rate; commissioned = base_salary + commission_total; salaried: as entered."""
    if row.type == 'hourly':
        return Decimal(str(row.hours_worked or 0)) * Decimal(str(row.hourly_rate or 0))
    if row.type == 'commissioned':
        return (row.base_salary or Decimal(0)) + (row.commission_total or Decimal(0))
    return row.salary


def declare_logic():
    """Employee pay by type: hourly, commissioned and salaried, with the columns each type may have."""

    Rule.formula(derive=models.Employee.salary, calling=_salary)
    Rule.sum(derive=models.Employee.commission_total, as_sum_of=models.Order.amount)
    Rule.count(derive=models.Employee.order_count, as_count_of=models.Order)
    Rule.formula(derive=models.Employee.union_dues, as_expression=lambda row: (row.hours_worked or 0) * row.union.dues_rate if row.type == 'hourly' and row.union_id is not None else 0)

    Rule.constraint(validate=models.Employee, as_condition=lambda row: row.type in ('salaried', 'hourly', 'commissioned'),
                    error_msg="Employee type must be salaried, hourly or commissioned, not {row.type}", name="valid_type")
    Rule.constraint(validate=models.Employee, as_condition=lambda row: row.type != 'hourly' or row.salary <= models.SysConfig.current().max_hourly_weekly_salary,
                    error_msg="Hourly salary ({row.salary}) exceeds the weekly maximum", name="hourly_salary_cap")

    # Columns of one type only (the Admin App hides them for the other types, from these constraints)
    Rule.constraint(validate=models.Employee, as_condition=lambda row: row.type == 'hourly' or (row.hours_worked is None and row.hourly_rate is None),
                    error_msg="Only hourly employees have hours worked and an hourly rate", name="hourly_columns")
    Rule.constraint(validate=models.Employee, as_condition=lambda row: row.type == 'hourly' or row.union_id is None,
                    error_msg="Only hourly employees may have a union", name="union_hourly_only")
    Rule.constraint(validate=models.Employee, as_condition=lambda row: row.type == 'commissioned' or row.base_salary is None,
                    error_msg="Only commissioned employees have a base salary", name="base_salary_commissioned_only")
    Rule.constraint(validate=models.Employee, as_condition=lambda row: row.type == 'commissioned' or row.order_count == 0,
                    error_msg="Only commissioned employees may have Orders", name="orders_commissioned_only")
