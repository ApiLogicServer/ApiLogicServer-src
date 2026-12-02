# Logic Flow — demo_eai_modernized [shipping_message]

> Scoped to requirement: **shipping_message**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_shipping_message.svg)

</td>
<td width="35%">

### Rules

1. `Order` → `_publish_order_shipping` (after_flush) — Order publish: sends the shipped Order to Kafka topic order_shipping, shaped as

</td>
</tr>
</table>

## Requirements

```
Feature: Shipping Message

**R8. Publish shipped orders.** When an order's `date_shipped` is set (changed to a non-null value, or the order is inserted already shipped), the order is published to Kafka topic `order_shipping`, once the transaction commits (not if it rolls back). Message: `message_formats/order_shipping.json`: `order_id`, `order_date` (`CreatedOn`, as text), `customer_name`, `total` (`amount_total`), and `items` (each item's `quantity`, `product_name`, `unit_price`, in item id order).
**Pattern:** integration side effect.

- With no broker configured (`KAFKA_SERVER` unset), the message is recorded but not sent ("simulated" mode), and `GET /kafka_log` lists what was published.
- A failed delivery is logged, not raised: the order stays shipped.

**Decision for the build (2026-12-01):** publish only when `date_shipped` goes from null to a date (or the order is inserted shipped); changing one ship date to another does not publish again.

version: 1.0
created: 2026-12-01
created_by: claude-opus-5-5
```

---
_Generated 2026-12-01 17:47_
