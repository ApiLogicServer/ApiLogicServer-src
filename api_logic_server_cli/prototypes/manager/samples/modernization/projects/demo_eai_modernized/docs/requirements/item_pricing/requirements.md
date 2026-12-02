<!-- Verbatim excerpt of docs/requirements/order_entry/requirements.md (project copy, with build decisions). -->

## 2. Place Order: Item Pricing

Feature: Item Pricing

**R1. Item unit price is copied from the product.** When an item is created, or its product is changed, its `unit_price` is set to the product's `unit_price`. A later change to the product's price does not change existing items.
**Pattern:** copy (snapshot).
*Source:* `app/logic.py` lines 34–35. The legacy data confirms the snapshot: item 4 has `unit_price` 75 while its product (3, Thingamajig) is now 5075.

**R2. Item amount.** An item's `amount` = `quantity` × `unit_price`, recomputed whenever the item is saved. No rounding.
**Pattern:** formula.
*Source:* `app/logic.py` line 36.
