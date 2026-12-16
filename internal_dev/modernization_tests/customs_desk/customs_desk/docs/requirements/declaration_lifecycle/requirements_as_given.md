# customs_desk: Declaration Lifecycle - requirements

Reference extraction for the customs_desk modernization test, written by hand to the extraction.md 1.8 contract. The
build-only run starts from it, so the build is tested on a correct package.

- Source: BrokerWorks (synthetic legacy, Java EE style), no release number; citation base `legacy/`
- Legend: **[inferred]** = my reading, not stated in the code; **[simplified]** = a deliberate reduction.
- **Extracted with:** genai-logic 17.05.66 (pip show ApiLogicServer); extraction.md 1.8; hand-written reference
- **Date:** 2026-12-15

**Inputs read:** every file under `legacy/` (35 files): `db/schema.sql`, `db/seed.sql`, `config/declarationRules.xml`,
`config/sql/requiredFields/*.sql`, `src/main/java/com/acme/brokerworks/{entity,action,util}/*.java`.
**Not read:** none.

Keys: every `*_OID` is 32 upper-case hex characters, made by `Oid.next()` (`util/Oid.java` line 7). Generate them the same
way (logic_bank_api.md, "Application-generated keys").

## 1. Data

Tables: `CUST_DECL` (the declaration), its children `CUST_DECL_LINE`, `CUST_DECL_PARTY`, `CUST_DECL_ACTIVITY`,
`AUTH_RESPONSE`, and the code table `MASTER_CODE` (natural key `LIST_NM, CODE_VAL`). The legacy schema declares no foreign
keys (`db/schema.sql` line 2): the JPA mappings are the evidence.

**Relationships:**

| Child | Parent | Columns | Declared in legacy schema | Added as | Evidence |
|---|---|---|---|---|---|
| CUST_DECL_LINE | CUST_DECL | DECL_OID | no | foreign key | `entity/CustDeclLine.java` line 13, `@ManyToOne @JoinColumn(name = "DECL_OID")` |
| CUST_DECL_PARTY | CUST_DECL | DECL_OID | no | foreign key | `entity/CustDeclParty.java` line 13 |
| CUST_DECL_ACTIVITY | CUST_DECL | DECL_OID | no | foreign key | `entity/CustDeclActivity.java` line 13 |
| AUTH_RESPONSE | CUST_DECL | DECL_OID | no | foreign key | `entity/AuthResponse.java` line 13 |
| CUST_DECL (copy) | CUST_DECL (original) | CLONED_FROM_OID | no | foreign key (self) | `entity/CustDecl.java` line 29 |
| CUST_DECL | MASTER_CODE | STATUS_LIST_NM, STATUS_CD → LIST_NM, CODE_VAL | no | foreign key to the natural key (it is MASTER_CODE's primary key) | `action/SaveStatusDesc.java` lines 11-14: a lookup that throws when the code is missing, so a status must exist in MASTER_CODE |

`AGENCY_CD` also holds MASTER_CODE values (list `AGENCY`, `db/seed.sql` lines 10-12), but the row has no list-name
column and nothing in the code looks it up: see the 🔴 decision in section 9.

**Derived values:**

| Table.column | Requirement | Stored |
|---|---|---|
| CUST_DECL_LINE.LINE_VALUE_AMT | R5 | existing legacy column |
| CUST_DECL.LINE_TOTAL_AMT | R6 | existing legacy column |
| CUST_DECL.LINE_CNT | R7 | existing legacy column |
| CUST_DECL.STATUS_DESC | R9 | existing legacy column |
| CUST_DECL.SUBMIT_TMSTP | R15 | existing legacy column |
| CUST_DECL.RELEASE_DT | R18 | existing legacy column |

## 2. Save the Form

Feature: Save the Form

**R1. Editable only while with the broker.** A declaration, its lines and its parties can be changed only in status DRFT,
REJD or TMOT; otherwise the save fails with "cannot be changed in status ...".
*Source:* `action/CheckEditable.java` line 10; `util/DeclStatus.java` line 22

**R2. A blank field keeps the stored value.** On save, a blank entry port, agency or remarks keeps the stored value; a
declared value of 0 also counts as blank.
*Source:* `action/MergeHeaderPreserveExisting.java` lines 15-19

**R3. Lines and parties are the grid.** Saving replaces the declaration's lines (numbered 1, 2, ... in order) and
parties. [simplified] In the API this is ordinary inserts, updates and deletes of the child rows.
*Source:* `action/ReplaceLinesAndParties.java` lines 10-24

**R4. Last updated.** Every save stamps the user and time.
*Source:* `action/PersistDeclaration.java` lines 10-11

## 3. Declaration Totals

Feature: Declaration Totals

**R5. Line value** = quantity × unit value (a missing value counts as 0).
*Source:* `action/RecalcDeclTotals.java` lines 13-16

**R6. Line total** = the sum of the declaration's line values.
*Source:* `action/RecalcDeclTotals.java` lines 17, 20

**R7. Line count** = the number of the declaration's lines.
*Source:* `action/RecalcDeclTotals.java` lines 18, 21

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

## 6. Authority Response

Feature: Authority Response

**R18. Response.** Each response from the authority (`message_formats/authority_response_in.json`) is stored, and moves
the declaration: ACK to ACKD, REJ to REJD, HLD to HELD, REL to RELS. A release also sets the release date to the
response time. A response that is not an allowed transition (R8) is kept, the status does not change, and the activity
says it was ignored.
*Source:* `action/InsertAuthorityResponse.java` lines 9-17; `action/ApplyResponseStatus.java` lines 9-19; `util/DeclStatus.java` lines 19-20

## 7. Cancel

Feature: Cancel

**R19. Cancel.** Cancelling follows R8. When the declaration had been sent (it was SUBM, ACKD or HELD), a cancel
message goes to the authority: `message_formats/cancel_out.json`.
*Source:* `config/declarationRules.xml` ruleSet cancelDeclaration; `action/PublishToAuthority.java` lines 12-13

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

## 9. Decisions

**🔴 Decision for the build:** The timeout (4 hours) and the value tolerance (10%) are constants in the legacy
(`declarationRules.xml` timeoutHours; `ValidateDeclaration.java` line 19). Proposed: SysConfig columns
`timeout_hours` and `value_tolerance_pct` (schema_changes.sql adds them).

**🔴 Decision for the build:** `AGENCY_CD` is a MASTER_CODE code with no list-name column. Proposed: leave it without a
foreign key for now (adding `AGENCY_LIST_NM` would be a schema change beyond this process).

## 10. Out of scope

The UI screens, the scheduler's infrastructure (`timeoutScan` runs from the container's timer), the JMS infrastructure
(`util/JmsSender.java`).

## 11. Sample data

| Rows | Exercise |
|---|---|
| Declaration A...0001 (DRFT, complete, 2 lines, importer and vendor) | R5-R7, a submit that passes (R11-R16) |
| Declaration A...0002 (DRFT, FOOD, empty) | R11, R12 and R15: every problem at once |
| Declaration A...0003 (SUBM, STEEL, 1 line, no vendor) | R18 (responses), R19 (cancel sends), R21 (timeout) |

## Appendix A: Scope

The process covers the whole of this small legacy: 6 of 6 tables, all 35 files (about 810 lines, 600 of them code).
