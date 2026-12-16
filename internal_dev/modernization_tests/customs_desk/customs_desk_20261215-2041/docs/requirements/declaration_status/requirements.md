# Declaration Status

Verbatim excerpt of docs/requirements/declaration_lifecycle/requirements.md (process declaration_lifecycle).
Logic: logic/logic_discovery/declaration_lifecycle/declaration_status.py

## 4. Declaration Status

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

*Source:* `util/DeclStatus.java` lines 9-16; `action/ChangeStatus.java` line 10

**R9. Status description** is the status code's description in MASTER_CODE (list DECL_STATUS); an unknown code fails.
*Source:* `action/SaveStatusDesc.java` lines 11-15

**R10. Activity.** Every save, submit, response, cancel, copy and timeout records an activity row: type, the status
before and after, the user and the time.
*Source:* `action/LogActivity.java` lines 9-20; `config/declarationRules.xml` (each ruleSet ends with LogActivity)
