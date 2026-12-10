# Logic Flow — basic_demo_states [order_fulfillment]

> Scoped to requirement: **order_fulfillment**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_order_fulfillment.svg)

</td>
<td width="35%">

### Rules

1. `green = copy(green)`<br>
2. `discount_percent = order.green_discount_percent if green == 'yes' else 0`<br>
3. `green_quantity = sum(quantity where green)`<br>
4. `item_count = count(Item)`<br>
5. constraint: `Order`<br>
6. constraint: `Item`<br>
7. `Order` → `_record_submitted` (early) — Order event: records when the Order was submitted (it entered Discount Review or Submitted).<br>
8. `Order` → `_approve_discount` (early) — Order event: Approve Discount records the approver and when, and sets the green discount percent (from SysConfig).<br>
9. `Order` → `_set_date_shipped` (early) — Order event: Ship sets date_shipped (which takes the Order out of the Customer's balance).

</td>
</tr>
</table>

## Requirements

```
Order Fulfillment: an Order moves through fulfillment states, by actions (buttons on the Order form)
    1. A new Order is Started.
    2. Submit: a Started Order goes to Discount Review if it has more than 10 units of green Products, otherwise to Submitted.
       The Order must have at least one Item. Record when it was submitted.
    3. Approve Discount: a Discount Review Order goes to Submitted, and its green Items get a discount percent of 10.
       Only a manager may approve. Record who approved it (the user name) and when.
    4. Reject Discount: a Discount Review Order goes to Submitted, at full price. Only a manager may reject.
    5. Ship: a Submitted Order goes to Shipped, and sets date_shipped. It must be Paid first.
    6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.
    7. Once Submitted, the Order and its Items cannot be changed, except by these actions.

version: 1.2
created: 2026-12-09T11:55:00
updated: 2026-12-10 (Rule.state: the moves are rows of fulfillment_transition)
created_by: claude-opus-5-5
```

---
_Generated 2026-12-10 10:41_
