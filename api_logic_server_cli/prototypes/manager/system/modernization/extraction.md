---
title: Requirements Extraction from a Legacy System (modernization, stage 1)
version: 1.11 (Dec 24 2026) - Checks and reasons: say whether users see every problem at once, and list each reason of an
  availability on its own. Five form checks were extracted as plain constraints, so they were reported one at a time.
  1.10 (Dec 24 2026) - Two patterns: Deadline (a scheduled job that times rows out: `DeadlineTimer`) and Task (work
  waiting for a person or team). Scheduled jobs were read only as "absence of an event".
  1.9 (Dec 20 2026) - List outside writers: for a state column, list each writer's direct move; the build adds a
  transition row with no action for each and still uses Rule.state. A customs build skipped Rule.state because other
  processes set the state column directly.
  1.8 (Dec 14 2026) - Diagnostics: the extraction writes <process>/extraction_log.md (the extraction.md version
  it read, genai-logic version, assistant and model, start and end, each STEP done or skipped with its result, the STEP 8
  checks), and create_script.txt writes a build_log.md (each step's start, end and result). The package file names are
  fixed (the build and the Modernization Report read them). From a trial whose package used other names (tables.md,
  schema_additions.sql), had no relationships table and wrote "adds no foreign keys": extraction.md had not been
  followed, and nothing in the package showed it.
  1.7 (Dec 10 2026) - An action procedure's status moves become Rule.state with a transition table (LogicBank
  1.35.00): each action code's from, to and routing condition is a row (the pattern table, "Action procedure").
  1.6 (Dec 9 2026) - Relationships and derived columns are added by default, without asking: STEP 4b lists every
  relationship the code relies on (ORM mappings such as JPA first, then SQL joins, then code lookups), cited, and
  build_dev_db.py declares them as real foreign keys, so rebuild-from-database generates standard relationships (rules,
  API includes, Admin App and diagrams all read those). Only when the user says the schema is frozen do relationships go in
  customize_models.py and new derived values in a companion table. requirements.md's Data section carries a
  relationships table and says where each derived value is stored; STEP 8 checks every one is declared. From a trial on a
  legacy schema with no foreign keys: the extractor read the DDL literally and added none, nobody had said the schema was
  frozen, and the build declared relationships by improvisation and missed one. A parent natural key that the code
  treats as unique (a lookup that expects exactly one row) gets a unique constraint and a real foreign key, as a 🔴
  decision stating the implications (existing duplicates, other writers, scope of uniqueness).
  1.5 (Dec 8 2026) - Action procedures: a procedure per user action (or an ordered rule program, however
  rule-like) that ends in a status is a state machine written as steps. Extract what each step is (transition,
  transition check, derivation, availability, event, integration, genuinely procedural), not the order; new pattern
  row, decomposition table, a "Where logic hides" row, and a STEP 4 check. From a customs declaration service extracted as
  "ordered transaction workflow", which built as a 427-line procedure with no declarative rules.
  requirements.md carries a provenance line, "**Extracted with:** genai-logic, extraction.md, assistant and model",
  for the new Modernization Report (generator 2.19). create_script.txt always ends with "write the modernization report"
  (requirements_traceability_report.py modernization): the record of every run, whether or not the traceability
  report is run.
  1.4 (Dec 1 2026) - create_script.txt template: a Docker/Podman check first, `add security` when the process has
  a security requirement, and `verify message subscriptions (all topics)` when it has message_formats/. The demo_eai run
  (its first process with Kafka topics) generated a script without the verify step, so the Kafka paths went unchecked live. The inbound and outbound message patterns are now verified (that run).
  1.3 (Nov 30 2026) - no process named: STEP 1a surveys the legacy source and proposes candidate processes in the
  package README, then asks; client-side scripts (web/**/*.js) added to "Where logic hides" (allocation lives there);
  transition constraints (when_condition, LogicBank 1.34.09) for ready-flag checks. Pattern status from three ERP
  processes: posting, types (type table), lookup on insert and two relationships to one parent verified; running
  balance read as a ledger (a sum over movement rows; a reset is an adjustment row), sum form verified.
  1.2 (Nov 29 2026) - application-generated (UUID) keys: record the legacy key generator; record a group-by's
  grouping key (the upsert's WHERE) even when undeclared; a summary with a generated key is insert_parent over a
  relationship on the grouping key (LogicBank 1.34.07), not a 🔴 decision. Stamping (incl. tenant) is configured once
  in all_classes_stamping.py; every modernized project gets a sys_config table (constants, stamping session defaults).
  1.1 (Nov 29 2026) - process by process: the <system>_modernization/<process>/ package layout, the dev database as
  a faithful subset of the legacy schema, sample_data/ and message_formats/, adding a process to an existing project.
  1.0 (Nov 29 2026) - first version, from three extractions (AWS CardDemo, ERPNext credit control, an open-source ERP's order-to-credit)
usage: AI reads this when the user asks to extract requirements from a legacy system, or to add a process to a modernized
  project (Manager CE triggers "extract requirements", "add process")
---

# Requirements Extraction from a Legacy System

Modernization has three stages. This file is stage 1, and the package it produces drives stage 2.

```
Legacy code ──(1) extract──▶ <system>_modernization/<process>/ ──(2) create / add process──▶ project <system> ──(3) compare──▶ findings
```

- **Stage 1 (this file):** read the legacy code for one business process and write its requirements in plain English, each
  cited to its source, plus the files stage 2 needs (tables, sample data, schema additions, a script).
- **Stage 2:** run the process's `create_script.txt`. The first process creates the project; each later one adds to it.
- **Stage 3:** compare the result with what the legacy system's own tests and documentation say.

Stage 1 is **blind to the legacy system's tests and documentation**: they are stage 3's evidence. Read code only.

The goal is not a summary of the code. It is requirements precise enough that stage 2 picks the right *rule type* the
first time. Most of the value is in naming the pattern (section 4): legacy code hides it in procedures, and a requirement
that names it ("a per-tax summary row, created with the first line for that tax") is implemented correctly; one that only
describes the arithmetic is not.

---

## 1. Process by process

A large system is modernized one **business process** at a time (order to cash, procure to pay, payroll). The work is
organized as **process > use case > requirement > rule**:

| Level | Example | In the package | In the project |
|---|---|---|---|
| Process | order to credit | `erp_modernization/order_to_credit/` | `logic/logic_discovery/order_to_credit/`, `docs/requirements/order_to_credit/` |
| Use case | place order | a heading in requirements.md | `logic/logic_discovery/order_to_credit/place_order/` |
| Requirement | order totals | `## N.` section with a `Feature:` line | `.../place_order/order_totals.py` |
| Rule | `Rule.sum(...)` | - | a line in that file |

- **One project per legacy system** (`erp/`), growing by process. The first process creates it; each later process
  adds its tables, schema additions and rules.
- **Choose processes by business value and order them by data dependency**: reference data and the processes that own a
  value come before the processes that only read it. Record the order in the package README.
- **List outside writers.** A value written by several processes (an ERP's credit used: invoices, payments, cash) is
  not finished until every writer is modernized. The code inventory lists the writers still in legacy code.
  For a state column, list each outside writer's move (from, to): the build adds a transition row with no action for
  each, so the process still uses Rule.state (logic_bank_api.md, "Work in Progress, then Actions").
- **Plain maintenance tables need no process**: they come with the API and admin app.

**The database is the legacy database, plus additions.** The modernized project keeps the legacy tables, keys, column
names and types. A process adds what rules need: columns for derived values, foreign keys the legacy code assumed but did
not declare, and indexes. **Add them by default, without asking:** rules depend on them. A copy, a parent reference, a sum
and a count each need a relationship, and a stored derivation needs a column; without them the build falls back to
queries in events, which is code, not rules. Many legacy databases declare no foreign keys at all (the application
enforced them), so expect to add many. Anything else (a new key, a dropped or retyped column) is a 🔴 decision in
requirements.md, made by a person.

**Frozen schema: only when the user says so** ("frozen schema", "no schema changes", "the tables are shared, do not change
them"). Then nothing is added to the legacy tables: the relationships are declared in the project's
`database/customize_models.py` (model only), and a derived value the legacy does not store goes in a new companion table,
one-to-one with its legacy table (a new table changes no legacy table). Prefer real foreign keys otherwise: everything
generated from the schema (models, API `include=`, Admin App, diagrams, ontology) reads them, and a relationship declared
only in `customize_models.py` is invisible to the database and to `rebuild-from-database`.

**Develop and test on SQLite; migration is a separate project.** The dev database is a SQLite subset of the legacy schema
(section 6). Putting a process into production (turning off the legacy logic it replaces, moving every program that writes
its tables to the new API, migrating data) is not part of extraction or rebuild. Each process records what it would
require in `cutover.md`.

---

## 2. MANDATORY SEQUENCE

```
STEP 0: Record the start: `date -u +%Y-%m-%dT%H:%M:%SZ` (for the metrics in STEP 9). Start <process>/extraction_log.md
        (section 5): this file's version line, `pip show ApiLogicServer` version, the assistant and model, the start.
        After EVERY step below, append one line to it: the step, done or skipped (and why), and its result in numbers
        (eg "STEP 4b: done - 15 relationships, 15 to declare as foreign keys, 0 frozen"). The log is how a run is
        diagnosed later; a step without a line is a step not done.
STEP 1: Name things. The system (`erp`: the project and the package <system>_modernization/ take its name) and
        the process (`order_to_credit`, snake_case, NO number prefix: the folder is copied into the project under the same
        name, and paths inside requirements.md must stay valid). Agree the process's scope with the user: which business
        process, which tables. A process is a few percent of a large system; do not extract a whole ERP.
        SMALL SYSTEM, ONE SHOT: if the user takes the whole system as the scope and it is small (rule of thumb: one
        person could read all its logic in an afternoon; about 15-20 tables carrying logic, 30 requirements or fewer),
        extract it as ONE package folder named for its main process (or the system's business area), and group its
        use cases under process headings in requirements.md ("Process: Order to Cash", ...), so stage 2 still files the
        rules by process. Beyond that size, say so and propose processes instead (STEP 1a).
        First process of the system: also write <system>_modernization/README.md (section 5).
STEP 1a: No process named (the user does not know the names yet): SURVEY, then stop and ask. Do not start extracting.
        - Read the source's structure, not its logic: modules and packages, the posting / "process" procedures
          (C_ORDER_POST, on_submit, ...), the main transaction tables and the tables they write.
        - Propose 4 to 8 candidate processes, each: a snake_case name in business words (order_to_credit, not
          c_order), one line on what it does, its main tables, the values it OWNS (writes) that others read, what it
          depends on, and a hard pattern it would test (allocation, insert_parent, transition constraints, ...).
        - Order them by data dependency (section 1) and recommend the first: the one that owns values the others read,
          or, for a later process, the one that closes an open decision of the processes already done.
        - Write the list to <system>_modernization/README.md ("Process order", status "candidate"; create the README
          if this is the first time), then ask which to extract. The README is where the user finds the names later.
        With a project already started, read the README first: its candidates and open decisions are the survey.
STEP 2: Find where the logic lives (section 3). List every place, not only the triggers.
STEP 3: Read the process's code: the files from STEP 2 that touch its tables. Note file and line for everything.
STEP 4: Pattern scan (section 4): for each piece of logic, find its pattern. Name it in the requirement.
        An action procedure or ordered rule program (one entry point per action, ending in a status) is decomposed
        step by step (section 4, "Action procedures"). Check before STEP 5: no requirement may read "runs, in order"
        or carry the pattern "ordered transaction workflow" unless each step is named as a derivation, a transition
        check, an action event or a genuinely procedural step.
STEP 4b: Relationship and storage scan. List every relationship the process's code relies on, declared or not, in
        this order of reliability: ORM mappings (JPA `@ManyToOne` / `@JoinColumn` / `@OneToMany`, Hibernate mapping
        files, Entity Framework, Django or Rails models), then joins in SQL, views and stored procedures, then lookups in
        code (a SELECT by a parent's key). Cite each one. Then check: every requirement that copies from a parent, reads a
        parent, or sums or counts children names a relationship on this list. For each derived value, note whether the
        legacy already stores it (a column it computes into) or it needs a column. Undeclared relationships become
        foreign keys in the dev database (section 6) unless the user said the schema is frozen (section 1).
        A relationship to a parent natural key (a code, not the primary key): if the code treats the key as unique (a
        lookup that expects exactly one row and fails otherwise, eg `SELECT ... INTO`, `getSingleResult()`), add a
        unique constraint on it and a real foreign key, and record a 🔴 decision with the implications (existing
        duplicates, other writers, scope of uniqueness: implement_requirements_reference.md, "Relationships: a Foreign Key for
        Every Rule Path"). Without that evidence (`.first()`, `LIMIT 1`, a loop), declare it in customize_models.py
        (logic_bank_api.md, "Application-generated keys", item 2).
STEP 5: Write <process>/requirements.md (section 5).
STEP 6: Write <process>/code_inventory.md: the legacy files behind each requirement, with line counts, the outside writers,
        the system totals, and the scope appendix.
STEP 7: Write the stage-2 files: tables.yml, schema_changes.sql, sample_data/ (and message_formats/ if the process has
        messages), cutover.md, create_script.txt (section 5). Write or extend build_dev_db.py and run it (section 6).
STEP 8: Check: the dev database builds; PRAGMA foreign_key_check is empty; every table in tables.yml exists in it;
        schema_changes.sql applies to a copy of it without error; every relationship in requirements.md's relationships
        table is a foreign key in the dev database (PRAGMA foreign_key_list <table>), or, with a frozen schema or a
        non-unique parent key, is listed for customize_models.py.
STEP 9: Hand-off: tell the user where the package is, the scope percentage, the findings (section 7), every 🔴 decision
        left for the build, and the command for stage 2:
            first process:  run <system>_modernization/<process>/create_script.txt
            later process:  add <system>_modernization/<process> to project <system>
        Record Started / Active Time / tokens with
        `python system/ApiLogicServer-Internal-Dev/ai_usage.py --since <STEP 0 time>` in a short metrics table at the
        end of requirements.md, and add the process to the README's process order. Close extraction_log.md with the
        end time and the STEP 8 results.
```

**Never edit the legacy source.** It stays where the user keeps it (outside the Manager, added to the workspace if
convenient; a large tree inside the Manager slows search and indexing). Write only into `<system>_modernization/`.

---

## 3. Where logic hides

Read all of these for the process's tables. Extractions that read only triggers miss whole requirements.

| Place | Examples | Why it matters |
|---|---|---|
| Database triggers and procedures | the schema source's `triggers/`, `functions/` | Most derivations and checks in older ERPs |
| Posting / "process" procedures | `C_ORDER_POST1`, `C_INVOICE_POST` (thousands of lines) | Ready flags, posting, allocation: large, so easy to skip, and where the hard patterns live |
| Application event handlers | Java `EntityPersistenceEventObserver`, Python doctype controllers (ERPNext `validate`, `on_submit`) | Logic moved out of the database |
| UI handlers ("callouts") | `callouts/*.java` | Rules that run only in one window: a finding (section 7) |
| Client-side scripts | the module's `web/**/*.js` (eg a payment window's `distributeAmount`) | Allocation often lives here: the browser splits a payment over open invoices and the server only saves the result. Extract the algorithm as a requirement (it becomes an `Allocate`), and record as a finding that no other path (API, import, automatic payment) applies it |
| Scheduled jobs | a process-request table, cron, nightly batch | The only place "absence of an event" and deadline logic (timeouts, expiry, escalation) exists. Read the job's query: it names the clock and the condition |
| Generic framework features | an audit-trail table, Created/Updated columns | Audit and stamping done once for all tables |
| Configuration data | preference tables (`AD_PREFERENCE`), type tables (`C_DocType`), rate tables | Behavior keyed by data, not code |
| Column definitions | defaults, `onCreateDefault`, NOT NULL, unique keys | Defaults and required fields |
| Rule programs and action services | an ordered rule file (`*.rules`, a rules XML, BPM step lists); a service with one method per button or action code (`doAction(code)`, `SaveForm`, `SUBMIT`) | They look like a specification, and are a procedure: read them for WHAT each step does, not for their order (section 4, "Action procedure") |

---

## 4. Pattern signatures

For each piece of logic, match it here, then write the requirement in the "write it as" form. **Status:** *verified*
means an extraction used the pattern and stage 2 implemented it; *provisional* means it is seen in the GenAI-Logic samples
but not yet in an extraction: check the reading against the code, and say so in the requirement.

| Pattern | Legacy signature | Write it as | Rule (stage 2) | Status |
|---|---|---|---|---|
| **Sum / count** | `UPDATE parent SET total = total - :old.x + :new.x`; `SELECT SUM(...)` into a parent column | "Order total lines = sum of the lines' net amounts" | `Rule.sum` / `Rule.count` | verified (ERP `C_ORDERLINE_TRG2`) |
| **Formula** | arithmetic on one row's columns; often in a UI callout | "Line amount = quantity × price, rounded to 2 places" | `Rule.formula` | verified |
| **Copy (snapshot)** | value read from a parent into the row on insert or FK change | "The line's tax rate is copied from its tax when the line is entered" | `Rule.copy` | verified |
| **Constraint** | `RAISE_APPLICATION_ERROR`, `frappe.throw`, exception after a condition | "A line with delivered quantity cannot be deleted" (quote the message) | `Rule.constraint` | verified |
| **Ready flag** (checks deferred to a state change) | a post / complete / process procedure; checks guarded by a status change (`DR → CO`); `processed = 'Y'` locks | "When an order is completed (docstatus becomes CO), ..." name the state change, not just the check | transition constraints: `Rule.constraint(when_condition=<the state>, as_condition=...)`, one line per check (LogicBank >= 1.34.09; logic_bank_api.md, `Rule.constraint`); `Rule.commit_constraint` for a check that needs the settled transaction | verified (ERP R5, R9; invoice R16-R20) |
| **Group-by totals created on demand** (`insert_parent`) | trigger upsert: `UPDATE summary ...; if not found INSERT`; often `DELETE` at zero; or a batch `INSERT ... SELECT ... GROUP BY` | "One summary row per order and tax, created with the first line for that tax" name the grouping key: the upsert's WHERE (or the batch's GROUP BY), whether or not the schema declares it unique | `Rule.sum(..., insert_parent=True)`. When the summary has a generated key (an ERP's `C_ORDERTAX`), over a relationship declared on the grouping key, plus an insert event for the summary's other required columns: logic_bank_api.md, "Application-generated keys" (LogicBank >= 1.34.07). Not a 🔴 decision | verified (ERP `C_ORDERTAX`) |
| **Types** (subtypes in one table) | behavior keyed by a type table's flags (`SELECT isreturn FROM c_doctype`); `CASE` on a code column in many places | "Return orders (document type with isreturn) ..." name the types and what differs | single-table subtypes, type-guarded rules, `show_when` | verified for a type table (ERP return orders, return invoices and credit memos, by document type); subtype columns in one table: provisional (demo_emp_types) |
| **Allocation / disbursal** | cursor over open items ordered by date; `apply = MIN(remaining, due); remaining -= apply` | "A payment is applied to the customer's open invoices, oldest first, until used up" | `Allocate`; when the allocation is a line plus a detail pointing to the recipient (an ERP's payment line and schedule detail), `Allocate` Variant D (allocate.md, LogicBank >= 1.34.10). Often in client-side scripts (section 3) | verified (ERP payment to invoice installments) |
| **Running balance / depletion** | `UPDATE stock SET qty = qty - :new.qty`, `SET so_creditused = so_creditused + :amount`: a stored balance moved incrementally, often from several procedures | "A customer's credit used is the outstanding amount of their completed invoices"; "Stock on hand is the sum of the product's material transactions" name the movement rows, and every writer | Read it as a LEDGER: the balance is a `Rule.sum` over the movement rows (the ledger table: material transactions, completed invoices), never a value set directly. A reset is a movement too: a physical count posts an ADJUSTMENT row for counted − book quantity (the book quantity taken when the count is posted, not when it is entered), and an opening balance posts one row for the starting quantity. A direct reset with no movement row (`SET qty = :counted`) is a 🔴 finding: the legacy skipped its own ledger, so the balance cannot be rebuilt from rows. `Rule.formula` with `old_row` deltas only when no movement row exists and none can be added | verified (sum over a ledger: ERP credit used, invoiced quantity); the adjustment-row form is not yet built |
| **State-transition constraint** | `IF :old.x <> :new.x AND ...`; checks only when `INSERTING` | "A raise must be at least 20%"; "new orders are blocked, existing ones are not" | `Rule.constraint(calling=)` with `old_row` / `is_inserted()` | verified (ERP R9); see "Insert-Only Constraints" in logic_bank_api.md |
| **Streak / absence of an event** | scheduled job that inserts "missing" rows or resets counters; nothing in triggers | "If a student misses N sessions in a row ..." and say what writes the missing row | event accumulator + a companion write path (blocking question if unknown) | provisional (students_courses) |
| **Deadline** (timeout, expiry, reminder) | a scheduled job (cron, `@Scheduled`, a timer bean) that selects rows older than N minutes or days in some state, then updates each and posts an activity; the period in a properties file | "An item still Queued 30 minutes after it was queued is timed out" name the clock's start, the period (a setting), the state it applies to, and the action | a deadline column (a formula) and a `DeadlineTimer` requesting an action of the row's `Rule.state`; the work is that action's ordinary logic (the project's docs/context/tasks_and_timers.md, section 2). Technical cleanup in the same job (eg old locks) is not a business deadline: list it apart | provisional (basic_demo_process) |
| **Task** (work waiting for a person or team) | a work queue or assignment table (`assigned_to`, `claimed_by`, queue code); approve / reject screens; reassign or escalate jobs | "When X, it goes to <team> to approve, within N days" name the team, who may decide, the deadline, and what the decision does to the subject. One user pressing a button on the row itself is not a Task: that is a state | a `sys_task_<process>` table with `Rule.state` and its guards (docs/context/tasks_and_timers.md, section 1) | provisional (basic_demo_process) |
| **Audit / history** | `INSERT INTO x_audit` in a trigger, for changes to particular columns of one table | "Every change to credit limit is recorded with old value, who and when" | logic_bank_patterns.md PATTERN 3c: `RuleExtension.copy_row` into an audit table (Recipe A, new values), or an event that inserts the audit row (Recipe B, old and new values, who, when). A GENERIC audit table (one table recording every column change of every table) has no pattern yet: record it as a finding and a 🔴 decision, do not design one | provisional (nw_sample employee_audit, with a Behave test; Recipe B in a blind build, Oct 2026; no extraction yet) |
| **Clone** | "copy from" / "copy lines" process | "An order can be created as a copy of another, with its lines" | `copy_children` in an event | provisional (nw clone_order) |
| **Posting** (a state change creates rows) | post procedure inserting ledger / accounting rows | "Submitting an invoice posts a ledger entry: a debit of grand total" | event inserting rows (`new_logic_row`) | verified (ERP: line tax rows on a line change; an invoice's payment plan on completion; a receipt's credit line on processing) |
| **Lookup on insert** | `SELECT ... INTO` in a BEFORE INSERT trigger to find a parent | "The shipment's importer is the customer whose account number matches" | `early_row_event` setting the FK | verified (ERP line prices: find the price-list row, then copy the prices) |
| **Integration side effect** | outbound queue tables, mail inserts, HTTP calls | "When an order ships, publish it to topic X" (sample in message_formats/) | `after_flush_row_event` / Request Pattern | verified (demo_eai_legacy: outbound shipping message, live Kafka) |
| **Inbound messages** | import / staging tables with a payload column (eg a `JSONINFO` column) | "Orders arrive as JSON messages; ..." with samples in message_formats/ | EAI consume (2-message design) | verified (demo_eai_legacy: B2B order intake, live Kafka; samples written from the mapping code) |
| **Configuration constant** | a preference / parameter table read in code | "The fine rate per day is a setting (now 0.25)" | SysConfig column (the `sys_config` table every modernized project gets: section 6) | provisional (library_rfi) |
| **Role-dependent rule** | `IF user has role X THEN skip check` | "A credit controller may exceed the limit" | `Security.current_user_has_role` in the rule | provisional (erpnext credit controller) |
| **Two relationships to one parent** | two FKs to the same table (`c_bpartner_id`, `billto_id`) | name which relationship each requirement follows | `child_role_name`: the child's relationship name or the parent's collection name (LogicBank >= 1.34.10; earlier, sum and count took only the collection name and silently ignored the other) | verified (ERP payment schedule details: one relationship to the invoice's schedule, one to the order's) |
| **Defaults / stamping** (incl. tenant) | column defaults, `onCreateDefault`; Created/Updated columns everywhere, filled by a framework hook (eg an ORM save interceptor: created/createdby/updated/updatedby and tenant ad_client_id/ad_org_id, from the session, only if empty) | list defaults per table; write ONE system-level stamping requirement in the first process, citing the hook, naming each column and where its value comes from | configure `logic/logic_discovery/system/all_classes_stamping.py` (turn on, map the names, add tenant columns; when no user is logged in, the values come from `sys_config`); never stamp in a use case's logic file | verified (an ERP's ORM interceptor; built in its order-to-credit project) |

| **Action procedure** (a state machine written as steps) | one entry point per user action or action code (Save, Submit, Cancel, Delete), each an ordered list of steps that ends by setting a status (`SET status = 'Submitted'`); often an "ordered rule program" that reads like rules (`RULESET Submit ... RULE 1 ... RULE 2`) | Not as the steps. Name the states and each action's transition ("Submit: Started → Submitted"), then write each step as what it is (table below) | `Rule.state` with a transition table (each action code's from, to and routing condition becomes a row), constraints and events on entering a state or on the action, derivations that do not depend on the action, and a derived block reason for each action's availability: logic_bank_api.md, "Work in Progress, then Actions" | provisional (a customs declaration service, Dec 2026: extracted as ordered steps, so the build was a procedure per button) |

Write the pattern's name in the requirement when it is not obvious from the wording, for example
"**Pattern:** group-by totals created on demand". Stage 2 reads it.

**Action procedures: extract what each step is, not the order.** A procedure per action (or an ordered rule program,
however rule-like its syntax) states the logic as a sequence, and a requirement that copies the sequence ("Save runs,
in order: lock, save header, save parties, ...; **Pattern:** ordered transaction workflow") is built as the same
procedure, step by step. A rule program that calls itself "the single place the order of the business logic is
written" reads as authoritative: it is still a procedure. For each step, ask what it is:

| A step that ... | Is | Write it as |
|---|---|---|
| sets the status (`SET status = 'X'`, `SaveStatusCds`) | the transition itself | "Submit: the status becomes Submitted" (the action sets the status; rules react) |
| validates before the status changes (`REQUIRE ...`, a validate step, a reject) | a transition check | a requirement per check, "When a declaration is submitted, ..." (transition constraint). With several checks, add "every problem is reported at once" (`collect=True`), even if the legacy stops at the first: record what the legacy does and mark it 🔴 to confirm |
| computes a value (a flag, a total, a default, a copy from a parent) | a derivation | the usual sum / formula / copy requirement, with no mention of the action unless the value is frozen at it |
| decides which actions are allowed, with a reason (button enabled, tooltip) | a derived availability | "Submit is not available while ...: <reason>", one line per reason, with its text (a formula per reason, and one that joins them) |
| writes a log, history or activity row | an event on the transition | "Submitting records an activity ..." |
| sends a message, calls a service | an integration action | "When submitted, the declaration is sent to ..." (message format sample); say if it must run after commit |
| locks in its own transaction, replaces child rows the client sent, deletes | genuinely procedural | keep as a step, and say why it is not a rule |

Order matters only when one step reads what an earlier one wrote. Rules get that order from their dependencies, so
write the dependency ("the total includes the new lines"), not the sequence. Keep the legacy order in
code_inventory.md (it is how to read the source), not in the requirement. If the legacy really needs an order that no
dependency explains, that is a finding.

Real case (Dec 2026): a customs declaration service, read from a Spring Boot rewrite whose `.rules` program had one rule set
per action code (Save, Delete, Submit, Cancel), was extracted as "ordered transaction workflow" requirements. The build
was a 427-line service and six events, with no declarative rules, although its steps included a status transition, a
flag, stamping, an activity log, copies from the shipment and button availability.

---

## 5. The package

```
<Manager>/
  <system>/                                the project (stage 2 creates it with the first process)
  <system>_modernization/                  the package: an extraction, NEVER a project (no project commands here)
    README.md                              system and source version, legacy source path, process ORDER, schema additions log
    build_dev_db.py                        builds or extends <system>.sqlite (section 6)
    <system>.sqlite                        the dev database: only the tables added so far
    <process>/                             copied whole into <system>/docs/requirements/<process>/
      requirements.md
      code_inventory.md
      tables.yml                           legacy tables this process needs: `tables: [c_order, c_orderline, ...]`
      schema_changes.sql                   additions only, with backfill of existing rows (section 6)
      sample_data/                         optional: seed rows for this process's tables, one <table>.csv each
      message_formats/                     optional: inbound / outbound message samples (XML, JSON, CSV mappings)
      project_files/                       optional: files to copy into the project, mirroring its layout
      cutover.md                           for migration: legacy logic to disable, writers to move, Postgres checks
      create_script.txt                    stage 2 for this process
      extraction_log.md                    the run's record: versions, model, each STEP's result (STEP 0)
```

**These names are fixed.** The build, the traceability report and the Modernization Report read them: a package with
`tables.md` or `schema_additions.sql` instead is not this contract, and the report flags it.

**extraction_log.md**, short, one line per entry:

```
# Extraction log: <process>
- extraction.md: <version line's number and date>
- genai-logic: <version>; assistant and model: <name>
- Started: <UTC>
- STEP 1: done - system <system>, process <process>, scope agreed
- STEP 4b: done - <n> relationships (<n> declared in the legacy schema, <n> to add as foreign keys, <n> customize_models.py); <n> derived values (<n> stored in the legacy, <n> need a column)
- ...
- STEP 8: foreign_key_check empty: yes; tables present: <n>/<n>; schema_changes.sql applies: yes; relationships declared: <n>/<n>
- Ended: <UTC>
```

**requirements.md**, in this order:

1. Title, date, source version (release, commit), and the citation base path. Legend: **[inferred]** = my reading,
   not stated in the code; **[simplified]** = a deliberate reduction. Then one provenance line, exactly in this form
   (the Modernization Report reads it):
   `- **Extracted with:** genai-logic <version> (pip show ApiLogicServer); extraction.md <version>; <assistant and model>`
   and the line `- **Date:** <YYYY-MM-DD>`.
2. **Inputs read** (files) and **Not read** (and why, e.g. too large; say what was used instead).
3. `## 1. Data`: the tables and the columns that matter. No `Feature:` line (it is a note, not a requirement). It
   includes two short tables from STEP 4b:
   - **Relationships:** child, parent, columns, declared in the legacy schema (yes / no), how it is added (foreign key;
     unique constraint and foreign key, for a natural key; or `customize_models.py`), and the evidence (eg `OrderHeader.java` line 40, `@ManyToOne @JoinColumn(...)`).
   - **Derived values:** table and column, the requirement, and where it is stored (an existing legacy column, a new
     column in schema_changes.sql, or, frozen, a companion table).
4. One numbered section per requirement group, each with a `Feature:` line (the traceability report and "implement reqs"
   read these; stage 2 must not have to restructure the file). Name the use case in the heading when there is one:
   ```
   ## 2. Place Order: Order Totals

   Feature: Order Totals

   **R1. Line amount.** ...
   *Source:* `C_ORDERLINE_TRG2.xml` lines 225–226
   ```
   Number requirements R1, R2, ... across the file. Every requirement has a *Source:* with file and line. Refer to
   message samples as `message_formats/<file>` (the folder keeps its name in the project).
5. `**Finding:**` call-outs where the legacy behavior is surprising (section 7).
6. `**🔴 Decision for the build:**` wherever the modern system should not simply copy the legacy behavior (a warning that
   should be a rule, a check that runs on one path only, a schema change beyond additions). Stage 2 asks; never decide it
   in the extraction.
7. `## N. Out of scope`: what the process leaves out, by file.
8. `## N. Sample data`: which rows exercise which requirement.
9. `## Appendix A: Scope`: the process against the whole system: tables, database logic (files and lines), application
   code (lines), with the share of each, and how to read the numbers (upper bounds when files are partly in scope).

**create_script.txt**, one instruction per line (the Manager runs it like the samples' create scripts):

```
first process                                                   later process
-------------                                                   -------------
Time each step below: its start, end (date -u +%H:%M:%S) and result. Before the last step, write them, with the assistant and model, to <system>/docs/requirements/<process>/build_log.md.
Check for Docker or Podman. If neither is running, continue in degraded mode (SQL security, simulated Kafka) and tell me so up front.
build the dev database for <process>                            add the tables of <process> to <system>
   (python <system>_modernization/build_dev_db.py <process>)       (build_dev_db.py <process> --into <system>/database/db.sqlite)
create project <system> from <system>_modernization/<system>.sqlite
apply <system>_modernization/<process>/schema_changes.sql to <system>, and rebuild its models
copy <system>_modernization/<process>/project_files into <system> (if present)
add security                                                    (first process only; if the system has a security requirement)
implement requirements <system>_modernization/<process>     (each requirement not built as rules gets a "Why not rules" row: project CE, Before-you're-done scan)
verify message subscriptions (all topics)                       (if the process has message_formats/)
create logic diagram for each requirement
create tests from rules, using default names
run the tests                                                   run the tests (ALL processes: the regression check)
run the requirements traceability report
write the modernization report                                  (ALWAYS, last, even if a step above was skipped or failed)
   (cd <system>/test/api_logic_server_behave && python requirements_traceability_report.py modernization)
```

The **Modernization Report** (`<system>/docs/requirements/Modernization Report.md`) is the record of the run: dates,
versions, the legacy code read, the requirements, the 🔴 decisions, what was built (declarative rules, functions,
events, and the declarative share), the code written outside the scaffold, tests, and time and tokens. The traceability
report also writes it, but a user may skip that report, so the script always ends with this line; it needs no test
run. A script edited by hand keeps the line.

**Rules for the files:**
- Write only into `<system>_modernization/`. Never into the legacy source, never into the project (stage 2 does that).
- Once handed off, a process folder is the provenance record. Stage 2 copies it into the project; if it restructures
  `requirements.md`, it keeps the text as received (`requirements_as_given.md`, project CE "implement reqs" STEP 1).
  Do not edit a process folder after hand-off; extract again if the requirements change.

---

## 6. The dev database

A **faithful subset** of the legacy schema, in SQLite: only the tables added so far, but each with **all** its columns,
the legacy names, types and keys (including string / UUID keys), NOT NULLs and defaults. The project's models, API and
tests are built against it, so they must match the production schema; a reshaped database (integer keys in place of UUIDs,
reduced columns) produces a project that does not deploy.

Record in `requirements.md` how the legacy generates its keys (eg `get_uuid()`, 32 upper-case hex characters),
so stage 2 generates them the same way (logic_bank_api.md, "Application-generated keys").

`build_dev_db.py <process> [--into <db>]`:
- Reads the legacy schema definition where one exists (eg database-neutral XML, as in
  `src-db/database/model/tables/`), else a copy of the live database, for the tables in `<process>/tables.yml`.
- Creates those tables if absent (later processes add tables to the existing database), with their foreign keys to tables
  already present, and **an index on every foreign key column** (SQLite does not create them). The foreign keys include
  the undeclared relationships from requirements.md's relationships table (STEP 4b), declared in `CREATE TABLE`: SQLite
  cannot add a foreign key to an existing column with `ALTER TABLE`. When a later process finds a relationship on a table
  already in the database, the builder recreates that table with the foreign key (the table-copy recipe in
  implement_requirements_reference.md, "Relationships: a Foreign Key for Every Rule Path").
- Loads `<process>/sample_data/*.csv`. Derived columns hold values consistent with the requirements, as the legacy code
  would have left them, so the first update adjusts from correct values.
- Is idempotent: running it again for the same process changes nothing.
- Ends with `PRAGMA foreign_key_check` (must be empty).

`schema_changes.sql`: `ALTER TABLE ... ADD COLUMN` for derived columns and new foreign key columns (`REFERENCES` on the
new column), `CREATE INDEX`, each followed by the `UPDATE` that backfills existing rows. Portable SQL (it runs on SQLite
now and on the production database later). Anything that is not an addition is a 🔴 decision, not a line in this file.

**Foreign keys on existing legacy columns, in production:** list them in `cutover.md` as `ALTER TABLE ... ADD CONSTRAINT
... FOREIGN KEY`, each with the query that finds orphan rows first. In a production database still written by legacy
programs, a new constraint can reject their inserts or fail on old orphan rows, so it is applied at cutover, after that
check; the dev database has it from the start.

**`sys_config`, always.** The first process's `schema_changes.sql` creates a `sys_config` table (one row: `id`, `name`,
`notes`, plus columns), whether or not a requirement needs it yet; later processes add columns. Its columns: each legacy
configuration constant this process reads (a preference or parameter table, a hard-coded rate), and the session
defaults the stamping requirement uses when no user is logged in (user, and tenant columns such as client and org).
Rules read it with `SysConfig.current(session)`. It is a new table, so it is an addition, not a decision.

---

## 7. Findings to call out

These are the part of an extraction people remember. Label each `**Finding:**`.

- **UI-only rules:** logic that runs in one screen's handler (a callout), so imports, web services and batch skip it.
- **Warnings that are not rules:** a check that informs but does not stop.
- **Several writers of one value:** list them (eg an ERP's credit used: invoice posting, cash posting, a trigger, the payment
  module, plus a refresh function).
- **Repair functions:** a procedure that recomputes a stored value from scratch is evidence that it drifts.
- **Hand-coded adjustment** (`total - old + new`): exactly what a sum rule does; quote it.
- **Message codes:** errors raised as codes (`@20501@`); give the text from the message table.

---

## 8. Reference extractions

This guide was distilled from three extractions:

| System | Language | Process |
|---|---|---|
| AWS CardDemo | COBOL | card and account processing |
| ERPNext | Python | credit control: the result of stage 2 is `samples/modernization/projects/erpnext_credit_modernized` |
| An open-source ERP | PL/SQL, Java | order to credit: 13 tables, 10 requirements, 20 rules (the examples in this file) |
