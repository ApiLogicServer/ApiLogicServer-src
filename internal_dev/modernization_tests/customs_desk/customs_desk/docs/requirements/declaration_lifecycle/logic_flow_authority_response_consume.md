# Logic Flow — customs_desk [authority_response_consume]

> Scoped to requirement: **authority_response_consume**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_authority_response_consume.svg)

</td>
<td width="35%">

### Rules

1. `received_at = received_at or datetime.datetime.now()`<br>
2. `AuthorityResponseMsg` → `_publish_authority_response` (after_flush) — AuthorityResponseMsg event: publishes the raw blob to authority_response_in_processed after Tx 1 commits, so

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
