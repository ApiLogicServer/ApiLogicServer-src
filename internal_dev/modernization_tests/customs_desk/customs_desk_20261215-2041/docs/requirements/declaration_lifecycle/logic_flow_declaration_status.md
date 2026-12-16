# Logic Flow — customs_desk [declaration_status]

> Scoped to requirement: **declaration_status**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_declaration_status.svg)

</td>
<td width="35%">

### Rules

1. `STATUS_DESC = copy(CODE_DESC)`<br>
2. `STATUS_CD = state(status_action, SysDeclStatusTransition) [overdue]`<br>
3. `CUSTDECL` → `record_activity` (commit) — CUSTDECL event: records a CUSTDECLACTIVITY row for each save, submit, response, cancel, copy and timeout,

</td>
</tr>
</table>

## Requirements

```
Feature: Declaration Status

**R8. Allowed transitions.** A declaration moves only along these transitions; any other change of status fails with
"Cannot move declaration from ... to ...".

| From | To |
|---|---|
| DRFT, REJD, TMOT | SUBM, CANC |
| SUBM | ACKD, REJD, HELD, RELS, TMOT, CANC |
| ACKD | HELD, RELS, REJD, CANC |
| HELD | RELS, REJD, CANC |
| RELS, CANC | (none: final) |

**R9. Status description** is the status code's description in MASTER_CODE (list DECL_STATUS); an unknown code fails.

**R10. Activity.** Every save, submit, response, cancel, copy and timeout records an activity row: type, the status
before and after, the user and the time.

version: 1.0
created: 2026-12-15
created_by: claude-opus-5-5
```

---
_Generated 2026-12-15 17:33_
