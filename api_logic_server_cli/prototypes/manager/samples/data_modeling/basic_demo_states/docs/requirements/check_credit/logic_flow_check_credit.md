# Logic Flow — basic_demo_states [check_credit]

> Scoped to requirement: **check_credit**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_check_credit.svg)

</td>
<td width="35%">

### Rules

1. `unit_price = copy(unit_price)`<br>
2. `amount = round2(D(quantity) * D(unit_price) * (100 - D(discount_percent)) / 100)`<br>
3. `amount_total = sum(amount)`<br>
4. `balance = sum(amount_total where date_shipped, fulfillment_status)`<br>
5. constraint: `Customer`

</td>
</tr>
</table>

## Requirements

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
_Generated 2026-12-11 18:20_
