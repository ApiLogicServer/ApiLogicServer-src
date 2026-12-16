"""
Feature: Declaration Totals

**R5. Line value** = quantity × unit value (a missing value counts as 0).

**R6. Line total** = the sum of the declaration's line values.

**R7. Line count** = the number of the declaration's lines.

version: 1.0
created: 2026-12-15
created_by: claude-opus-5-5
"""

from decimal import Decimal, ROUND_HALF_UP
from logic_bank.logic_bank import Rule
from database import models


def D(value) -> Decimal:
    """Any numeric value (Decimal from the database, float or int from the API, None) as a Decimal."""
    return Decimal(str(value or 0))


def round2(value: Decimal) -> Decimal:
    """Rounded to cents, half up."""
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def declare_logic():
    Rule.formula(derive=models.CUSTDECLLINE.LINE_VALUE_AMT, as_expression=lambda row: round2(D(row.QTY) * D(row.UNIT_VALUE_AMT)))  # R5
    Rule.sum(derive=models.CUSTDECL.LINE_TOTAL_AMT, as_sum_of=models.CUSTDECLLINE.LINE_VALUE_AMT)  # R6
    Rule.count(derive=models.CUSTDECL.LINE_CNT, as_count_of=models.CUSTDECLLINE)  # R7
