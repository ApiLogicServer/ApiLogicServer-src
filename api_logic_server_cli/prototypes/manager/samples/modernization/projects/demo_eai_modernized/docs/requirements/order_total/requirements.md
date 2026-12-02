<!-- Verbatim excerpt of docs/requirements/order_entry/requirements.md (project copy, with build decisions). -->

## 3. Place Order: Order Total

Feature: Order Total

**R3. Order amount total.** An order's `amount_total` = the sum of its items' `amount` (0 when it has none). It is adjusted when an item is added, changed, deleted, or moved to another order (both orders adjust).
**Pattern:** sum.
*Source:* `app/logic.py` lines 37–39, 52–54, 70–75.

**Finding:** **recomputed from scratch.** The legacy re-sums every touched order with `SELECT COALESCE(SUM(amount), 0)` (line 74–75), and then has to expire the ORM's cached values because the raw UPDATE bypassed it (lines 86–90). A sum rule adjusts by the changed item's delta instead.

**R4. Deleting an order deletes its items.**
**Pattern:** cascade delete [inferred: not in the pattern table; a relationship cascade in the model, not a rule].
*Source:* `app/logic.py` lines 55–58.

**R5. An order needs an existing customer, an item an existing product.** Saving an order whose customer does not exist fails with `customer <id> not found`; saving an item whose product does not exist fails with `product <id> not found` (HTTP 400).
**Pattern:** constraint (parent must exist).
*Source:* `app/logic.py` lines 31–33, 41–42; `app/api.py` lines 61–64.

**Finding:** an item's `order_id` is nullable (`app/models.py` line 38, DDL). An item with no order is accepted and simply belongs to no total (`app/logic.py` line 72 discards the `None`).

## Out of scope item, decided for the build

| `product.count_suppliers` | no code | **Finding:** looks derived (product 6 has 2 = its `product_supplier` rows), but nothing maintains it. **Decision for the build (2026-12-01):** a **count of `product_supplier`** (Rule.count). |
