# Logic Flow — basic_demo_states [order_payment]

> Scoped to requirement: **order_payment**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_order_payment.svg)

</td>
<td width="35%">

### Rules

1. `payment_status = state(payment_action, SysPaymentTransition)`<br>
2. constraint: `Order`

</td>
</tr>
</table>

## Requirements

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

---
_Generated 2026-12-11 17:58_
