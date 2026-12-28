"""
Use case: Hourly Employees

Employees are Hourly, Commissioned or Salaried.  Only Hourly employees have a Union, and pay Dues.
"""

from logic_bank.logic_bank import Rule
from database.models import *


def declare_logic():
    # #als: a rule for one type.  The Admin App reads it too: Dues is shown only for Hourly employees (see api/system/rule_notes.py)
    Rule.constraint(validate=Employee,
                    as_condition=lambda row: row.EmployeeType == 'Hourly' or (row.Dues is None and row.UnionId is None),
                    error_msg="Only Hourly employees have a Union and Dues: clear them, or make {row.LastName} Hourly")
