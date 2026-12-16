# Declaration Totals

Verbatim excerpt of docs/requirements/declaration_lifecycle/requirements.md (process declaration_lifecycle).
Logic: logic/logic_discovery/declaration_lifecycle/declaration_totals.py

## 3. Declaration Totals

Feature: Declaration Totals

**R5. Line value** = quantity × unit value (a missing value counts as 0).
*Source:* `action/RecalcDeclTotals.java` lines 13-16

**R6. Line total** = the sum of the declaration's line values.
*Source:* `action/RecalcDeclTotals.java` lines 17, 20

**R7. Line count** = the number of the declaration's lines.
*Source:* `action/RecalcDeclTotals.java` lines 18, 21
