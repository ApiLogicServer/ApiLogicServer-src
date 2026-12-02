# Logic Flow — demo_eai_modernized [check_credit]

> Scoped to requirement: **check_credit**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_check_credit.svg)

</td>
<td width="35%">

### Rules

1. `balance = sum(amount_total where date_shipped)`<br>
2. constraint: `Customer`

</td>
</tr>
</table>

## Requirements

```
Feature: Check Credit

**R6. Customer balance.** A customer's `balance` = the sum of the `amount_total` of their orders that are not shipped (`date_shipped` is null). It adjusts when an order's total changes, when an order is shipped or unshipped, added, deleted, or moved to another customer (both customers adjust).
**Pattern:** sum (with a condition).

**R7. Balance may not exceed the credit limit.** After every change that affects it (an order or item change, or a change to the customer's `credit_limit`), a customer's `balance` must not exceed their `credit_limit`. The whole transaction is rejected with the message `<name>: balance <balance> exceeds credit limit <credit_limit>` (HTTP 400).
**Pattern:** constraint.

**Decision for the build (2026-12-01):** null `credit_limit` means no limit.

version: 1.0
created: 2026-12-01
created_by: claude-opus-5-5
```

---
_Generated 2026-12-01 17:47_
