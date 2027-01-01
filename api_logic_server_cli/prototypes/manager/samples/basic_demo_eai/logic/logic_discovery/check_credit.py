"""
Feature: Check Credit

  Scenario: Place an order
    Given a customer with a credit limit
    When an order is placed
    Then copy the price from the product
    And multiply by quantity to get the item amount
    And sum item amounts to get the order total
    And sum unpaid order totals to get the customer balance
    And reject if balance exceeds the credit limit

version: 1.0
created: 2026-12-20T16:35:00
created_by: claude-opus-5-5
"""

from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    """Check Credit: the order's amounts roll up to the customer's balance, which may not exceed the credit limit."""
    # TODO: Review parent-value rules below.
    #   Rule.copy  = snapshot (value frozen at transaction time, no cascade on parent change) ← default
    #   Rule.formula referencing row.parent.attr = live (re-derives if parent changes)
    #   Change Rule.copy → Rule.formula where live propagation is required.
    Rule.copy(derive=models.Item.unit_price, from_parent=models.Product.unit_price)
    Rule.constraint(validate=models.Item,   # the price comes from the Product (Rule.copy); a direct edit is refused
        as_condition=lambda row, logic_row: not logic_row.are_attributes_changed([models.Item.unit_price]) or logic_row.are_attributes_changed([models.Item.product_id]),
        error_msg="Item unit_price comes from the Product: it cannot be changed directly", name="unit_price_from_product")
    Rule.formula(derive=models.Item.amount, as_expression=lambda row: row.quantity * row.unit_price)
    Rule.sum(derive=models.Order.amount_total, as_sum_of=models.Item.amount)
    Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)
    Rule.constraint(validate=models.Customer, as_condition=lambda row: row.balance <= row.credit_limit, error_msg="balance ({row.balance}) exceeds credit ({row.credit_limit})", name="credit_limit_check")
