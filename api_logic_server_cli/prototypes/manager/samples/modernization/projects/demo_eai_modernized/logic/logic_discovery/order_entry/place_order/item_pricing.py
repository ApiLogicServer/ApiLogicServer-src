"""
Feature: Item Pricing

**R1. Item unit price is copied from the product.** When an item is created, or its product is changed, its `unit_price` is set to the product's `unit_price`. A later change to the product's price does not change existing items.
**Pattern:** copy (snapshot).

**R2. Item amount.** An item's `amount` = `quantity` × `unit_price`, recomputed whenever the item is saved. No rounding.
**Pattern:** formula.

version: 1.0
created: 2026-12-01
created_by: claude-opus-5-5
"""
from decimal import Decimal
from logic_bank.logic_bank import Rule
from database import models


def D(value) -> Decimal:
    """Any numeric value (Decimal from the database, float or int from the API, None) as a Decimal."""
    return Decimal(str(value or 0))


def declare_logic():
    # TODO: Review parent-value rules below.
    #   Rule.copy  = snapshot (value frozen at transaction time, no cascade on parent change) ← default
    #   Rule.formula referencing a parent column = live (re-derives if parent changes)
    Rule.copy(derive=models.Item.unit_price, from_parent=models.Product.unit_price)  # R1
    Rule.formula(derive=models.Item.amount, as_expression=lambda row: D(row.quantity) * D(row.unit_price))  # R2
