---
version: 1.1 (Jan 1 2027) - Seed rows (shipped order with no totals; seed that leaves balances 0); ad-libs header counts; SysConfig.current() replaces FK + Rule.copy; Kafka publish example; domain_automations retired
---

# Subsystem Creation - Architectural Principles

## When to Use This Guide

Read this when creating **multiple related tables with business logic** - for example:
- Complete subsystems (customs, billing, inventory, HR)
- Complex domains (tariff calculations, order processing, financial transactions)
- Systems involving multiple entities and calculations

**Not for**: Adding single columns or simple CRUD tables without logic.

---

## Governing Principle: Prompt Spec = Floor, Not Ceiling

**Mandatory Step 0: Plan Before Coding (Create a Todo List)**
Before generating any database schema or DDL, you MUST create a structured plan (use `manage_todo_list` if available, or write out a checklist). Your plan must explicitly inventory:
1. Which lookup tables are missing but implied by the domain?
2. Which derived columns (sums, formulas) need to be added to support downstream LogicBank rules?
If you skip this planning step, you will be forced into procedural workarounds later.
3. Which **logic patterns** does each requirement describe, named or not (states, audit, stamping, types, disbursal,
   constants...)? Read `docs/context/logic_patterns.md` (and any `logic_patterns_*.md`); each pattern's schema goes on
   the DDL list.

**This is the most important principle in this guide.**

When a prompt provides an explicit column list, table spec, or FK wiring — interpret it as the **minimum anchor**: the fields the author needed to specify to ensure correct structure. It is **not a complete design**.

The prompt author is a domain expert. They wrote only what they needed to control. They omitted fields they consider "obvious" — standard rate/amount/date columns for the domain, validation constraints, audit fields. Treat omissions as **"expected by a domain expert"**, not as **"not required"**.

**Always apply domain knowledge to flesh out beyond the spec:**
- Add domain-standard fields the spec didn't mention (e.g., `base_duty_rate` on a tariff HS code table, `effective_date` on a rate table)
- Domain-floor constraints (`quantity > 0`, `unit_price`/`unit_value > 0` on a line item): do NOT add them silently (rule 8: never ad-lib business logic). List each one under 🔴 Review Required in ad-libs.md as "not added: the spec does not state it; say so if you want it"
- Add `Rule.sum` for every numeric child column that rolls up to a header — always
- Add audit/traceability columns where domain convention expects them

**The failure mode to avoid:** receiving `HSCodeRate (hs_code PK, surtax_rate)` and implementing exactly two columns, stopping there. A CBSA tariff code table without `base_duty_rate` is incomplete by domain standards — the spec listed what it needed to anchor, not everything the table needs.

> *Explicit specs buy structural correctness (FK wiring, table names). Domain knowledge buys completeness (fields, constraints, rules). Both must be active simultaneously.*

---

## The reference parts (read by part, not whole)

Parts 1-5 are in `implement_requirements_reference.md`. Read a part when the build reaches its step, not before:

| Part | Read it at | Covers |
|---|---|---|
| **Part 1: Data Model Principles** | *Data model*, *Add the derived columns* | lookups and classification tables, combined rates, SysConfig, a foreign key for every rule path, Decimal |
| **Part 2: Business Logic Architecture** | *Write the rules* | working values as columns + formulas, not helpers or row_events; when events are right (audit, Kafka) |
| **Part 3: Complex Inserts** | a Request Pattern or custom API | Request Pattern vs custom API |
| **Part 4: Common Mistakes from Customs Example** | the closing checks | wrong/right pairs |
| **Part 5: Seed Data** | *Load sample data* | the seed script, running it through the rules, the failure table |

## Part 6: Domain Automation Log (retired)

### `docs/domain_automations/` (retired, Jan 2027)

Do not write one. What it recorded (what was automated, when, with which rules and tables) is now in the project's own
records: `docs/requirements/project_creation_report.md` (the build, step by step), `docs/requirements/<name>/`
(requirements, ad-libs) and the Requirements Traceability Report. An older project may still have the folder: leave it.

---

## Quick Reference

**When creating subsystems with multiple tables and business logic:**

0. **Spec = Floor, Not Ceiling:**
   - Prompt column lists are the *minimum anchor* — flesh out with domain-standard fields
   - Domain-floor constraints (`quantity > 0`, `unit_price`/`unit_value > 0`): not added silently; listed as 🔴 in ad-libs.md (see rule 8)
   - Always add `Rule.sum` for every numeric child column that rolls up to a header
   - Domain expert omissions = "obvious to them" — not "excluded"

1. **Data Models:**
   - `autoincrement=True` on all primary keys
   - Create columns for derived values
   - Singular capitalized class names
   - **Lookup tables for rates, schedules, classifications** — seed with known values; transactional rows reference via FK
   - **`sys_config` for system constants** (rates, thresholds, dates) — read with `SysConfig.current()`, no FK to it; never hardcode as Python constants
   - Lookup references: FK integers (`hs_code_id FK → HsCodeSchedule.id`), not string codes or boolean flags
   - Monetary amounts: `Numeric(15, 2)` — never `Float` (binary drift in financial calculations)
   - Rates as fractions: `Numeric(8, 6)`; rates as percentages: `Numeric(7, 4)`

2. **Business Logic:**
   - Working values = model columns + `Rule.formula` — never helper functions called from rule expressions
   - Try HARD to use formulas first
   - Events only for: audit, integration, lookups that set values
   - Calculations in formulas, not events (even complex conditionals)

3. **Complex Inserts:**
   - Direct domain insert — LogicBank rules derive everything
   - NOT `Sys*` wrapper tables (Request Pattern = integration side-effects only). A `sys_task_<process>` task table is
     different: it is the work item of an approval or review (the Task pattern, tasks_and_timers.md), created by a rule
     when its subject reaches a state, not a wrapper around the insert
   - NOT custom API services with embedded logic

4. **Seed Data + Admin App:**
   - Use `alp_init.py` with path fix — Flask + LogicBank active → correct computed values
   - Never shell heredocs — write a `.py` file with `create_file`, then run it
   - `APILOGICPROJECT_NO_FLASK=1` = LogicBank suppressed = zero computed fields
   - After seeding, open Admin App at `http://localhost:5656/` — this IS the runnable UI

5. **Ask for detailed guidance:**
   - "Should I read subsystem creation guidelines?"
   - When uncertain, consult before implementing

6. **Domain Automation Log:** retired (Part 6): the creation report and docs/requirements/<name>/ record it.

7. **Executable Requirements Ad-Lib Report:**
   - If running an 'implement reqs' workflow, you MUST create the `docs/requirements/<name>/ad-libs.md` report and Diagnostic Appendix. Do NOT skip this.

   **⛔ PLANNING GATE — two mandatory phases before writing a single line of code:**

   This is the discipline that separates correct implementations from broken ones.
   Gemini skips this and discovers missing columns mid-implementation, causing error loops.
   Claude does this naturally — read everything, assess globally, then code with full knowledge.

   ---

   **Phase 1 — Schema Impact Assessment**

   Files read in this phase (in order):
   ```
   1. docs/requirements/<name>/requirements.md        — ALL steps, completely
   2. docs/requirements/<name>/message_formats/*      — every sample file
   3. database/models.py                              — current columns on every affected table
   ```

   Assess across ALL steps simultaneously — do not assess one step at a time:
   - EAI / Kafka consume present (any step)? → blob table needed
   - Rule.sum or Rule.count needed (any step)? → derived columns needed on parent table
   - row_event side-effects (matching, enrichment)? → note pattern, no schema change
   - Request Pattern (a value chosen by AI, or an email / Kafka message / external call whose result the rules use)?
     → a `Sys*Req` table is needed: input columns, result columns, audit columns `request TEXT` and `created_on TEXT`,
     parent FKs nullable (see `.github/copilot-instructions.md`, System Creation Services step 4c). Put it on the DDL
     change list now; create it with SQL DDL + rebuild-from-database, never by editing models.py by hand.
   - Any requirement references a column not yet in models.py? → add it now
   - Per-day / per-month totals (an operations or flow dashboard)? → a totals table (`daily_flow`, PK `day` TEXT) plus
     `CreatedOn` and `CreatedOnDay` columns (FK to it) on each counted table, and stamping turned on — see
     `queries_dashboards.md`, "Per-period totals". Add them to the DDL list now.
   - "Record each request, with its outcome" on a custom API? → an `<Api>Request` table (project CE, B2B API section,
     "Opt-in: record each request"). Not without that clause.
   - Does the requirement describe something already represented by an existing
     table (e.g. "past due letters" → `SysEmail`, "current rates" → `SysConfig`)?
     → reuse that table (add a column to it if needed, e.g. `SysEmail.resolved`)
     instead of inventing a new standalone column. Scan `models.py` for existing
     `Sys*`/infrastructure tables before designing new ones.

   **🚨 Per-clause FK inventory — a multi-condition Scenario hides one lookup per clause:**
   A Gherkin `Scenario` with several `Given`/`And` lines is not one signal to check once —
   it is N separate signals, one per line. Walk every `Given`/`And` clause individually and
   ask "does this clause name a lookup entity?" — do not stop after the first or
   most-obviously-phrased lookup clause and assume the rest are plain conditions.

   Lookup-entity phrasing is not limited to "lookup using..." — these all name the same
   pattern (a transactional row classified by membership in some reference table):
   - "...using first ten digits of the harmonized tariff number" (explicit "lookup")
   - "...released at a CBSA-**designated** customs office" (adjective + named entity = lookup, no FK column exists yet)
   - "...by an **authorized** CLVS courier" (adjective + role = may be a lookup OR a fixed code list — check if a table already models it)

   For each clause that names a lookup entity, confirm there is (or add) an integer FK column
   on the transactional table pointing at that lookup's table — same check as the FK inventory
   table below, just applied per-clause instead of once per requirement.

   **If the database already exists** (rebuild-from-existing-db, not System Creation Services
   from scratch), also check whether the lookup table is already present and seeded —
   `grep` `models.py` and the live schema for a plausible table name before concluding "needs
   new schema." A lookup table can be fully populated with real data and still have **zero**
   transactional tables pointing an FK at it — its presence is not evidence the FK was wired.

   **Real failure case:** A 5-condition CLVS eligibility Scenario had Check 4 ("lookup using
   first ten digits...") correctly given an FK (`controlled_regulated_goods_id`), while Check 5
   ("released at a CBSA-designated customs office") was implemented as a comment-only
   placeholder — even though the `customs_office` lookup table existed in the database with
   104 seeded rows, and `clvs_release` was the exact flag the clause needed. The FK inventory
   ran once, against the most obviously-phrased clause, and never revisited the others.

   **🚨 Catching the clause is not the same as wiring it correctly — the FK is still the
   default, even when a snapshot value is what the rule actually needs.** A second
   implementation of the same Check 5 clause *did* catch the lookup (per-clause scan
   worked), but then added a denormalized snapshot column (`Shipment.clvs_release`,
   populated via `early_row_event` querying `CustomsOffice` and copying the flag) instead
   of the integer FK (`customs_office_id`) — reasoning that the eligibility flag shouldn't
   retroactively change if the office's CLVS status changes later. That snapshot-vs-live
   reasoning is legitimate (see the Rule.copy-vs-Rule.formula guidance in
   `logic_bank_api.md`), but it answers the wrong question: snapshot-vs-live is about how
   the *value* propagates, not about whether the *FK* exists. Skipping the FK gives up the
   navigable relationship to `CustomsOffice` (which office was this? — no longer
   answerable from `Shipment` alone) for no benefit, since the FK and the snapshot column
   can coexist. **Add the FK regardless of which snapshot/live choice you make for the
   value.** If there is a genuine reason to skip the FK, that is an ad-lib — write it in
   `ad-libs.md` explicitly, do not just add the snapshot column silently.

   **Produce one complete DDL change list covering ALL steps.**
   Run DDL + `rebuild-from-database` ONCE before writing any logic or mapper files.
   ❌ NEVER discover a missing column while writing a logic file — that causes an error loop.

   **🚨 Traceability anchor for rule-less requirements:** a requirement implemented by a
   custom API, Kafka handler/mapper or security grants (no `logic/logic_discovery/` file) must
   carry its `Feature: <name>` line, verbatim from requirements.md, in the module docstring of
   the file that implements it — otherwise the Requirements Traceability Report shows it as
   "not implemented". Write it when you write the file; adding it later edits source after the
   test run and forces a re-run. Scanned globs and format: see STEP 6 in
   `.github/copilot-instructions.md` ("NON-LOGIC IMPLEMENTATION FILES").

   **🚨 MANDATORY CLOSING CHECK — "planned a derived column" is not the same as "derived it":**
   Every row in the DDL change list whose Reason names a rule type (e.g. "Rule.count where=
   clause", "Rule.formula output") is a promise that some code will assign that column —
   not just declare a rule that reads it. Before the report is complete (after coding, not
   during Phase 1 planning), go back through this same DDL change list and confirm, for each
   such row, that the logic file actually contains an assignment to that column
   (`row.<col> = ...` in an `early_row_event`/`row_event`, or a `Rule.formula`/`Rule.copy`
   whose `derive=` names it). A column that only ever appears on the *reading* side (inside
   a `Rule.count`/`Rule.sum` `where=`, or a `_reasons()`-style helper) and never on the
   *writing* side is a bug, not a finding to note — fix it before finishing, don't just log it.

   **Real failure case (customs_demo_clvs, Aug 2026):** the DDL change list correctly
   included `shipment_commodity | ADD is_prohibited | Step 3 — Rule.count where= clause` —
   the AI had already reasoned, correctly, that this column existed because a rule would
   read it. The Phase 2 anti-pattern checklist even explicitly named it, paired with its
   sibling column, as confirmed-correct: "`is_prohibited`/`controlled_regulated_goods_id`
   are child-table Rule.count sources, not a stale parent flag." Despite writing this down
   twice, the actual logic file only ever wrote `controlled_regulated_goods_id` (via a real
   HS-code lookup) — `is_prohibited` was never assigned anywhere, so the `Rule.count` reading
   it was permanently stuck at 0. The gap was 3 missing lines in an early_row_event that
   otherwise correctly set the sibling column right next to it. This is not a case of the AI
   not knowing a derivation was needed — its own planning notes proved it knew. It planned
   correctly and then didn't close the loop on its own plan. This closing check exists
   because the DDL change list already contains everything needed to catch this — it's a
   verification against the AI's own prior reasoning, not new analysis.

   ---

   **Phase 2 — CE / Pattern Assessment**

   Files read in this phase (in order):
   ```
   1. docs/context/eai_subscribe.md                 — if EAI detected in Phase 1
   2. docs/context/logic_bank_api.md                — rule type selection
   3. docs/context/logic_bank_patterns.md           — anti-patterns, calling= wiring
   ```

   For each requirement step, identify:
   - Rule types needed: sum / count / formula / row_event / after_flush_row_event
   - Which CE anti-patterns apply (parent flag vs child count, as_expression vs calling=, etc.)
   - EAI: confirm 2-message design, all 8 artifacts, named dict return from mapper

   ---

   **Write the Pre-Coding Analysis to ad-libs.md NOW** (before any code).
   The format is in the Diagnostic Appendix section below — fill in Phase 1 and Phase 2 findings.

   **⚠️ EXACT OUTPUT FORMAT — do not invent your own structure.**
   Write `docs/requirements/<name>/ad-libs.md` using this template verbatim.
   Fill in the Pre-Coding Analysis BEFORE coding. Complete the rest at the end.
   Every section heading, every table column, every placeholder must appear exactly as shown.

   Severity tiers:
   - 🔴 **Review required** — AI guessed something the spec didn't cover. Dev MUST verify.
   - 🟡 **FYI** — standard pattern applied. Almost certainly correct; no action needed.
   - A term the spec uses but never defines, which you had to interpret (e.g. "unpaid" orders), is 🔴, even when
     one reading is the obvious convention. 🟡 is only for standard patterns that involved no interpretation.

   ---
   *(begin template — copy everything below this line into the file)*

   ## Ad-Libs Report
   **N items need your review. M FYIs — standard patterns, no action needed.**
   (N counts the 🔴 rows and M the 🟡 rows of the whole file, the Patterns recognized table included: the same
   counts the Requirements Traceability Report shows.)

   ---

   ## Walkthrough

   Five steps, one or two lines each — what actually happened, in order. This is the
   scannable summary; full diagnostic detail (DDL list, rule plan, rejected alternatives,
   replay log) is collapsed below, not repeated here.

   In the Build Steps names (project CE, "Build Steps: the Shared Vocabulary"):
   1. **Data model** — [tables inferred from the spec; constants → SysConfig; FK/lookup columns; allocate junction
      tables and Request Pattern columns (or "none")]
   2. **Add the derived columns** — [the columns the rules fill, or "none"; DDL + rebuild-from-database — table count]
   3. **Write the rules** — [rule types used: sum/count/formula/constraint/Allocate/events]
   4. **Load sample data** — [seed status, or "your database's data"]
   5. **Smoke-test the rules / Tests and traceability** — [checks run; Behave tests if created]

   <details markdown>
   <summary>Full diagnostic detail (DDL change list, rule plan, rejected alternatives, replay log)</summary>

   ### 🟢 Diagnostic Appendix

   #### Pre-Coding Analysis
   *(written before any code — both phases completed in order)*

   **Phase 1 — Schema Impact Assessment**
   Files read: `requirements.md` (all steps), `message_formats/*` (all files), `database/models.py`

   | Step | Signal |
   |---|---|
   | Step 1 — [title] | [EAI detected / Rule.sum needed / Rule.count needed / Rule.row_event / Request Pattern (Sys*Req table) / no schema change] |
   | Step 2 — [title] | [signal] |

   DDL change list *(one row per change — covers ALL steps, run once before any coding)*:

   | Table | Change | Reason |
   |---|---|---|
   | [table] | ADD COLUMN [col] [type] | Step N — [rule type] |
   | [table] | CREATE TABLE [name] | Step N — EAI blob table |
   | [sys_x_req] | CREATE TABLE [name] | Step N — Request Pattern audit table |

   *If no DDL needed: "None — all required columns already present in models.py"*

   Patterns recognized *(from `logic_patterns.md`; only patterns the requirement did NOT name)*:

   | Step | Phrase that matched | Pattern → construct | |
   |---|---|---|---|
   | Step N — [title] | "[the requirement's words]" | [States → Rule.state + sys_<col>_state / sys_<col>_transition tables] | 🟡 clear / 🔴 judgment call: [alternative rejected] |

   *If none: "None — every pattern used was named in the requirements"*

   Why not rules *(one row per requirement built with no Rule.*: only services, functions or events)*:

   | Requirement | What was built | Rule considered | Why it cannot express it |
   |---|---|---|---|
   | [R4 / IID-05 — title] | [`file.py:line` `function`, one per thing built, eg `order_events.py:42` `post_activity`] | [constraint / sum / formula / copy / state] | [eg an external call, a message, a schedule] |

   *"What was built" starts each item with its `file:line` (the def line), like the Review Required table: a reviewer
   must be able to click to the code. A function or event name alone is not enough, nor "request mapping in the API".*

   *"No relationship", "no column" or "the schema has no foreign keys" is not a reason: add it in Phase 1 and write the
   rule. Nor are these:*

   | Reason given | Why it is not one |
   |---|---|
   | "It settles later in the transaction" (counts change during row logic) | Ordering is the engine's job: a formula re-derives when what it reads changes. |
   | "It inserts rows" (an activity, a notice, a log entry) | Posting: the event inserts only its own values; formulas on the target table derive the rest (logic_bank_patterns.md PATTERN 3c). |
   | "Only on this action, not every writer" | `when_condition` on the action. |
   | "It builds a list of reasons or messages" | A formula per reason and one that joins them, if the row carries them; else a constraint per reason with `collect=True`. |
   | "The source is a chosen child, not a parent" | Derive the chosen row's key (a formula or early event), then `Rule.copy` from it. |
   | "It is request mapping, in the API" | True for copying a field to a column. Not for a decision a rule could make from the stored data: a row that exists only under a condition (logic_patterns.md, Conditional row), a column set from a count or another row. Those belong in `logic/`, where every caller gets them. What only the request knows stays in the service (eg marking a row deleted because the form no longer lists it); what follows from it is logic. |

   *If every requirement has a rule: "None".*

   *Under the table (when it has rows), write this note for the reader, as is:*

   > **To have the AI check these rows,** open a new conversation (a fresh look, not the one that built it) and ask:
   > "Check the Why not rules rows in `<this file>`. For each, read the code at its file:line and say whether rules
   > could do it, using the reasons that do not count in docs/context/implement_requirements.md. Change no code."
   > For one row: "Could R4 be built with rules? See `order_events.py:42`." For a modernization, ask the Manager
   > to "review the modernization of `<project>`": it checks these rows and more, and writes its findings here.

   **Phase 2 — CE / Pattern Assessment**
   Files read: `eai_subscribe.md` *(if EAI)*, `logic_bank_api.md`, `logic_bank_patterns.md`

   | Step | Rule Plan |
   |---|---|
   | Step 1 — [title] | [Rule.count(derive=X) + Rule.formula(derive=Y, derive=Z)] |
   | Step 2 — [title] | [2-message EAI — 8 artifacts confirmed] |

   Anti-patterns confirmed clear:
   - [ ] No parent flag where Rule.count on child table is correct
   - [ ] No `as_expression=lambda row: my_func(row)` — using `calling=my_func`
   - [ ] No `session.query()` inside formula or row_event
   - [ ] EAI: named dict return from mapper confirmed, 2-message design confirmed

   **Implementation Plan** *(ordered steps written before any file was changed)*:

   | Step | What was planned |
   |---|---|
   | 1 | [e.g. "Run DDL + rebuild-from-database — ShipmentXml blob table, prohibited_commodity_count"] |
   | 2 | [e.g. "Write IsdcMapper.py — read sample XML first to identify sections"] |
   | 3 | [e.g. "Write isdc.py — 2-message design, named dict unpack from mapper"] |
   | 4 | [e.g. "Write clvs_eligibility.py — Rule.count + two Rule.formula"] |
   | 5 | [e.g. "Write shipment_matching.py — Rule.row_event, lookup by duty_bill_to_acct_nbr"] |

   ---

   #### Execution Metrics

   | Metric | Value |
   |---|---|
   | Started | [local time, from the `date -u` recorded at STEP 1] |
   | Ended | [local time, at the hand-off] |
   | Active Time | [N min: wall time minus time waiting for the user — from ai_usage.py] |
   | User Wait | [N min (questions and turn ends; wall time N min) — from ai_usage.py] |
   | Phase Times | [assessment N min, DDL + rebuild N, logic N, verification N — from `date` at each phase; omit if not recorded] |
   | Model | [from ai_usage.py] |
   | AI Responses | [from ai_usage.py] |
   | Output Tokens | [from ai_usage.py] |
   | Input Tokens | [from ai_usage.py: N new + N from cache] |
   | Strategy Used | [Brief summary of architectural strategy] |
   | CE Files Loaded | [Exact list of docs/context/*.md files read] |
   | Schema Read First | [Yes — models.py read before any logic or mapper / No] |
   | Sample Data Read | [Yes — message_formats/* read before mapper / No] |
   | Subagent Used | [Yes — N tools, ~M min / No — single pass] |
   | Self-Verification | [Yes — server started, debug endpoint tested, logs checked / No] |
   | Lightweight Checks Used | [Yes — curl + logs/als.log per phase / No] |
   | Gate Test Run Count | [N — 1 = final verification only; >1 = used diagnostically] |
   | Gate Test Purpose | [Final verification / Diagnostic] |
   | Error Correction Loops | [N — "None" if zero] |
   | Long-Run Diagnostics | [Anomalies, token pressure, context drops — "None" if clean] |

   **Time and tokens are measured, never estimated.** The Started to Input Tokens rows are the output of
   `python <Manager>/system/ApiLogicServer-Internal-Dev/ai_usage.py --since <the STEP 1 start>` (it reads the AI tool's
   own session record: Claude Code transcripts). Paste its rows as printed. If it says "not available" (another
   assistant, or no Manager), write that, and give Wall Time from the two `date` values, saying it includes any time waiting for the user. An AI cannot see its own token
   counts: a number it estimates is invented.

   **Error Correction Loops** *(one block per loop; delete section if none)*:

   ```
   Loop 1:
     Symptom:   [what failed or was wrong]
     Diagnosis: [how root cause was found — e.g. "read logs/als.log"]
     Fix:       [what changed]
     Time:      [~N min]
     Root cause type: [CE gap / model hallucination / missing read (schema/sample/training)]
   ```
   *If no loops: "None — implementation passed on first run."*

   ---

   ### 🔴 Review Required
   | Location | Issue | Action |
   |---|---|---|
   | `logic/logic_discovery/[file.py]:NN` | [what was guessed or assumed] | [what dev must check or confirm] |

   **CRITICAL: every row MUST cite the exact file path and line number.**
   Entries without a file reference are not actionable and will be rejected.
   Examples of correct Location values:
   - `logic/logic_discovery/clvs_eligibility.py:42` — specific line
   - `logic/logic_discovery/shipment_matching.py:15-28` — line range
   - `database/models.py` — whole-file decision (no line needed)
   - `integration/row_dict_maps/IsdcMapper.py:88` — mapper decision

   *If none: "None — all decisions were specified or followed standard patterns."*

   ---

   ### 🟡 FYI
   - `logic/logic_discovery/[file.py]:NN` — [one-line description of standard decision made]

   **CRITICAL: every FYI MUST cite the exact file path.**
   Format: `` `path/to/file.py:NN` — description ``
   The file reference tells the developer exactly where to look if they want to verify.
   Examples:
   - `` `logic/logic_discovery/clvs_eligibility.py:12` — used Decimal('3300') for threshold comparison ``
   - `` `integration/row_dict_maps/IsdcMapper.py` — ShipmentCommodity composite PK workaround: inserted via parent.ShipmentCommodityList.append() to avoid UNIQUE constraint on (local_shipment_oid_nbr, sequence_nbr) ``

   </details>

   *(end template)*

   ---

   **Also mandatory — link this ad-libs.md from project_creation_report.md:**

   After writing `docs/requirements/<name>/ad-libs.md`, append one line to
   `docs/requirements/project_creation_report.md`'s `## Use Cases` section (create the
   section if this is somehow the first entry and it's missing):

   ```markdown
   - [<name>](<name>/ad-libs.md) — <one-line summary>, <ISO date>
   ```

   Example: `- [charge_distribution](charge_distribution/ad-libs.md) — cascade allocation, 2026-08-05`

   This keeps `project_creation_report.md` a live index of every use case implemented in
   the project, not just a snapshot from `create` time.


8. **Business Logic Patterns:**
   - NEVER ad-lib business logic or missing conditions that are not explicitly defined in the spec.
     (This is why a missing domain-floor constraint such as `quantity > 0` is asked about, not added: list it as 🔴.)
   - ONE EXCEPTION: a task table's guards (tasks_and_timers.md, section 1, "Guards: the closing check"), eg locked after
     Submit, not your own request. Build them even if the spec is silent, and log each as an ad-lib as that section says.
     They protect the process; they do not decide the business.
   - For derived flags or totals (like `clvs_eligible`), ALWAYS use declarative `Rule.formula` or `Rule.count` derivations instead of imperative `Rule.row_event` loops. `row_event` is for side effects (like sending an email or matching a record), NOT formulas.
