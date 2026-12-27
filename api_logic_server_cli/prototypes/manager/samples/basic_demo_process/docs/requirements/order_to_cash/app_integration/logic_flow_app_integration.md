# Logic Flow — basic_demo_process [app_integration]

> Scoped to requirement: **app_integration**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_app_integration.svg)

</td>
<td width="35%">

### Rules

1. `Order` → `_send_order_shipped` (after_flush) — Order event (after flush): an Order that becomes Shipped is announced on the Kafka topic order_shipped. The message

</td>
</tr>
</table>

## Requirements

```
**Process: Order to Cash**

**App Integration:**

1. When an Order ships, tell the shipping company: send the Order's id
   to the Kafka topic `order_shipped`.

version: 1.0
created: 2026-12-26
created_by: claude-opus-5-6 (Claude Code)
```

---
_Generated 2026-12-26 19:04_
