# Logic Flow — customs_desk [save_the_form]

> Scoped to requirement: **save_the_form**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_save_the_form.svg)

</td>
<td width="35%">

### Rules

1. constraint: `CUSTDECL`<br>
2. constraint: `CUSTDECLLINE`<br>
3. constraint: `CUSTDECLPARTY`

</td>
</tr>
</table>

## Requirements

```
Feature: Save the Form

**R1. Editable only while with the broker.** A declaration, its lines and its parties can be changed only in status DRFT,
REJD or TMOT; otherwise the save fails with "cannot be changed in status ...".

**R2. A blank field keeps the stored value.** On save, a blank entry port, agency or remarks keeps the stored value; a
declared value of 0 also counts as blank.

**R3. Lines and parties are the grid.** Saving replaces the declaration's lines (numbered 1, 2, ... in order) and
parties. [simplified] In the API this is ordinary inserts, updates and deletes of the child rows.

**R4. Last updated.** Every save stamps the user and time.

version: 1.0
created: 2026-12-16T04:44:15Z
created_by: claude-opus-5-5 (customs_desk modernization test, build only)
```

---
_Generated 2026-12-15 20:49_
