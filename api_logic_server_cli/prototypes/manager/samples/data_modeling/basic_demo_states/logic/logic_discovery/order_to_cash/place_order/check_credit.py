"""
Process: Order to Cash

On Placing Orders, Check Credit
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the unshipped, not Cancelled, Order amount_total
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price
    5. The Item unit_price is copied from the Product unit_price

version: 1.0
created: 2026-12-11T15:02:00
created_by: claude-opus-5-5 (valjhuber@gmail.com)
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
    """Business logic rules for Check Credit use case."""
    # TODO: Review parent-value rules below.
    #   Rule.copy  = snapshot (value frozen at transaction time, no cascade on parent change) ← default
    #   Rule.formula referencing row.parent.attr = live (re-derives if parent changes)

    Rule.constraint(validate=models.Customer, as_condition=lambda row: row.balance <= row.credit_limit,
                    error_msg="Customer balance ({row.balance}) exceeds credit limit ({row.credit_limit})", name="credit_limit_check")  # 1
    Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total,
             where=lambda row: row.date_shipped is None and row.fulfillment_status != 'Cancelled')  # 2
    Rule.sum(derive=models.Order.amount_total, as_sum_of=models.Item.amount)  # 3
    # 4, less the Item's discount percent (set by Approve Discount, Order Fulfillment 3): see ad-libs.md
    Rule.formula(derive=models.Item.amount, as_expression=lambda row: round2(D(row.quantity) * D(row.unit_price) * (100 - D(row.discount_percent)) / 100))
    Rule.copy(derive=models.Item.unit_price, from_parent=models.Product.unit_price)  # 5
