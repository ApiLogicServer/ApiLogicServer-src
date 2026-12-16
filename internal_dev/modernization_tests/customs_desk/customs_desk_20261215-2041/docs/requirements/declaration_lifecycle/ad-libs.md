## Ad-Libs Report
**9 items need your review. 12 FYIs — standard patterns, no action needed.**

Built by Claude Code (claude-opus-5-5), 2026-12-15, from the package `customs_desk_modernization/declaration_lifecycle`.

---

## Walkthrough

1. **Basic data model** — the 6 legacy tables (CUST_DECL and its lines, parties, activity, authority responses; MASTER_CODE), with the package's 6 foreign keys already real (build_dev_db.py), and sys_config (schema_changes.sql).
2. **Derived/predicted schema additions** — constants: none new (timeout_hours, value_tolerance_pct came with the package); states: sys_decl_status_state + sys_decl_status_transition (20 rows); 7 Rule.count columns on CUST_DECL; EAI blob table authority_response_msg; no allocate, no Request Pattern.
3. **Create db** — `build_ddl.sql` + rebuild-from-database, once: 10 tables.
4. **Run impl-req** — 7 logic files in `logic/logic_discovery/declaration_lifecycle/`: Rule.state, Rule.required, 8 Rule.count, 1 sum, 2 formula, 1 copy, 11 constraints (collect), keep_old_if_empty, 3 publish/bridge after-flush events, 3 events (activity, response, copy); stamping in system/all_classes_stamping.py; keys and actions in database/customize_models.py; a timeout scan service.
5. **Test data / testing** — the package's sample data (3 declarations); every path checked by hand through the API (submit pass and fail, lock, direct status change, response applied and ignored, copy, keep-blank, cancel), then the DB restored; Behave tests: next script step.

<details markdown>
<summary>Full diagnostic detail (DDL change list, rule plan, rejected alternatives, replay log)</summary>

### 🟢 Diagnostic Appendix

#### Pre-Coding Analysis
*(written before any code — both phases completed in order)*

**Phase 1 — Schema Impact Assessment**
Files read: `requirements.md` (all steps), `message_formats/*` (all files), `database/models.py`

| Step | Signal |
|---|---|
| §2 Save the Form (R1-R4) | Lock (R1), Keep if blank (R2), plain CRUD (R3), Stamping (R4); no schema change |
| §3 Declaration Totals (R5-R7) | Rule.formula + Rule.sum + Rule.count; columns exist in the legacy schema |
| §4 Declaration Status (R8-R10) | States → Rule.state: sys_decl_status_state / sys_decl_status_transition tables; Rule.copy from MASTER_CODE (FK exists); activity rows (event insert) |
| §5 Submit (R11-R17) | Required fields + Existence checks → Rule.count columns on CUST_DECL; Show all errors (collect); Kafka publish (declare_out.json) |
| §6 Authority Response (R18) | EAI consume (authority_response_in.json) → blob table authority_response_msg |
| §7 Cancel (R19) | Rule.state action + Kafka publish (cancel_out.json) |
| §8 Copy and Timeout (R20-R21) | Clone (CLONED_FROM_OID FK exists, copy_children); Timeout = a transition with a condition, requested by a scan |

DDL change list *(one row per change — covers ALL steps, run once before any coding; file: `build_ddl.sql`)*:

| Table | Change | Reason |
|---|---|---|
| sys_decl_status_state | CREATE TABLE, seeded from MASTER_CODE DECL_STATUS | R8 — Rule.state states |
| sys_decl_status_transition | CREATE TABLE, 20 rows (R8's table, one action per arrow) | R8 — Rule.state transitions |
| CUST_DECL | ADD PARTY_CNT | R1 — lock sees party deletes (Rule.count) |
| CUST_DECL | ADD IMPORTER_CNT, VENDOR_CNT | R11, R13 — Rule.count where= |
| CUST_DECL | ADD IMPORTER_ADDR_MISSING_CNT, IMPORTER_EMAIL_MISSING_CNT | R11, R12 — Rule.count where= |
| CUST_DECL | ADD LINE_NO_ORIGIN_CNT, LINE_NO_HS_CNT | R12, R13 — Rule.count where= |
| authority_response_msg | CREATE TABLE (payload, received_at, is_processed, error_text) | R18 — EAI blob table |

The 6 relationships of requirements.md section 1 were already real foreign keys (build_dev_db.py); `models.py` has every
relationship the rules use. sys_config's timeout_hours and value_tolerance_pct came from schema_changes.sql.

Patterns recognized *(from `logic_patterns.md`; only patterns the requirement did NOT name)*:

| Step | Phrase that matched | Pattern → construct | |
|---|---|---|---|
| R8 Allowed transitions | "moves only along these transitions" | States → Rule.state + sys_decl_status_state / sys_decl_status_transition | 🟡 clear |
| R1 Editable only while with the broker | "can be changed only in status DRFT, REJD or TMOT" | Lock → one constraint per table (are_attributes_changed) | 🟡 clear |
| R2 A blank field keeps the stored value | "a blank entry port ... keeps the stored value" | Keep if blank → RuleExtension.keep_old_if_empty | 🔴 users cannot clear these fields |
| R4 Last updated | "Every save stamps the user and time" | Stamping → all_classes_stamping.py (LAST_UPDT_USER_ID, LAST_UPDT_TMSTP) | 🟡 clear |
| R11-R13 Required to submit | "can move to SUBM only with an entry port, a declared value ..." | Required fields → Rule.required; Existence check → Rule.count + constraint | 🟡 clear |
| R15 All problems at once | "reports every failing check ... together" | Show all errors → collect=True | 🟡 clear |
| R14, R21 constants | "at most 10%", "4 hours" | Constants → sys_config value_tolerance_pct, timeout_hours (SysConfig.current()) | 🟡 clear (package decision) |
| R17, R19 Send | "the declaration is sent to the authority" | Integration → after_flush_row_event + publish mapper | 🟡 clear |
| R20 Copy | "Copying a declaration makes a new DRFT declaration" | Clone → CLONED_FROM_OID + copy_children | 🟡 clear |
| R21 Timeout | "with no response 4 hours after its submit time" | Absence of an event: the write path is named (the 15-minute scan), so it is built: a scan requests the `timeout` action, and the transition's condition `overdue` enforces the 4 hours | 🔴 judgment call: alternative (a scan that sets the state directly) rejected |
| keys | every `*_OID` is 32 hex characters made by `Oid.next()` | Generated keys → key default in customize_models.py | 🟡 clear |

Why not rules *(one row per requirement built with no Rule.*: only services, functions or events)*:

| Requirement | What was built | Rule considered | Why it cannot express it |
|---|---|---|---|
| R3 Lines and parties are the grid | nothing: ordinary API inserts, updates and deletes of the child rows (locked by R1's constraints) | formula (LINE_NBR) | the requirement says [simplified] the grid is plain CRUD; numbering lines 1, 2, ... in order is left to the client (🔴 below) |
| R4 Last updated | stamping in `logic/logic_discovery/system/all_classes_stamping.py` (an all-classes early event) | formula | the Stamping pattern: one place for every table, never a per-use-case rule; a formula with no inputs would not fire on every update |
| R10 Activity | commit_row_event `record_activity` inserting CUST_DECL_ACTIVITY | copy_row | the row is an insert of another table with old and new status, who and when (Recipe B), not a copy of the declaration |
| R18 Response | row_event `apply_response` (requests the action on the declaration; or an "ignored" activity) + the EAI subscribe pipeline | state, constraint | the status change itself IS Rule.state; the event only turns a stored message into a request for an action, and a disallowed response must be kept, not rejected (a constraint would roll it back) |
| R20 Copy | row_event `copy_declaration` (header fields + copy_children) | copy | the Clone pattern: inserting the copied lines and parties is an insert, which no derivation does |
| R21 Timeout | the transition SUBM-timeout->TMOT [overdue] IS a rule (Rule.state); the scan `api/api_discovery/declaration_timeout_scan.py` requests it | state | no rule fires on a response that never arrives: something must look for overdue declarations (the requirement names the 15-minute scheduler) |

**Phase 2 — CE / Pattern Assessment**
Files read: `eai_subscribe.md`, `logic_bank_api.md`, `logic_bank_patterns.md`

| Step | Rule Plan |
|---|---|
| R1 | Rule.constraint ×3 (CUST_DECL lock incl. counts; LINE and PARTY locks gated on the child's own change) |
| R2 | RuleExtension.keep_old_if_empty(CUST_DECL: ENTRY_PORT_CD, AGENCY_CD, REMARKS_TXT; zero_is_empty DECLARED_VALUE_AMT) |
| R3 | none (API CRUD) — Why not rules |
| R4 | stamping (all_classes_stamping.py) |
| R5-R7 | Rule.formula LINE_VALUE_AMT, Rule.sum LINE_TOTAL_AMT, Rule.count LINE_CNT |
| R8 | Rule.state(STATUS_CD, action status_action, SysDeclStatusTransition, conditions overdue) |
| R9 | Rule.copy STATUS_DESC from MASTER_CODE.CODE_DESC (unknown code: built-in Missing Parent) |
| R10 | commit_row_event on CUST_DECL inserting CUST_DECL_ACTIVITY |
| R11-R15 | Rule.required (port, value) + Rule.count ×6 + Rule.constraint(when_condition=submitted, collect=True) ×7 |
| R16 | Rule.formula SUBMIT_TMSTP when_condition submitted |
| R17 | after_flush_row_event send_row_to_kafka, mapper declaration_declare |
| R18 | 2-message EAI (9 artifacts); row_event on AUTH_RESPONSE requests the action (or records "ignored") |
| R19 | uses Rule.state (cancel); after_flush_row_event, mapper declaration_cancel |
| R20 | row_event on CUST_DECL insert with CLONED_FROM_OID: header fields + copy_children |
| R21 | Rule.state transition SUBM-timeout->TMOT [overdue]; scan endpoint requests it |

Anti-patterns confirmed clear:
- [x] No parent flag where Rule.count on child table is correct
- [x] No `as_expression=lambda row: my_func(row)` — using `calling=my_func`
- [x] No `session.query()` inside formula or row_event (one exception: the response event reads the transitions, see 🔴)
- [x] EAI: named dict return from mapper confirmed, 2-message design confirmed


**Implementation Plan** *(ordered steps written before any file was changed)*:

| Step | What was planned |
|---|---|
| 1 | build_ddl.sql + rebuild-from-database (states, transitions, counts, blob table); initialize the counts of existing rows |
| 2 | customize_models.py: 32-hex key default (Oid format); status_action as an API attribute; submit / cancel methods |
| 3 | stamping (R4) in all_classes_stamping.py |
| 4 | logic files per Feature: save_the_form, declaration_totals, declaration_status, submit, authority_response, cancel, copy_and_timeout |
| 5 | publish mappers (declaration_declare, declaration_cancel); EAI artifacts for authority_response; timeout scan service |
| 6 | admin.yaml: Submit / Cancel buttons, payload textarea, transition labels |

---

#### Execution Metrics

| Metric | Value |
|---|---|
| Started | 2026-12-15 17:21 (local; 01:21:47 UTC) |
| Ended | 2026-12-15 17:31 |
| Active Time | 9 min (ai_usage.py) |
| User Wait | 0 min (questions and turn ends; wall time 9 min) |
| Phase Times | assessment and reading ~4 min, DDL + rebuild <1, logic and EAI ~3, verification ~2 |
| Model | claude-opus-5-5 |
| AI Responses | not available (ai_usage.py: no usage entries for this session's window) |
| Output Tokens | not available |
| Input Tokens | not available |
| Strategy Used | rules first: Rule.state for every status change (actions from buttons, messages and the scan); counts + collected constraints for the submit checks; events only for inserts of other rows and messages |
| CE Files Loaded | implement_requirements.md, logic_bank_api.md, logic_patterns.md, logic_bank_patterns.md (sections 3b, 3c), eai_subscribe.md; samples/data_modeling/demo_form_validation logic (named by logic_bank_api.md) |
| Schema Read First | Yes — models.py read before any logic or mapper |
| Sample Data Read | Yes — message_formats/* read before the mappers |
| Subagent Used | No — single pass |
| Self-Verification | Yes — server started, each path exercised through the API and the debug endpoint, logs checked |
| Lightweight Checks Used | Yes — curl/requests + logs/als.log |
| Gate Test Run Count | 1 (tests are the next script step) |
| Gate Test Purpose | Final verification |
| Error Correction Loops | None |
| Long-Run Diagnostics | None |

**Error Correction Loops**: None — implementation passed on first run (one probe script truncated a response: a test-tool slip, not a build loop).

---

### 🔴 Review Required
| Location | Issue | Action |
|---|---|---|
| `logic/logic_discovery/declaration_lifecycle/save_the_form.py:42` | R2 keep_old_if_empty: a user can no longer clear the entry port, agency or remarks, nor set the declared value to 0 | Confirm this matches the legacy form's behavior for every client (API clients included) |
| `logic/logic_discovery/declaration_lifecycle/save_the_form.py` (R3) | Line numbering (1, 2, ... in order) is not derived: the client sends LINE_NBR, and a deleted line leaves a gap | Say if the server must renumber; it would be an event on line insert / delete |
| `logic/logic_discovery/declaration_lifecycle/submit.py:69-71` | R14 "differ ... by at most 10%": read as 10% OF THE LINE TOTAL (abs(declared - total) <= total x value_tolerance_pct / 100) | Confirm the base (line total vs declared value) |
| `logic/logic_discovery/declaration_lifecycle/submit.py:77`, `cancel.py:22` | Topic names declaration_declare and declaration_cancel are mine (the legacy JMS queue names were not in the package) | Rename to the authority's topics |
| `logic/logic_discovery/declaration_lifecycle/declaration_status.py:41-44` | R21 built as a transition with a condition (overdue: SUBMIT_TMSTP older than SysConfig.timeout_hours), requested by the scan; a manual 'timeout' before 4 hours is rejected | Confirm; the scan endpoint `POST /declaration_timeout_scan` needs a scheduler (cron, every 15 min) |
| `logic/logic_discovery/declaration_lifecycle/authority_response.py:25-50` | R18: the response event reads the transitions table to decide "allowed" before requesting the action (so a disallowed response is kept, not rolled back); RELEASE_DT is set in the same event, not by a formula | Confirm "kept and ignored" for an unknown response code too (it is) |
| `database/models.py` (CUST_DECL.STATUS_CD) | The state column keeps its legacy foreign key to MASTER_CODE (with STATUS_LIST_NM) and has no second foreign key to sys_decl_status_state; the transitions reference sys_decl_status_state, seeded from MASTER_CODE DECL_STATUS | Keep the two lists in step (a new status is a MASTER_CODE row AND a sys_decl_status_state row) |
| `logic/logic_discovery/declaration_lifecycle/copy_and_timeout.py:22-30` | R20 "for a new shipment number": the client supplies SHIPMENT_NBR; uniqueness of shipment numbers is not enforced (not stated) | Say if SHIPMENT_NBR must be unique |
| `logic/logic_discovery/declaration_lifecycle/declaration_status.py:49-66` | R10 activity type codes (SAVE, SUBMIT, RESPONSE, CANCEL, COPY, TIMEOUT) and ACT_DESC text are mine; a child-only save (a line) records a SAVE on its declaration | Map to the legacy codes if reports read them |

Not added (domain-floor constraints, not stated): QTY > 0, UNIT_VALUE_AMT > 0. Say if you want them.
AGENCY_CD: left without a foreign key, as the package proposed (🔴 decision in requirements.md section 9).

---

### 🟡 FYI
- `logic/logic_discovery/declaration_lifecycle/declaration_status.py:41` — Rule.state on STATUS_CD; the 20 transition rows are R8's table, one action per arrow (submit, cancel, acknowledge, reject, hold, release, timeout); direct status changes are rejected
- `database/customize_models.py` — status_action exposed as a writable API attribute (PATCH) and POST /api/CUSTDECL/<id>/submit and /cancel; Submit / Cancel buttons in ui/admin/admin.yaml
- `database/customize_models.py` — every 32-character string key defaults to 32 upper-case hex characters (legacy Oid.next() format); _s_upsert False
- `logic/logic_discovery/declaration_lifecycle/declaration_status.py:46` — R9 Rule.copy STATUS_DESC from MASTER_CODE; an unknown code is the built-in Missing Parent check (no constraint written)
- `logic/logic_discovery/declaration_lifecycle/save_the_form.py:31-39` — R1 lock: one constraint per table; the header's lock also watches LINE_CNT, LINE_TOTAL_AMT and PARTY_CNT so child deletes are rejected too
- `logic/logic_discovery/declaration_lifecycle/submit.py:43-48` — six Rule.count columns feed the submit checks (no queries); existing rows initialized by build_ddl.sql
- `logic/logic_discovery/declaration_lifecycle/submit.py:51-71` — R15: Rule.required (collect by default) and collect=True on every submit constraint; verified: 3 failures reported together
- `logic/logic_discovery/declaration_lifecycle/submit.py:74` — R16 SUBMIT_TMSTP: a formula with when_condition (entering SUBM)
- `logic/logic_discovery/system/all_classes_stamping.py` — R4 stamping of LAST_UPDT_USER_ID / LAST_UPDT_TMSTP on every insert and update; user = signed-in user, else SysConfig.default_user_id
- `integration/kafka/kafka_publish_discovery/declaration_declare.py`, `declaration_cancel.py` — publish mappers by example (declare_out.json, cancel_out.json)
- `integration/kafka/kafka_subscribe_discovery/authority_response.py` — 2-message EAI pipeline, 9 artifacts (blob table, handlers, bridge, mapper, sample, debug endpoint, admin entry, reset script, test publisher)
- `logic/logic_discovery/declaration_lifecycle/save_the_form.py` — process folder `declaration_lifecycle/` (the package's process), one file per Feature

</details>
