# Logic Flow — basic_demo_process [app_integration]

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
**App Integration:**

1. When an Order ships, tell the shipping company: send the Order's id to the Kafka topic `order_shipped`.

version: 1.0
created: 2026-12-28T06:20:50Z
created_by: claude-opus-5-5 (Claude Code)
```

---
_Generated 2026-12-27 22:51_
