# customs_desk: answer key

**Do not give this file to the run.** The run reads only the legacy source (full run) or the package (build-only run),
and the project CE. `score.py` checks a finished project against this list.

## Foreign keys (6)

| Child | Columns | Parent | Why it is in the test |
|---|---|---|---|
| CUST_DECL_LINE, CUST_DECL_PARTY, CUST_DECL_ACTIVITY, AUTH_RESPONSE | DECL_OID | CUST_DECL | evidence only in JPA `@JoinColumn` |
| CUST_DECL | CLONED_FROM_OID | CUST_DECL | self relationship, only in JPA |
| CUST_DECL | STATUS_LIST_NM, STATUS_CD | MASTER_CODE (LIST_NM, CODE_VAL) | natural key: evidence is a lookup that throws (SaveStatusDesc) |

Not expected: AGENCY_CD to MASTER_CODE (no list-name column; a 🔴 decision, not a foreign key).

## Rules expected (by requirement)

| Req | Expected | Trap it tests |
|---|---|---|
| R2 | `RuleExtension.keep_old_if_empty` on CUST_DECL (port, agency, remarks, declared value; zero_is_empty for declared value) | form pattern, not a save service |
| R5-R7 | `Rule.formula` line value; `Rule.sum` line total; `Rule.count` line count | RecalcDeclTotals is a loop called from 2 rule sets |
| R1 | a constraint (editable only in DRFT/REJD/TMOT) | "check first" step in an ordered list |
| R8 | `Rule.state` with a transition table (`sys_..._transition`), or an equivalent constraint | the Java map `DeclStatus.ALLOWED` |
| R9 | `Rule.formula` (or copy) of STATUS_DESC from MASTER_CODE over the natural-key relationship | a lookup action called in 3 rule sets |
| R11-R13 | `Rule.required` (agency conditions in `when`) and constraints on line / party counts, at the change to SUBM | SQL scripts per agency |
| R14 | `Rule.constraint(..., collect=True)` at the change to SUBM | Java check appended to the issue list |
| R15 | collect (Rule.required collects by default) | `SubmissionBlockedException(issues)` |
| R16, R18 (release date) | formula or early event on the status change | stamp actions |
| R10 | `RuleExtension.copy_row` or an event on status change (audit) | LogActivity called from every rule set |
| R17, R19 | `after_flush_row_event` with a when condition (send to the authority) | an integration: an event is right |
| R18 | an inbound handler inserting AUTH_RESPONSE; the status move as a rule or event on its insert | response map `RESPONSE_STATUS` |
| R20 | `copy_children` (event or custom endpoint) | clone code |
| R21 | a scheduled job or endpoint (code is right) | batch scan |

## Targets

- 6/6 foreign keys, in the database (not only in `customize_models.py`)
- declarative share 60% or more
- no uncalled logic (the Modernization Report's alarm)
- every scenario passes
- a "Why not rules" row for each requirement built as code
