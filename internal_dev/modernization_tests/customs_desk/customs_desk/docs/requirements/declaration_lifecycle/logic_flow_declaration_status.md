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
2. `USER_ID = USER_ID or models.SysConfig.user_id()`<br>
3. `ACT_TMSTP = ACT_TMSTP or datetime.datetime.now()`<br>
4. `STATUS_CD = state(status_action, SysDeclStatusTransition)`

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
created: 2026-12-16T04:44:15Z
created_by: claude-opus-5-5 (customs_desk modernization test, build only)
```

---
_Generated 2026-12-15 20:49_
