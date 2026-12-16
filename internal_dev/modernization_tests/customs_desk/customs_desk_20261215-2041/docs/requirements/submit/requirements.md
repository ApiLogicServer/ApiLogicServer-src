# Submit

Verbatim excerpt of docs/requirements/declaration_lifecycle/requirements.md (process declaration_lifecycle).
Logic: logic/logic_discovery/declaration_lifecycle/submit.py

## 5. Submit

Feature: Submit

**R11. Required to submit.** A declaration can move to SUBM only with an entry port, a declared value (not 0), at least
one line and an importer party; when the importer's country is CA or US, it needs a province and a postal code.
*Source:* `config/sql/requiredFields/checkCommonRequiredFields.sql` lines 3-24

**R12. Food agency.** When the agency is FOOD, every line needs an origin country and the importer needs an email.
*Source:* `config/sql/requiredFields/checkRequiredFieldsFOOD.sql` lines 2-6; `util/DbDeclValidation.java` lines 14-17

**R13. Steel agency.** When the agency is STEEL, every line needs an HS code and there must be a vendor party.
*Source:* `config/sql/requiredFields/checkRequiredFieldsSTEEL.sql` lines 2-7

**R14. Declared value matches the lines.** On submit, the declared value may differ from the line total by at most 10%.
*Source:* `action/ValidateDeclaration.java` lines 15-20

**R15. All problems at once.** Submit reports every failing check of R11-R14 together, not just the first.
*Source:* `action/ValidateDeclaration.java` line 22; `util/ValidationIssue.java` lines 11-13

**R16. Submit time.** Moving to SUBM stamps the submit time.
*Source:* `action/StampSubmitTime.java` line 9

**R17. Send to the customs authority.** After a submit commits, the declaration is sent to the authority:
`message_formats/declare_out.json`.
*Source:* `action/PublishToAuthority.java` lines 14-24
