"""
**Check Credit**, on placing orders:

1. The Customer's balance does not exceed the credit limit.
2. The Customer's balance is the sum of the unshipped, not Cancelled, Order amount_total.
3. The Order's amount_total is the sum of the Item amount.
4. The Item amount is the quantity * unit_price.
5. The Item unit_price is copied from the Product unit_price.

version: 1.0
created: 2026-12-28T06:20:50Z
created_by: claude-opus-5-5 (Claude Code)
"""

from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    """Business logic rules for Check Credit."""
    # TODO: Review parent-value rules below.
    #   Rule.copy  = snapshot (value frozen at transaction time, no cascade on parent change) <- default
    #   Rule.formula referencing row.parent.attr = live (re-derives if parent changes)

    Rule.constraint(validate=models.Customer, as_condition=lambda row: row.balance <= row.credit_limit, error_msg="Customer {row.name} balance ({row.balance}) exceeds credit limit ({row.credit_limit})", name="credit_limit_check")
    Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None and row.order_status != 'Cancelled')
    Rule.sum(derive=models.Order.amount_total, as_sum_of=models.Item.amount)
    Rule.formula(derive=models.Item.amount, as_expression=lambda row: row.quantity * row.unit_price)
    Rule.copy(derive=models.Item.unit_price, from_parent=models.Product.unit_price)
    Rule.constraint(validate=models.Item, as_condition=lambda row, logic_row: not logic_row.are_attributes_changed([models.Item.unit_price]) or logic_row.are_attributes_changed([models.Item.product_id]), error_msg="Item unit_price comes from the Product: it cannot be changed directly", name="unit_price_from_product")
