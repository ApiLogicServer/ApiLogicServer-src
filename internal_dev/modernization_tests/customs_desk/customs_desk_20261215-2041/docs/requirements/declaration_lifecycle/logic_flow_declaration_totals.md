# Logic Flow — customs_desk [declaration_totals]

> Scoped to requirement: **declaration_totals**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_declaration_totals.svg)

</td>
<td width="35%">

### Rules

1. `LINE_VALUE_AMT = round2(D(QTY) * D(UNIT_VALUE_AMT))`<br>
2. `LINE_TOTAL_AMT = sum(LINE_VALUE_AMT)`<br>
3. `LINE_CNT = count(CUSTDECLLINE)`

</td>
</tr>
</table>

## Requirements

```
Feature: Declaration Totals

**R5. Line value** = quantity × unit value (a missing value counts as 0).

**R6. Line total** = the sum of the declaration's line values.

**R7. Line count** = the number of the declaration's lines.

version: 1.0
created: 2026-12-15
created_by: claude-opus-5-5
```

---
_Generated 2026-12-15 17:33_
