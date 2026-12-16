# declaration_lifecycle: Code Inventory

Citation base: `../../org_git/ApiLogicServer-src/internal_dev/modernization_tests/customs_desk/legacy/` (from the Manager root)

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

| File | Lines | In scope |
|---|---|---|
| `config/declarationRules.xml` | 80 | all |
| `config/sql/requiredFields/checkCommonRequiredFields.sql` | 24 | all |
| `config/sql/requiredFields/checkRequiredFieldsFOOD.sql` | 6 | all |
| `config/sql/requiredFields/checkRequiredFieldsSTEEL.sql` | 7 | all |
| `db/schema.sql` | 77 | all (replaced by the dev database and generated models) |
| `src/main/java/com/acme/brokerworks/action/ApplyResponseStatus.java` | 20 | all |
| `src/main/java/com/acme/brokerworks/action/ChangeStatus.java` | 14 | all |
| `src/main/java/com/acme/brokerworks/action/CheckEditable.java` | 13 | all |
| `src/main/java/com/acme/brokerworks/action/CloneDeclaration.java` | 40 | all |
| `src/main/java/com/acme/brokerworks/action/InsertAuthorityResponse.java` | 19 | all |
| `src/main/java/com/acme/brokerworks/action/LoadDeclaration.java` | 14 | all (plumbing: replaced by the generated API and the engine) |
| `src/main/java/com/acme/brokerworks/action/LogActivity.java` | 21 | all |
| `src/main/java/com/acme/brokerworks/action/MergeHeaderPreserveExisting.java` | 22 | all |
| `src/main/java/com/acme/brokerworks/action/PersistDeclaration.java` | 15 | all (plumbing: replaced by the generated API and the engine) |
| `src/main/java/com/acme/brokerworks/action/ProcessTimeouts.java` | 24 | all |
| `src/main/java/com/acme/brokerworks/action/PublishToAuthority.java` | 26 | all |
| `src/main/java/com/acme/brokerworks/action/RecalcDeclTotals.java` | 23 | all |
| `src/main/java/com/acme/brokerworks/action/ReplaceLinesAndParties.java` | 27 | all (plumbing: replaced by the generated API and the engine) |
| `src/main/java/com/acme/brokerworks/action/SaveStatusDesc.java` | 17 | all |
| `src/main/java/com/acme/brokerworks/action/StampSubmitTime.java` | 11 | all |
| `src/main/java/com/acme/brokerworks/action/ValidateDeclaration.java` | 24 | all |
| `src/main/java/com/acme/brokerworks/entity/AuthResponse.java` | 21 | all (replaced by generated models) |
| `src/main/java/com/acme/brokerworks/entity/CustDecl.java` | 39 | all (replaced by generated models) |
| `src/main/java/com/acme/brokerworks/entity/CustDeclActivity.java` | 24 | all (replaced by generated models) |
| `src/main/java/com/acme/brokerworks/entity/CustDeclLine.java` | 24 | all (replaced by generated models) |
| `src/main/java/com/acme/brokerworks/entity/CustDeclParty.java` | 26 | all (replaced by generated models) |
| `src/main/java/com/acme/brokerworks/entity/MasterCode.java` | 20 | all (replaced by generated models) |
| `src/main/java/com/acme/brokerworks/util/DbDeclValidation.java` | 27 | all |
| `src/main/java/com/acme/brokerworks/util/DeclStatus.java` | 28 | all |
| `src/main/java/com/acme/brokerworks/util/JmsSender.java` | 7 | all (plumbing: replaced by the generated API and the engine) |
| `src/main/java/com/acme/brokerworks/util/Oid.java` | 9 | all (plumbing: replaced by the generated API and the engine) |
| `src/main/java/com/acme/brokerworks/util/RuleAction.java` | 5 | all (plumbing: replaced by the generated API and the engine) |
| `src/main/java/com/acme/brokerworks/util/RuleContext.java` | 11 | all (plumbing: replaced by the generated API and the engine) |
| `src/main/java/com/acme/brokerworks/util/ValidationIssue.java` | 18 | all |
| **Total** | **783** | **100%** |

Not counted: `db/seed.sql` (27 lines of sample data).
