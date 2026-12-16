## Ad-Libs Report
**8 items need your review. 12 FYIs — standard patterns, no action needed.**

---

## Walkthrough

Built by Claude Code, model claude-opus-5-5 (customs_desk modernization test, build only), from the hand-written package
`customs_desk_modernization/declaration_lifecycle` (copied to `docs/requirements/declaration_lifecycle/`).

1. **Basic data model** — the legacy tables as given: CUST_DECL with CUST_DECL_LINE, CUST_DECL_PARTY, CUST_DECL_ACTIVITY, AUTH_RESPONSE, and MASTER_CODE; 32-character application-generated keys.
2. **Derived/predicted schema additions** — constants → sys_config (schema_changes.sql: timeout_hours, value_tolerance_pct, default_user_id); the 6 relationships of requirements.md section 1 were already foreign keys in the dev database (build_dev_db.py), so none to add; States → `sys_decl_status_transition` (20 rows, MASTER_CODE is the state table); existence counts IMPORTER_CNT, VENDOR_CNT; EAI blob table `authority_response_msg`. No Allocate, no Request Pattern.
3. **Create db** — schema_changes.sql + `database/ddl_declaration_lifecycle_build.sql`, then rebuild-from-database: 9 tables.
4. **Run impl-req** — 32 rules in 8 logic files: Rule.state, Rule.required (5, collected), Rule.constraint (8, 4 collected), Rule.formula (6, 1 with when_condition), Rule.sum, Rule.count (3), Rule.copy, RuleExtension.copy_row, keep_old_if_empty, events (clone, apply response, Kafka publishes). R4 by the stamping handler; R21 by a scheduled scan requesting the `timeout` action.
5. **Test data / testing** — the package's sample data (dev database); 51 Behave scenarios in 7 features, all pass (Kafka live, localhost:9092).

<details markdown>
<summary>Full diagnostic detail (DDL change list, rule plan, rejected alternatives, replay log)</summary>

### 🟢 Diagnostic Appendix

#### Pre-Coding Analysis
*(written before any code — both phases completed in order)*

**Phase 1 — Schema Impact Assessment**
Files read: `requirements.md` (all steps), `message_formats/*` (all files), `database/models.py`

| Step | Signal |
|---|---|
| §2 Save the Form (R1-R4) | Lock (a constraint per table); Keep if blank (keep_old_if_empty); R3 plain CRUD; R4 Stamping (all_classes_stamping.py) |
| §3 Totals (R5-R7) | Rule.formula, Rule.sum, Rule.count (columns exist in the legacy schema) |
| §4 Status (R8-R10) | States (Rule.state + transition rows); Rule.copy of the status description over the composite foreign key to MASTER_CODE; Audit (copy_row into CUST_DECL_ACTIVITY) |
| §5 Submit (R11-R17) | Required fields (Rule.required), Show all errors (collect=True), Existence check (Rule.count of importer / vendor parties: new columns), Constants (value_tolerance_pct), formula with when_condition (submit time), Integration publish |
| §6 Authority Response (R18) | EAI consume (2-message design: blob table); a message requests an action: Rule.state_allows |
| §7 Cancel (R19) | Rule.state action; Integration publish when it had been sent |
| §8 Copy and Timeout (R20-R21) | Clone (self foreign key CLONED_FROM_OID exists); timeout: a scheduled job (named by the requirement) requesting an action |

DDL change list:

| Table | Change | Reason |
|---|---|---|
| sys_config | CREATE TABLE (schema_changes.sql) | §9 constants: timeout_hours, value_tolerance_pct, default_user_id |
| sys_decl_status_transition | CREATE TABLE + 20 rows | R8 — Rule.state transitions |
| CUST_DECL | ADD COLUMN IMPORTER_CNT INTEGER | R11 — Rule.count (where PARTY_TYPE_CD = 'IM') |
| CUST_DECL | ADD COLUMN VENDOR_CNT INTEGER | R13 — Rule.count (where PARTY_TYPE_CD = 'VN') |
| authority_response_msg | CREATE TABLE | R18 — EAI blob table |

Relationships: all 6 from requirements.md section 1 were already foreign keys in the dev database; confirmed in models.py (DECL_O, CLONED_FROM_O, MASTER_CODE).

Patterns recognized *(from `logic_patterns.md`; only patterns the requirement did NOT name)*:

| Step | Phrase that matched | Pattern → construct | |
|---|---|---|---|
| R1 | "can be changed only in status DRFT, REJD or TMOT" | Lock → one constraint per table (are_attributes_changed) | 🟡 clear |
| R2 | "a blank entry port, agency or remarks keeps the stored value" | Keep if blank → RuleExtension.keep_old_if_empty | 🔴 users cannot clear these fields |
| R4 | "Every save stamps the user and time" | Stamping → all_classes_stamping.py, mapped to LAST_UPDT_USER_ID / LAST_UPDT_TMSTP | 🟡 clear |
| R8 | "moves only along these transitions" | States → Rule.state + sys_decl_status_transition, MASTER_CODE as state table | 🔴 action names invented (submit, cancel, ack, reject, hold, release, timeout) |
| R10 | "records an activity row: type, the status before and after, the user and the time" | Audit → RuleExtension.copy_row + initialize_target; who/when formulas on the activity table | 🔴 what counts as a "save" (below) |
| R11-R13 | "can move to SUBM only with ..." | Required fields → Rule.required (header, lines, parties) | 🟡 clear |
| R11, R13 | "at least one line and an importer party", "there must be a vendor party" | Existence check → Rule.count + constraint | 🟡 clear |
| R15 | "reports every failing check ... together" | Show all errors → collect=True | 🟡 clear |
| R14, R21 | "10%", "4 hours" | Constants → sys_config (package decision) | 🟡 clear |
| R18 | "A response that is not an allowed transition is kept" | States, message requests an action → Rule.state_allows | 🟡 clear |
| R20 | "Copying a declaration" | Clone → self FK + insert + copy_children | 🟡 clear |
| R21 | "no response ... 4 hours after" | Absence of an event: the write path is named by the requirement ("The scheduler checks every 15 minutes"), so built as a scheduled scan requesting the timeout action | 🟡 clear (write path stated) |
| keys | 32-char OIDs | Generated keys → key default in customize_models.py | 🟡 clear |

Why not rules *(one row per requirement built with no Rule.*: only services, functions or events)*:

| Requirement | What was built | Rule considered | Why it cannot express it |
|---|---|---|---|
| R3 Lines and parties are the grid | nothing: the API's insert, update and delete of the child rows ([simplified] in the requirement) | formula for LINE_NBR | the requirement simplifies the grid to CRUD; numbering is left to the client (🔴 below) |
| R4 Last updated | stamping handler (system/all_classes_stamping.py), mapped to the legacy columns | formula with when_condition | "every save" has no transition to fire on; a formula reading no column runs only at insert. The stamping handler is the project's cross-cutting form (logic_patterns.md, Stamping) |
| R21 Timeout | api/api_discovery/timeout_scan.py: a 15-minute timer + POST /timeout_scan, requesting the `timeout` action | state, constraint | no rule fires on time passing (Absence of an event); the scan only requests the action, Rule.state (the SUBM → TMOT row) and copy_row do the rest |

**Phase 2 — CE / Pattern Assessment**
Files read: `eai_subscribe.md`, `logic_bank_api.md`, `logic_bank_patterns.md`

| Step | Rule Plan |
|---|---|
| §2 Save the Form | 3 lock constraints (CUSTDECL, CUSTDECLLINE, CUSTDECLPARTY); keep_old_if_empty; stamping |
| §3 Totals | Rule.formula LINE_VALUE_AMT; Rule.sum LINE_TOTAL_AMT; Rule.count LINE_CNT |
| §4 Status | Rule.state STATUS_CD; Rule.copy STATUS_DESC; copy_row → CUSTDECLACTIVITY; formulas USER_ID, ACT_TMSTP |
| §5 Submit | 2 Rule.count; 5 Rule.required; 4 collected constraints; formula SUBMIT_TMSTP (when_condition); after_flush publish declare_out |
| §6 Authority Response | EAI 2-message design (9 artifacts); commit_row_event on AUTHRESPONSE with Rule.state_allows |
| §7 Cancel | after_flush publish cancel_out, when_condition from SUBM/ACKD/HELD to CANC |
| §8 Copy and Timeout | row_event clone (copy_children); timeout scan service |

Anti-patterns confirmed clear:
- [x] No parent flag where Rule.count on child table is correct
- [x] No `as_expression=lambda row: my_func(row)` — using `calling=my_func`
- [x] No `session.query()` inside formula or row_event (the clone reads the original by key: a pending row's relationship is not loaded)
- [x] EAI: 2-message design confirmed

**Implementation Plan** *(ordered steps written before any file was changed)*:

| Step | What was planned |
|---|---|
| 1 | schema_changes.sql + build DDL (transitions, counts, blob table), rebuild-from-database |
| 2 | customize_models.py: key defaults, status_action attribute, submit / cancel methods, SysConfig.user_id() |
| 3 | logic files, one per Feature, under logic/logic_discovery/declaration_lifecycle/ |
| 4 | Kafka: publish mappers declare_out / cancel_out; subscribe pipeline authority_response_in |
| 5 | timeout scan service; stamping mapped to LAST_UPDT_*; admin.yaml actions |

---

#### Execution Metrics

| Metric | Value |
|---|---|
| Started | 2026-12-15 20:41 (04:41 UTC) |
| Ended | 2026-12-15 20:55 |
| Active Time | not reliable: ai_usage.py read 12 min, 1 response, 283 output tokens (it did not see this subagent's session) |
| User Wait | 0 min |
| Phase Times | create 0.1 min; DDL + rebuild 0.3; implement reqs 5; Kafka verification 0.5; diagrams 0; tests 2; report 0 |
| Model | claude-opus-5-5 |
| AI Responses | not available (see Active Time) |
| Output Tokens | not available |
| Input Tokens | not available |
| Strategy Used | rules first: Rule.state for every status change (buttons, messages, the scan), Rule.required / collected constraints for submit, copy_row for the activity |
| CE Files Loaded | implement_requirements.md, logic_bank_api.md, logic_bank_patterns.md (sections 1-3c), logic_patterns.md, eai_subscribe.md (sections 57-836), testing.md (sections 1-620) |
| Schema Read First | Yes |
| Sample Data Read | Yes — message_formats/* and sample_data/* read before the mappers |
| Subagent Used | No — single pass |
| Self-Verification | Yes — server started, curl smoke tests (submit, failing submit, response, clone, lock, cancel, keep-if-blank), logs/als.log checked; database restored after the smoke test |
| Lightweight Checks Used | Yes |
| Gate Test Run Count | 2 |
| Gate Test Purpose | Final verification (run 1: one undefined step) |
| Error Correction Loops | 1 |
| Long-Run Diagnostics | None |

**Error Correction Loops**:

```
Loop 1:
  Symptom:   behave: 1 undefined step ("from "" to "DRFT"": parse does not match an empty string)
  Diagnosis: behave output
  Fix:       a step "from no status to ..."
  Time:      ~1 min
  Root cause type: model error (test wording)
```

---

### 🔴 Review Required
| Location | Issue | Action |
|---|---|---|
| `logic/logic_discovery/declaration_lifecycle/save_the_form.py:39` | R2 keep_old_if_empty: users can no longer clear entry port, agency or remarks, nor set the declared value to 0 on an update | confirm; it is the legacy behavior |
| `database/ddl_declaration_lifecycle_build.sql:5-20` | R8 action names are invented (submit, cancel, ack, reject, hold, release, timeout); from_state / to_state are text, not foreign keys to MASTER_CODE (its key is composite, with the list name) | confirm the names; add the list-name columns if the transition rows must be checked against MASTER_CODE |
| `logic/logic_discovery/declaration_lifecycle/declaration_status.py:55` | R8 message: "Cannot move declaration <shipment>: STATUS_CD cannot change from X to Y" or ": action A is not allowed in STATUS_CD X" — not exactly the legacy "Cannot move declaration from ... to ..." | confirm the wording is acceptable to clients |
| `logic/logic_discovery/declaration_lifecycle/declaration_status.py:65-66` | R10 "every save": an activity row is written for the declaration's own save (nest level 0) and for every status change; a save of only a line or a party (no declaration change) records none. Activity types SAVE, SUBMIT, RESPONSE, CANCEL, COPY, TIMEOUT, IGNORED are invented | confirm the types and whether child-only saves need a row |
| `logic/logic_discovery/declaration_lifecycle/save_the_form.py:31-36` | R1: deleting an exporter (EX) party from a locked declaration is not rejected (constraints do not run on delete; the IM and VN deletes change a count and are rejected by the declaration's lock) | add a party count, or accept |
| `logic/logic_discovery/declaration_lifecycle/submit.py:60` | R14 "differ ... by at most 10%": read as |declared - line total| <= 10% of the line total | confirm the base (line total, not declared value) |
| `logic/logic_discovery/declaration_lifecycle/save_the_form.py` | R3 line numbering ("numbered 1, 2, ... in order") is not derived: the client sends LINE_NBR | add a rule if the server must number lines |
| `logic/logic_discovery/declaration_lifecycle/declaration_status.py:72-73`, `security/` | No signed-in user (security off, messages, the scan): user is SysConfig.default_user_id ('SYSTEM'). Activity history is not append-only (any role with insert/update can edit it through the API) | decide who is recorded for messages; decide on history protection |

Not added (domain floor, not stated): quantity > 0, unit value > 0 on CUST_DECL_LINE. Say so if you want them.

---

### 🟡 FYI
- `database/customize_models.py` — 32-character upper-case hex key default on every OID primary key (legacy Oid.next() format); `_s_upsert = False`
- `database/customize_models.py` — `status_action` exposed as a writable API attribute, and POST /api/CUSTDECL/<id>/submit and /cancel methods
- `logic/logic_discovery/system/all_classes_stamping.py:68` — stamping turned on, mapped to LAST_UPDT_TMSTP / LAST_UPDT_USER_ID on insert and update (R4)
- `logic/logic_discovery/declaration_lifecycle/declaration_status.py:61` — R9 Rule.copy over the composite foreign key (STATUS_LIST_NM, STATUS_CD) → MASTER_CODE; an unknown code is LogicBank's Missing Parent
- `logic/logic_discovery/declaration_lifecycle/submit.py:42-43` — IMPORTER_CNT / VENDOR_CNT added (existence checks)
- `logic/logic_discovery/declaration_lifecycle/submit.py:46-57` — R11-R13 child checks are Rule.required on the line / party, gated on the declaration's state with when= (each message names the field)
- `logic/logic_discovery/declaration_lifecycle/submit.py:64` — R16 formula with when_condition: re-stamped on every resubmit
- `logic/logic_discovery/declaration_lifecycle/submit.py:67`, `cancel.py:22` — publish topics `declare_out` and `cancel_out`, shaped by kafka_publish_discovery/declare_out.py, cancel_out.py
- `logic/logic_discovery/declaration_lifecycle/authority_response.py:25-45` — R18 response code → action (ACK ack, REJ reject, HLD hold, REL release); RELEASE_DT set by the event from the response time (a message value, not a derivation); unknown codes are recorded IGNORED
- `integration/kafka/kafka_subscribe_discovery/authority_response_in.py` — topic `authority_response_in`, 2-message design (blob `authority_response_msg`); all 9 artifacts present
- `logic/logic_discovery/declaration_lifecycle/copy_and_timeout.py:25-35` — R20 header fields copied only where the request left them empty; status DRFT from Rule.state's initial row
- `api/api_discovery/timeout_scan.py` — R21 timer every 15 minutes (first tick 15 minutes after start; APILOGICPROJECT_TIMEOUT_SCAN=false turns it off) and POST /timeout_scan

</details>
