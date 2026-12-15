# Logic Flow — basic_demo_states [notify_shipping]

> Scoped to requirement: **notify_shipping**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_notify_shipping.svg)

</td>
<td width="35%">

### Rules

1. `Order` → `send_row_to_kafka` (after_flush)

</td>
</tr>
</table>

## Requirements

```
Notify Shipping:
    1. Publish the Order to Kafka topic 'order_shipping' when it is Shipped.

version: 1.0
created: 2026-12-14T20:50:00
created_by: claude-opus-5-5 (Claude Code)
```

---
_Generated 2026-12-14 20:51_
