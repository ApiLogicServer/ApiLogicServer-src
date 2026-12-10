# Logic Flow — basic_demo_states [app_integration]

> Scoped to requirement: **app_integration**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_app_integration.svg)

</td>
<td width="35%">

### Rules

1. `Order` → `send_row_to_kafka` (after_flush)

</td>
</tr>
</table>

## Requirements

```
Use case: App Integration
    1. Publish the Order to Kafka topic 'order_shipping' when it is Shipped.

version: 1.0
created: 2026-12-09T12:00:00
created_by: claude-opus-5-5
```

---
_Generated 2026-12-10 10:41_
