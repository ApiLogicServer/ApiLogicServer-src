"""
Feature: Department Budget

Departments have a name and a budget.
Department.total_salary = sum of Employee.salary (all types).
Department.total_salary must not exceed Department.budget.
A user with the manager role may exceed the budget; other users may not.

version: 1.0
created: 2026-12-31T05:55:00Z
created_by: claude-opus-5-5 (implement reqs trial, demo_emp_types)
"""

from logic_bank.logic_bank import Rule
from database import models
from security.system.authorization import Security


def declare_logic():
    """Department budget: total salary within budget, unless a manager makes the change."""

    Rule.sum(derive=models.Department.total_salary, as_sum_of=models.Employee.salary)
    Rule.constraint(validate=models.Department, as_condition=lambda row: row.total_salary <= row.budget or Security.current_user_has_role('manager'),
                    error_msg="Department {row.name} total salary ({row.total_salary}) exceeds its budget ({row.budget}); only a manager may exceed it", name="budget_check")
