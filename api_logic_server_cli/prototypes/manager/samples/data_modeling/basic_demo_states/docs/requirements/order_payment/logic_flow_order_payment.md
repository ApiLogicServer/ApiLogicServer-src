# Logic Flow — basic_demo_states [order_payment]

> Scoped to requirement: **order_payment**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_order_payment.svg)

</td>
<td width="35%">

### Rules

1. constraint: `Order`

</td>
</tr>
</table>

## Requirements

```
Order Payment: an Order moves through payment states, by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced. It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.

version: 1.2
created: 2026-12-09T12:00:00
updated: 2026-12-10 (Rule.state: the moves are rows of payment_transition)
created_by: claude-opus-5-5
```

---
_Generated 2026-12-10 10:41_
