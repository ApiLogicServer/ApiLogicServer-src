# Copy and Timeout

Verbatim excerpt of docs/requirements/declaration_lifecycle/requirements.md (process declaration_lifecycle).
Logic: logic/logic_discovery/declaration_lifecycle/copy_and_timeout.py

## 8. Copy and Timeout

Feature: Copy and Timeout

**R20. Copy.** Copying a declaration makes a new DRFT declaration for a new shipment number, with the same agency, port,
declared value, remarks, lines and parties, and a link to the original. The submit time and release date are not copied.
*Source:* `action/CloneDeclaration.java` lines 11-38

**R21. Timeout.** A declaration in SUBM with no response from the authority 4 hours after its submit time moves to TMOT.
The scheduler checks every 15 minutes.
*Source:* `action/ProcessTimeouts.java` lines 11-22; `config/declarationRules.xml` ruleSet timeoutScan

**Finding:** Submit changes the status before it validates (`declarationRules.xml`, submitDeclaration: ChangeStatus, then
ValidateDeclaration); a failed validation rolls the change back. The modern rule checks at the change to SUBM, same result.

**Finding:** The status description is stored with the code (R9), so it is a copy of MASTER_CODE that must follow
the status.
