# declaration_lifecycle: Code Inventory

Citation base: `internal_dev/modernization_tests/customs_desk/legacy/`

## Legacy code behind each requirement

| Req | Legacy | Lines |
|---|---|---|
| R1 Editable | `src/main/java/com/acme/brokerworks/action/CheckEditable.java` 1-13; `util/DeclStatus.java` 22 | 14 |
| R2 Keep blank | `action/MergeHeaderPreserveExisting.java` 1-22 | 22 |
| R3 Lines and parties | `action/ReplaceLinesAndParties.java` 1-27 | 27 |
| R4 Last updated | `action/PersistDeclaration.java` 1-15 | 15 |
| R5-R7 Totals | `action/RecalcDeclTotals.java` 1-24 | 24 |
| R8 Transitions | `util/DeclStatus.java` 1-30; `action/ChangeStatus.java` 1-14 | 44 |
| R9 Status description | `action/SaveStatusDesc.java` 1-18 | 18 |
| R10 Activity | `action/LogActivity.java` 1-22 | 22 |
| R11-R15 Submit checks | `config/sql/requiredFields/*.sql` 1-37; `util/DbDeclValidation.java` 1-30; `util/ValidationIssue.java` 1-20; `action/ValidateDeclaration.java` 1-24 | 111 |
| R16 Submit time | `action/StampSubmitTime.java` 1-11 | 11 |
| R17, R19 Send | `action/PublishToAuthority.java` 1-27; `util/JmsSender.java` 1-7 | 34 |
| R18 Response | `action/InsertAuthorityResponse.java` 1-20; `action/ApplyResponseStatus.java` 1-21 | 41 |
| R20 Copy | `action/CloneDeclaration.java` 1-41 | 41 |
| R21 Timeout | `action/ProcessTimeouts.java` 1-25 | 25 |
| (shared) rule sets, context, keys, loading, entities | `config/declarationRules.xml`; `util/RuleContext.java`, `RuleAction.java`, `Oid.java`; `action/LoadDeclaration.java`; `entity/*.java` | ~290 |

## Outside writers

None: every change goes through the rule sets.

## System totals

35 files, 810 lines (about 600 of them code), all read: 100% of the system.
