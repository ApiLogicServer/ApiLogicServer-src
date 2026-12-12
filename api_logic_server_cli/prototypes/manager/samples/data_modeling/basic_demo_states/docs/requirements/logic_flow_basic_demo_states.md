# Logic Flow — basic_demo_states

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram.svg)

</td>
<td width="35%">

### Rules

1. `green = copy(green)`<br>
2. `unit_price = copy(unit_price)`<br>
3. `date_submitted = datetime.now() set on fulfillment_action == 'submit'`<br>
4. `approved_by = Security.current_user_name() set on fulfillment_action == 'approve_discount'`<br>
5. `date_approved = datetime.now() set on fulfillment_action == 'approve_discount'`<br>
6. `discount_percent = models.SysConfig.current().green_discount_percent set on fulfillment_action == 'approve_discount'`<br>
7. `discount_percent = order.discount_percent if green == True else Decimal(0)`<br>
8. `date_shipped = date.today() set on fulfillment_status == 'Shipped'`<br>
9. `fulfillment_status = state(fulfillment_action, SysFulfillmentTransition) [green]`<br>
10. `payment_status = state(payment_action, SysPaymentTransition)`<br>
11. `amount = round2(D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100)`<br>
12. `green_quantity = sum(quantity where green)`<br>
13. `item_count = count(Item)`<br>
14. `amount_total = sum(amount)`<br>
15. `balance = sum(amount_total where date_shipped, fulfillment_status)`<br>
16. constraint: `Order`<br>
17. constraint: `Item`<br>
18. constraint: `Customer`<br>
19. `Order` → `send_row_to_kafka` (after_flush)

</td>
</tr>
</table>

## Requirements

```
Process: Order to Cash

Use case: App Integration
    1. Publish the Order to Kafka topic 'order_shipping' when it is Shipped.

version: 1.0
created: 2026-12-11T15:02:00
created_by: claude-opus-5-5 (valjhuber@gmail.com)
```

```
Process: Order to Cash

Order Fulfillment: an Order transitions through fulfillment states, by actions (buttons on the Order form)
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
created: 2026-12-11T15:02:00
created_by: claude-opus-5-5 (valjhuber@gmail.com)
```

```
Process: Order to Cash

Order Payment: an Order transitions through payment states, by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced. It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.

version: 1.0
created: 2026-12-11T15:02:00
created_by: claude-opus-5-5 (valjhuber@gmail.com)
```

```
Process: Order to Cash

On Placing Orders, Check Credit
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the unshipped, not Cancelled, Order amount_total
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price
    5. The Item unit_price is copied from the Product unit_price

version: 1.0
created: 2026-12-11T15:02:00
created_by: claude-opus-5-5 (valjhuber@gmail.com)
```

---
_Generated 2026-12-11 17:58_
