# Logic Flow — basic_demo_states [order_fulfillment]

> Scoped to requirement: **order_fulfillment**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_order_fulfillment.svg)

</td>
<td width="35%">

### Rules

1. `is_green = copy(is_green)`<br>
2. `discount_percent = _item_discount_percent(row)` — Derive discount_percent: the SysConfig green discount for a green Item of an Order whose discount was approved, else 0.<br>
3. `fulfillment_status = state(fulfillment_action, FulfillmentTransition) [green]`<br>
4. `green_quantity = sum(quantity where is_green)`<br>
5. `item_count = count(Item)`<br>
6. constraint: `Order`<br>
7. constraint: `Item`<br>
8. `Order` → `_record_submit` (early) — Order event: on Submit, records when the Order was submitted (submitted_on).<br>
9. `Order` → `_approve_discount` (early) — Order event: on Approve Discount, marks the discount approved (green Items' discount_percent re-derives)<br>
10. `Order` → `_set_date_shipped` (early) — Order event: on Ship (entering Shipped), sets date_shipped to today.

</td>
</tr>
</table>

## Requirements

```
Order Fulfillment: an Order moves through fulfillment states, by actions (buttons on the Order form)
    1. A new Order is Started.
    2. Submit: a Started Order goes to Discount Review if it has more than 10 units of green Products, otherwise to Submitted.
       The Order must have at least one Item. Record when it was submitted.
    3. Approve Discount: a Discount Review Order goes to Submitted, and its green Items get a 10% discount.
       Only a manager may approve. Record who approved it (the user name) and when.
    4. Reject Discount: a Discount Review Order goes to Submitted, at full price. Only a manager may reject.
    5. Ship: a Submitted Order goes to Shipped, and sets date_shipped. It must be Paid first.
    6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.
    7. Once Submitted, the Order and its Items cannot be changed, except by these actions.

version: 1.0
created: 2026-12-10
created_by: claude-opus-5-5
```

---
_Generated 2026-12-10 16:32_
