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
On Placing Orders, Check Credit
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the unshipped Order amount_total, excluding Cancelled Orders
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price, less the Item's discount percent
    5. The Item unit_price is copied from the Product unit_price

version: 1.0
created: 2026-12-09T11:43:45
created_by: claude-opus-5-5
```

---
_Generated 2026-12-10 10:41_
