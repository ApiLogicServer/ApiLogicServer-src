"""
Process: Declaration

Totals
    1. The Line amount is the quantity * unit price.
    2. The Declaration's amount total is the sum of its Line amounts,
       and its line count is the count of its Lines.

version: 1.0
created: 2026-12-14
created_by: claude-opus-5-5
"""

from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    # 1
    Rule.formula(derive=models.DeclarationLine.amount,
                 as_expression=lambda row: (row.quantity or 0) * (row.unit_price or 0))
    # 2
    Rule.sum(derive=models.Declaration.amount_total, as_sum_of=models.DeclarationLine.amount)
    Rule.count(derive=models.Declaration.line_count, as_count_of=models.DeclarationLine)
