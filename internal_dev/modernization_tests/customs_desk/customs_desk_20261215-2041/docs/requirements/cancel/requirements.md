# Cancel

Verbatim excerpt of docs/requirements/declaration_lifecycle/requirements.md (process declaration_lifecycle).
Logic: logic/logic_discovery/declaration_lifecycle/cancel.py

## 7. Cancel

Feature: Cancel

**R19. Cancel.** Cancelling follows R8. When the declaration had been sent (it was SUBM, ACKD or HELD), a cancel
message goes to the authority: `message_formats/cancel_out.json`.
*Source:* `config/declarationRules.xml` ruleSet cancelDeclaration; `action/PublishToAuthority.java` lines 12-13
