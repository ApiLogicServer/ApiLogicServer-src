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
2. `date_submitted = datetime.datetime.now() set on fulfillment_action == 'submit'`<br>
3. `approved_by = Security.current_user_name() set on fulfillment_action == 'approve_discount'`<br>
4. `date_approved = datetime.datetime.now() set on fulfillment_action == 'approve_discount'`<br>
5. `discount_percent = models.SysConfig.current().green_discount_percent set on fulfillment_action == 'approve_discount'`<br>
6. `discount_percent = order.discount_percent if green == True else Decimal(0)`<br>
7. `date_shipped = datetime.date.today() set on fulfillment_status == 'Shipped'`<br>
8. `fulfillment_status = state(fulfillment_action, SysFulfillmentTransition) [green]`<br>
9. `green_quantity = sum(quantity where green)`<br>
10. `item_count = count(Item)`<br>
11. constraint: `Order`<br>
12. constraint: `Item`

</td>
</tr>
</table>

## Requirements

```
Order Fulfillment: an Order transitions through fulfillment states,
by actions (buttons on the Order form)
    1. A new Order is Started.
    2. Submit: a Started Order goes to Discount Review if it has more than
       10 units of green Products, otherwise to Submitted.
       The Order must have at least one Item. Record when it was submitted.
    3. Approve Discount: a Discount Review Order goes to Submitted,
       and its green Items get a 10% discount.
       Only a manager may approve.
       Record who approved it (the user name) and when.
    4. Reject Discount: a Discount Review Order goes to Submitted,
       at full price.
       Only a manager may reject.
    5. Ship: a Submitted Order goes to Shipped, and sets date_shipped.
       It must be Paid first.
    6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.
    7. Once Submitted, the Order and its Items cannot be changed,
       except by these actions.

version: 1.0
created: 2026-12-14T20:50:00
created_by: claude-opus-5-5 (Claude Code)
```

---
_Generated 2026-12-14 20:51_
