# Logic Flow — customs_desk [copy_and_timeout]

> Scoped to requirement: **copy_and_timeout**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_copy_and_timeout.svg)

</td>
<td width="35%">

### Rules

1. `CUSTDECL` → `_clone` (row_event) — CUSTDECL event: a new declaration that names the one it copies (CLONED_FROM_OID) gets that declaration's agency,

</td>
</tr>
</table>

## Requirements

```
Feature: Copy and Timeout

**R20. Copy.** Copying a declaration makes a new DRFT declaration for a new shipment number, with the same agency, port,
declared value, remarks, lines and parties, and a link to the original. The submit time and release date are not copied.

**R21. Timeout.** A declaration in SUBM with no response from the authority 4 hours after its submit time moves to TMOT.
The scheduler checks every 15 minutes.

version: 1.0
created: 2026-12-16T04:44:15Z
created_by: claude-opus-5-5 (customs_desk modernization test, build only)
```

---
_Generated 2026-12-15 20:49_
