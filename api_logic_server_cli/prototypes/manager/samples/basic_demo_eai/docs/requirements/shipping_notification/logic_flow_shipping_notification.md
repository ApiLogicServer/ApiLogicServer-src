# Logic Flow — basic_demo_eai [shipping_notification]

> Scoped to requirement: **shipping_notification**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_shipping_notification.svg)

</td>
<td width="35%">

### Rules

1. `Order` → `send_row_to_kafka` (after_flush)

</td>
</tr>
</table>

## Requirements

```
Feature: Kafka Publish Shipping Notification

  Scenario: Notify shipping when an order is dispatched
    Given an Order exists
    When date_shipped is set
    Then publish to Kafka topic order_shipping
    And use message_formats/order_shipping.json as the message shape
    And use by-example publish rather than key-only publish
```

---
_Generated 2026-12-20 16:58_
