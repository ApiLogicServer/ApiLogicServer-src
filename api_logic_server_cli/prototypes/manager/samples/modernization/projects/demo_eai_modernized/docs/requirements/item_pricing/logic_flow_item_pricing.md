# Logic Flow — demo_eai_modernized [item_pricing]

> Scoped to requirement: **item_pricing**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_item_pricing.svg)

</td>
<td width="35%">

### Rules

1. `unit_price = copy(unit_price)`<br>
2. `amount = D(quantity) * D(unit_price)`

</td>
</tr>
</table>

## Requirements

```
Feature: Item Pricing

**R1. Item unit price is copied from the product.** When an item is created, or its product is changed, its `unit_price` is set to the product's `unit_price`. A later change to the product's price does not change existing items.
**Pattern:** copy (snapshot).

**R2. Item amount.** An item's `amount` = `quantity` × `unit_price`, recomputed whenever the item is saved. No rounding.
**Pattern:** formula.

version: 1.0
created: 2026-12-01
created_by: claude-opus-5-5
```

---
_Generated 2026-12-01 17:47_
