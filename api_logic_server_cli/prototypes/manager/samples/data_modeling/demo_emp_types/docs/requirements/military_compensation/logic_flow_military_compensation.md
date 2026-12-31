# Logic Flow — demo_emp_types [military_compensation]

> Scoped to requirement: **military_compensation**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_military_compensation.svg)

</td>
<td width="35%">

### Rules

1. `military_stipend = (service_years or 0) * models.SysConfig.current().military_stipend_per_year if military == 'yes' else 0`<br>
2. `total_compensation = (salary or 0) + (military_stipend or 0)`<br>
3. constraint: `Employee`

</td>
</tr>
</table>

## Requirements

```
Feature: Military Compensation

Employees may also have a military classification, independent of employment type.
Military employees have a branch (TEXT: 'Army', 'Navy', 'Air Force', 'Marines', 'Coast Guard'),
a rank (TEXT), and service_years (INTEGER).
Military employees receive a military_stipend (REAL) = service_years * 100.
Total compensation for military employees = salary + military_stipend.
Total compensation for non-military employees = salary.

version: 1.0
created: 2026-12-31T05:55:00Z
created_by: claude-opus-5-5 (implement reqs trial, demo_emp_types)
```

---
_Generated 2026-12-30 22:04_
