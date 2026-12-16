# Logic Flow — customs_desk [authority_response]

> Scoped to requirement: **authority_response**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_authority_response.svg)

</td>
<td width="35%">

### Rules

1. `AUTHRESPONSE` → `apply_response` (row_event) — AUTHRESPONSE event: a stored response requests its action on the declaration (ACK acknowledge, REJ reject,<br>
2. `AuthorityResponseMsg` → `publish_authority_response` (after_flush) — AuthorityResponseMsg event: publishes the raw blob to authority_response_processed after Tx 1 commits, so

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
created: 2026-12-15
created_by: claude-opus-5-5
```

---
_Generated 2026-12-15 17:33_
