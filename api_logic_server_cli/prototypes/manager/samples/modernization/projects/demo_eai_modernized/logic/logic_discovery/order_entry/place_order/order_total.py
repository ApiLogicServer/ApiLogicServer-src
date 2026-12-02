"""
Feature: Order Total

**R3. Order amount total.** An order's `amount_total` = the sum of its items' `amount` (0 when it has none). It is adjusted when an item is added, changed, deleted, or moved to another order (both orders adjust).
**Pattern:** sum.

**R4. Deleting an order deletes its items.**
**Pattern:** cascade delete [inferred: not in the pattern table; a relationship cascade in the model, not a rule].

**R5. An order needs an existing customer, an item an existing product.** Saving an order whose customer does not exist fails with `customer <id> not found`; saving an item whose product does not exist fails with `product <id> not found` (HTTP 400).
**Pattern:** constraint (parent must exist).

**Out of scope, decided for the build:** `product.count_suppliers` is a count of `product_supplier`.

version: 1.0
created: 2026-12-01
created_by: claude-opus-5-5
"""
from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    Rule.sum(derive=models.Order.amount_total, as_sum_of=models.Item.amount)  # R3
    # R4: cascade delete is a relationship property: database/customize_models.py (Order.ItemList)
    # R5: parent must exist - LogicBank's built-in check rejects a missing customer or product ("Missing Parent: customer")
    Rule.count(derive=models.Product.count_suppliers, as_count_of=models.ProductSupplier)  # decision: count_suppliers
