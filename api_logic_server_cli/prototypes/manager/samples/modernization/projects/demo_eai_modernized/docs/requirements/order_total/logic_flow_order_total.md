# Logic Flow — demo_eai_modernized [order_total]

> Scoped to requirement: **order_total**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_order_total.svg)

</td>
<td width="35%">

### Rules

1. `amount_total = sum(amount)`<br>
2. `count_suppliers = count(ProductSupplier)`

</td>
</tr>
</table>

## Requirements

```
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
```

---
_Generated 2026-12-01 17:47_
