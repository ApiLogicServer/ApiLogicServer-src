# Logic Flow — customs_desk [authority_response]

> Scoped to requirement: **authority_response**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_authority_response.svg)

</td>
<td width="35%">

### Rules

1. `AUTHRESPONSE` → `_apply_response` (commit) — AUTHRESPONSE event: a stored authority response requests its action on the declaration, if the action applies

</td>
</tr>
</table>

## Requirements

```
Feature: Authority Response

**R18. Response.** Each response from the authority (`message_formats/authority_response_in.json`) is stored, and moves
the declaration: ACK to ACKD, REJ to REJD, HLD to HELD, REL to RELS. A release also sets the release date to the
response time. A response that is not an allowed transition (R8) is kept, the status does not change, and the activity
says it was ignored.

version: 1.0
created: 2026-12-16T04:44:15Z
created_by: claude-opus-5-5 (customs_desk modernization test, build only)
```

---
_Generated 2026-12-15 20:49_
