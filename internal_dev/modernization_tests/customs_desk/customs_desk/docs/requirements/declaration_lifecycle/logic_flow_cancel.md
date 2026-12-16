# Logic Flow — customs_desk [cancel]

> Scoped to requirement: **cancel**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_cancel.svg)

</td>
<td width="35%">

### Rules

1. `CUSTDECL` → `send_row_to_kafka` (after_flush)

</td>
</tr>
</table>

## Requirements

```
Feature: Cancel

**R19. Cancel.** Cancelling follows R8. When the declaration had been sent (it was SUBM, ACKD or HELD), a cancel
message goes to the authority: `message_formats/cancel_out.json`.

version: 1.0
created: 2026-12-16T04:44:15Z
created_by: claude-opus-5-5 (customs_desk modernization test, build only)
```

---
_Generated 2026-12-15 20:49_
