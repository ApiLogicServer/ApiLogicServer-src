# Logic Flow — demo_eai_modernized [b2b_order_intake]

> Scoped to requirement: **b2b_order_intake**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_b2b_order_intake.svg)

</td>
<td width="35%">

### Rules

1. constraint: `Item`<br>
2. `Order` → `_created_on_default` (early) — Order event: on insert, sets CreatedOn to today when the caller gave none (decision: every path, not only B2B).<br>
3. `OrderB2bMessage` → `_publish_order_b2b_blob` (after_flush) — OrderB2bMessage event: publishes the raw partner message to order_b2b_processed after Tx 1 is flushed, so

</td>
</tr>
</table>

## Requirements

```
Feature: B2B Order Intake

**R9. Orders arrive as partner messages.** A partner order (`message_formats/order_b2b.json`) arrives on Kafka topic `order_b2b`, or by `POST /OrderB2B` (JSON body), and becomes one order with its items:
- `Account` → the order's customer, found by `name`
- `Notes` → `notes`
- `CreatedOn` = today's date
- each entry of `Items`: `Name` → the item's product, found by `name`; `QuantityOrdered` → `quantity`

Prices, amounts, totals, balance and the credit check then follow from R1–R7: a B2B order that exceeds the customer's credit is rejected like any other.
**Pattern:** inbound messages.

**R10. B2B message validation.** The whole message is rejected (nothing saved) when:
- the customer is unknown: `unknown customer: '<Account>'` (HTTP 422)
- `Items` is missing or empty: `order has no Items` (HTTP 400)
- a product is unknown: `unknown product: '<Name>'` (HTTP 422)
- a `QuantityOrdered` is not a positive integer: `bad QuantityOrdered for '<Name>': <value>` (HTTP 400)

**Decision for the build (2026-12-01):** quantity must be positive, and `CreatedOn` defaults to today, on every path (REST too).

version: 1.0
created: 2026-12-01
created_by: claude-opus-5-5
```

---
_Generated 2026-12-01 17:47_
