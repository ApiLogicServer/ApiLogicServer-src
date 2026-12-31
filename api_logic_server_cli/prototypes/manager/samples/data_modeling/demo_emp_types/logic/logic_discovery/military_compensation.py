"""
Feature: Military Compensation

Employees may also have a military classification, independent of employment type.
Military employees have a branch (TEXT: 'Army', 'Navy', 'Air Force', 'Marines', 'Coast Guard'),
a rank (TEXT), and service_years (INTEGER).
Military employees receive a military_stipend (REAL) = service_years * 100.
Total compensation for military employees = salary + military_stipend.
Total compensation for non-military employees = salary.

version: 1.0
created: 2026-12-31T05:55:00Z
created_by: claude-opus-5-5 (implement reqs trial, demo_emp_types)
"""

from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    """Military compensation: a stipend by years of service, added to salary for total compensation."""

    Rule.formula(derive=models.Employee.military_stipend, as_expression=lambda row: (row.service_years or 0) * models.SysConfig.current().military_stipend_per_year if row.military == 'yes' else 0)
    Rule.formula(derive=models.Employee.total_compensation, as_expression=lambda row: (row.salary or 0) + (row.military_stipend or 0))

    Rule.constraint(validate=models.Employee, as_condition=lambda row: row.military in ('yes', 'no'),
                    error_msg="Military must be yes or no, not {row.military}", name="valid_military")
    Rule.constraint(validate=models.Employee, as_condition=lambda row: row.military == 'yes' or (row.branch is None and row.rank is None and row.service_years is None),
                    error_msg="Only military employees have a branch, rank and service years", name="military_columns")
    Rule.constraint(validate=models.Employee, as_condition=lambda row: row.military != 'yes' or row.branch in ('Army', 'Navy', 'Air Force', 'Marines', 'Coast Guard'),
                    error_msg="Branch must be Army, Navy, Air Force, Marines or Coast Guard, not {row.branch}", name="valid_branch")
