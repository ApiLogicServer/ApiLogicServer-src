# Logic Flow — basic_demo_states

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram.svg)

</td>
<td width="35%">

### Rules

1. `is_green = copy(is_green)`<br>
2. `unit_price = copy(unit_price)`<br>
3. `discount_percent = _item_discount_percent(row)` — Derive discount_percent: the SysConfig green discount for a green Item of an Order whose discount was approved, else 0.<br>
4. `fulfillment_status = state(fulfillment_action, FulfillmentTransition) [green]`<br>
5. `payment_status = state(payment_action, PaymentTransition)`<br>
6. `amount = D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100`<br>
7. `green_quantity = sum(quantity where is_green)`<br>
8. `item_count = count(Item)`<br>
9. `amount_total = sum(amount)`<br>
10. `balance = sum(amount_total where date_shipped, fulfillment_status)`<br>
11. constraint: `Order`<br>
12. constraint: `Item`<br>
13. constraint: `Customer`<br>
14. `Order` → `send_row_to_kafka` (after_flush)<br>
15. `Order` → `_record_submit` (early) — Order event: on Submit, records when the Order was submitted (submitted_on).<br>
16. `Order` → `_approve_discount` (early) — Order event: on Approve Discount, marks the discount approved (green Items' discount_percent re-derives)<br>
17. `Order` → `_set_date_shipped` (early) — Order event: on Ship (entering Shipped), sets date_shipped to today.

</td>
</tr>
</table>

## Requirements

```
Use case: App Integration
    1. Publish the Order to Kafka topic 'order_shipping' when it is Shipped.

version: 1.0
created: 2026-12-10
created_by: claude-opus-5-5
```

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

```
Order Payment: an Order moves through payment states, by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced. It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.

version: 1.0
created: 2026-12-10
created_by: claude-opus-5-5
```

```
On Placing Orders, Check Credit
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the unshipped, not Cancelled, Order amount_total
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price
    5. The Item unit_price is copied from the Product unit_price

version: 1.0
created: 2026-12-10
created_by: claude-opus-5-5
```

---
_Generated 2026-12-10 16:32_
