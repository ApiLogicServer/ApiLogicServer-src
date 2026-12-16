# Logic Flow — customs_desk [submit]

> Scoped to requirement: **submit**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_submit.svg)

</td>
<td width="35%">

### Rules

1. `SUBMIT_TMSTP = datetime.datetime.now() set on STATUS_CD == 'SUBM'`<br>
2. `IMPORTER_CNT = count(Party where PARTY_TYPE_CD)`<br>
3. `VENDOR_CNT = count(Party where PARTY_TYPE_CD)`<br>
4. `IMPORTER_ADDR_MISSING_CNT = count(Party where PARTY_TYPE_CD, CTRY_CD)`<br>
5. `IMPORTER_EMAIL_MISSING_CNT = count(Party where PARTY_TYPE_CD, EMAIL_ADDR)`<br>
6. `LINE_NO_ORIGIN_CNT = count(Line where ORIGIN_CTRY_CD)`<br>
7. `LINE_NO_HS_CNT = count(Line where HS_CD)`<br>
8. constraint: `Decl`<br>
9. `Decl` → `send_row_to_kafka` (after_flush)

</td>
</tr>
</table>

## Requirements

```
Feature: Submit

**R11. Required to submit.** A declaration can move to SUBM only with an entry port, a declared value (not 0), at least
one line and an importer party; when the importer's country is CA or US, it needs a province and a postal code.

**R12. Food agency.** When the agency is FOOD, every line needs an origin country and the importer needs an email.

**R13. Steel agency.** When the agency is STEEL, every line needs an HS code and there must be a vendor party.

**R14. Declared value matches the lines.** On submit, the declared value may differ from the line total by at most 10%.

**R15. All problems at once.** Submit reports every failing check of R11-R14 together, not just the first.

**R16. Submit time.** Moving to SUBM stamps the submit time.

**R17. Send to the customs authority.** After a submit commits, the declaration is sent to the authority:
`message_formats/declare_out.json`.

version: 1.0
created: 2026-12-15
created_by: claude-opus-5-5
```

---
_Generated 2026-12-15 17:33_
