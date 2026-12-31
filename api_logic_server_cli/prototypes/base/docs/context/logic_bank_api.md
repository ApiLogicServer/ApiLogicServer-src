---
# LogicBank API Reference
# Version: 1.0.66
# Last Updated: December 31, 2026
# Description: The Logic Rosetta Stone: simplified API for creating declarative business logic rules
# Changelog:
#   1.0.66 (Dec 31 2026) - Directory Structure: requirements files are FLAT, named after the logic file (as the samples
#            and the report have them); 1.0.50's "mirror the logic path" is withdrawn. The report reads use case and
#            process from the logic folders. A blind CRM build found the two statements contradicting each other.
#   1.0.65 (Dec 27 2026) - after_flush_row_event: Kafka messages use deferred send ("deferred": True, a sys_outbox table).
#   1.0.64 (Dec 24 2026) - LogicBank 1.36.05: collect=True withdraws a failure that a later pass satisfies, so "at least one Item" is a
#            Rule.constraint(collect=True), checked before commit events (replaces 1.0.59's check inside the event). LATEST CHILD: the child
#            pushes its values to the parent. A named intermediate value is a column with a formula, not a helper function.
#   1.0.63 (Dec 24 2026) - REASONS: never a function that builds a list. If the row must carry them, a formula per reason plus one that
#            joins them; else a constraint per reason with collect=True, now the default for several user-facing checks in one save. The
#            examples showed a calling= function as correct, and a customs modernization copied it.
#   1.0.62 (Dec 24 2026) - Rule.copy of a price, rate or limit: add a constraint that refuses a direct change, unless users may
#            override it ("Guard a copied price"). old_row is None on a delete: the lock example read it and failed every Order
#            delete with a 500; corrected.
#   1.0.61 (Dec 24 2026) - LogicBank 1.36.04 ignores a caller's change to a sum, count or formula column (no error), so those need no guard: "Guard what an action sets" now covers only what stays open (a formula with a when_condition, or that reads its own column; Rule.copy).
#   1.0.60 (Dec 24 2026) - A relationship written by hand in customize_models.py is declared on both classes: adding the first rule to the child class otherwise fails every update of the parent ("Relationship is missing 'back populates'"). Not a reason to use an event instead of the rule.
#   1.0.59 (Dec 24 2026) - commit_constraint runs after commit events: a check that must precede an outside call made in a commit event belongs in that event, before the call. Every test passed while each refused save used up an externally issued number.
#   1.0.58 (Dec 23 2026) - Absence of an Event: a deadline on a row that EXISTS (a task's respond_by, an order's due_by) is not blocked: implement it with a DeadlineTimer (tasks_and_timers.md). The blocking question remains for a row expected but never written; a timer is one of its options.
#   1.0.57 (Dec 20 2026) - Commit events: a value set there does not update the formulas, sums or constraints that read it. Set it in row logic when you can; else re-apply by hand and flag it 🔴.
#   1.0.56 (Dec 20 2026) - States: other processes that set the state column directly are no reason to skip Rule.state; add a row with no action for each move they make.
#   1.0.55 (Dec 15 2026) - The 'FK set by an early_row_event' warning applies only to FKs an event sets; a client-sent FK (clone) uses its relationship.
#   1.0.54 (Dec 15 2026) - Required on child rows at a parent's action: counts by default; child Rule.required when the line must be named; never when_condition.
#   1.0.53 (Dec 15 2026) - States: a message that requests an action asks Rule.state_allows first, keeps the message, records why it was ignored.
#   1.0.52 (Dec 15 2026) - Audit: copy_row's initialize_target sets old values (LogicBank >= 1.36.01); parent values by Rule.copy.
#   1.0.51 (Dec 15 2026) - Clone: two parts made explicit (a self foreign key; cloning is an insert that sets it), the
#            nest_level guard, and nw's order_clone as the example.
#   1.0.50 (Dec 14 2026) - Directory Structure: use case = one sitting (Cockburn's user goal); a Rule row (the executable
#            declaration, not the analyst's business rule); requirements files mirror the logic path, process included.
#   1.0.49 (Dec 14 2026) - Form patterns (LogicBank >= 1.36.00): Rule.required (every empty field named, when= a
#            plain condition), collect=True on constraints (report every failure at once), RuleExtension.keep_old_if_empty,
#            and a table of LogicRow helpers (are_attributes_changed, set_same_named_attributes, new_logic_row, copy_children,
#            missing). "Required" at a moment is Rule.required, not nullable=False. Sample: demo_form_validation.
#   1.0.48 (Dec 13 2026) - The docstring examples no longer use a guarded Kafka publish wrapper (a publish is one Rule line:
#            send_row_to_kafka with when_condition); they use a credit-audit event instead.
#   1.0.47 (Dec 13 2026) - AFTER DATABASE SCHEMA CHANGES: rebuild-from-database replaces an unedited admin.yaml itself
#            (keeping admin.yaml.bak), and writes admin-merge.yaml only when admin.yaml was edited (it said: never overwrites).
#   1.0.46 (Dec 12 2026) - States 2a: transitions may be given as a Mermaid stateDiagram in the requirements; each
#            arrow is one transition row (label: action [condition]); conditions are defined in the text, else 🔴.
#   1.0.45 (Dec 11 2026) - The per-requirement requirements.md folder is named after the logic file (check_credit), not
#            its use-case directory (place_order); a blind build followed the old wording and wrote place_order/.
#   1.0.44 (Dec 11 2026) - States: SysConfig.current() with no session (it uses the request's session), so a one-line
#            formula or condition reads a setting; an action's value is guarded by a constraint ("set only by its action"),
#            and so is a derived column a user could PATCH (a formula whose inputs did not change is not re-derived).
#   1.0.43 (Dec 11 2026) - States, admin.yaml: label the transition table's from_state and to_state columns "from state" and
#            "to state" (the Admin App otherwise heads both with the state table's name).
#   1.0.42 (Dec 11 2026) - Rule.formula(when_condition=) (LogicBank >= 1.35.02): a column SET ON an event is a formula, not an
#            event. "An event that only sets columns is a formula with when_condition"; events stay for inserting rows,
#            publishing and calling services. The States example's approve event is now three formulas; the Edge table
#            says so. Val: "I see event, I say oh no; formulas: you see it, you are done". A comment above each
#            Rule.state says what the action attribute is (the button pressed, not a column, cleared after).
#   1.0.41 (Dec 11 2026) - Wording rule for generated code and docs: "transitions" (and "the action changes the state"),
#            never "moves" - a build wrote "the moves are rows of fulfillment_transition".
#            State and transition tables are named sys_<column>_state / sys_<column>_transition, like
#            sys_config: they are configuration (policy the business edits as data), and they sort together at the end
#            of the Admin App menu. Models: SysFulfillmentState, SysFulfillmentTransition.
#   1.0.40 (Dec 11 2026) - States example: the manager check is Security.current_user_has_role('manager') (it returns False with no
#            user), not a per-project _current_user_is_manager() helper; Security.current_user_name() records who approved.
#   1.0.39 (Dec 10 2026) - Admin App 0.3.0 actions can also set columns (`set: {Ready: true}`, a PATCH of just those
#            values, no server method): the button form of a ready flag or any one-column change. Rule.state actions
#            still use the method or the action attribute.
#   1.0.38 (Dec 10 2026) - States: the document's state column is a foreign key to its state table (DDL shown), so the
#            Admin App shows it as a lookup and a bad state cannot be stored. The action attribute is exposed to the API
#            (@jsonapi_attr in customize_models.py), so PATCH {"fulfillment_action": "submit"} works alongside the POST
#            method; without it SAFRS ignored the PATCH silently (200, nothing changed). A rejected action is a 400 with the
#            reason (LogicBank >= 1.35.01; 1.35.00 returned 500). From basic_demo_states, Dec 2026.
#            Wording: Rule.state derives the state column; the rows are transitions, not moves (messages say
#            'cannot change from X to Y').
#   1.0.37 (Dec 10 2026) - "Work in Progress, then Actions" rewritten for Rule.state (LogicBank >= 1.35.00): states moved by
#            actions are a state table and a transition table (from, action, to, condition) plus one Rule.state per state
#            column; the action is a transient attribute, never a column; routing conditions choose between rows and never
#            move the state themselves; checks and side effects stay ordinary rules, gated on entering a state or on the
#            action; the lock is one constraint per table; the buttons are @jsonapi_rpc methods in customize_models.py and
#            admin.yaml actions:. Replaces "set the status, commit" (a build wrote ~250 lines of dicts and events for it).
#   1.0.36 (Dec 9 2026) - Condition lambdas may take (row, logic_row) (LogicBank >= 1.34.13): as_condition, if_condition and
#            when_condition. A check on how the row changed (old_row, is_inserted(), are_attributes_changed()) is then a
#            one-line lambda, not a calling= function; when_condition(row, logic_row) states a from-to edge itself.
#   1.0.35 (Dec 8 2026) - Parent references (cascade): from LogicBank 1.34.11 the parent's rules on the sum or count the
#            cascade adjusts run too (issue #40: they kept stale values, and a constraint on the sum was not checked).
#            after_flush_row_event: "when X is set" is when_condition with no guard; re-publishing on a changed value is
#            a separate requirement (basic_demo_eai had built it as a calling= guard, and is now when_condition).
#            kafka_producer.send_row_to_kafka takes an optional "mapper" in with_args, so a shaped publish needs no
#            wrapper function: one Rule line (calling=send_row_to_kafka, when_condition, with_args topic + mapper).
#   1.0.34 (Dec 7 2026) - New section "Work in Progress, then Actions (Ready Flag → Status)": the ready flag and the
#            transition constraint are one pattern. Level gating (where= / "not ready or ...") for what holds in a
#            state, edge gating (when_condition) for an action's checks and side effects, and a derived block-reason
#            column for the button's availability. From a modernization trial whose screen had one procedure per
#            button and a status column that only recorded the result.
#   1.0.33 (Dec 1 2026) - "A parent must exist" is built in: LogicBank rejects a non-null FK to a missing parent
#            (Missing Parent: <relationship>) before any rule runs, so never write a constraint for it. A modernization
#            build wrote two such constraints for R5 ("customer / product must exist"); they could never fire.
#   1.0.32 (Nov 21 2026) - Rule names (LogicBank >= 1.34.06): name= on constraints and events; derivations are named
#     by their column. Requirements refer to rules by name (Uses:); see "RULE NAMES" below.
#   1.0.31 (Nov 19 2026) - insert_parent: LogicBank 1.34.05 fixes two more cases (several new children of the same
#     new parent in one transaction; moving a row to a parent that does not exist yet). Projects no longer pre-create
#     bucket rows to work around them.
#   1.0.30 (Nov 4 2026) - Documented `when_condition` on Rule.after_flush_row_event. It existed only as a bare
#     parameter in the signature, and the text said "use if_condition", so a scripted demo_ai_rules_supplier build
#     implemented "publish the Order to Kafka if date_shipped is not None" with if_condition: the Order was
#     re-published on every later commit of a shipped order (e.g. a notes edit). when_condition fires once, when the
#     condition goes from False to True (an insert counts as "was False"), which is what "when/once/on X" usually
#     means for Kafka, email and other publish events. Choosing between the two is now stated.
#   1.0.29 (Oct 13 2026) - Added "EXTENDED RULE: insert_parent" section (composite natural-key
#     bucket/rollup rows, auto-created on first reference, adjusted not recreated thereafter).
#     insert_parent itself was documented only as a one-line parameter description with no
#     worked example anywhere in the user-facing CE - the full story (the bucket pattern, the
#     late-set-composite-key gotcha that was a real LogicBank engine bug, fixed in 1.34.0)
#     existed only in internal dev-architecture.md, never reaching a normal project session.
#     Modeled on basic_demo_sales_by_month's SalesRepTotal(sales_rep_id, year_month) sample.
#   1.0.28 (Sep 26 2026) - Corrected 1.0.27's "Absence of an Event" section again: 1.0.27 fixed
#     the trigger-mechanism guessing problem but still said to implement the reactive rule (the
#     streak/threshold/alert logic) while flagging the trigger question separately. That is
#     itself wrong, for a subtler reason: a hand-seeded test of the reactive logic cannot
#     exercise the actual gap (whether the input row ever arrives in production), so its
#     passing result misleadingly reads as "this feature works." Now: do NOT implement the
#     reactive half either until the missing-row mechanism is decided - write the ad-lib +
#     FIXME and stop on that clause; implement every other clause normally.
#   1.0.27 (Sep 26 2026) - Corrected 1.0.26's "Absence of an Event" section: its own "CORRECT"
#     guidance said to PICK one of (a)/(b) and build toward it - the exact unrequested-design-
#     decision problem this file warns against elsewhere. Real case (health_fit blind-test
#     build, same day): the AI correctly flagged the missing-row gap in ad-libs.md, but ALSO
#     wired `Rule.early_row_event(on_class=Attendance, calling=_update_absence_streak)` -
#     silently committing to "a synthesized absent row will exist" before the user had chosen
#     a strategy. User caught it: a health/fitness domain plausibly has wearables reporting in
#     periodically, in which case the right design might be watching for the ABSENCE of a
#     heartbeat/sync (last-seen + elapsed time), not synthesizing an Attendance row at all -
#     a third strategy the original two-option guidance didn't even list. Fixed: the section
#     now explicitly says do NOT pick a mechanism and wire code to it; implement only the part
#     safe to build (the reactive rule once a qualifying row exists), list candidate strategies
#     in ad-libs.md as OPTIONS for the user to choose between (added a third: periodic-signal-
#     absence, for domains where devices/wearables report in on their own schedule), and name
#     that the list may not be exhaustive.
#   1.0.26 (Sep 26 2026) - Added "Absence of an Event" detection section: LogicBank rules only
#     fire on rows that get written (insert/update/delete) - no rule type can react to a row that
#     was EXPECTED but never arrives. Real case (heartfit_companion, Sep 2026): an
#     exertion_dropoff alert depended on Attendance.status='absent' rows, but nothing in the
#     generated project ever wrote one outside hardcoded seed data - no batch job, no
#     scheduled/clock-driven reconciliation, no event tied to ClassSchedule.end_time elapsing.
#     The requirement and the code agreed with each other; the gap was that neither, nor
#     anything else in the system, supplied the row the rule needed to react to. This is
#     structurally different from a wrong-rule-type bug (see 1.0.25) - the fix isn't "pick a
#     different Rule.* type," it's "identify that no rule can originate this row at all, and
#     design/state the companion write path explicitly (scheduled job, clock-tick event, or an
#     external system's documented responsibility)."
#   1.0.25 (Sep 26 2026) - Added "Running Streaks (Consecutive Counts)" section: a requirement
#     phrased with "count(...)" in its OWN formula text can still be a streak, not an aggregate,
#     when the column name says "consecutive"/"streak"/"in a row" - Rule.count is order-blind
#     and non-resetting, so it silently implements a lifetime total instead. Real case
#     (heartfit_companion, Sep 2026): `Patient.consecutive_absences = count(Attendance where
#     status == 'absent')` was implemented literally as Rule.count - never resets, never
#     decreases, so a patient absent twice years ago who has since attended every class would
#     still read consecutive_absences >= 2, risking a false drop-off alert on an unrelated later
#     absence. Caught not by a name-pattern scanner but by a mandatory second pass reading the
#     requirement clause and the generated rule side by side and asking "does this rule's actual
#     behavior satisfy what these exact words claim" - see the new "MANDATORY BEHAVIORAL
#     VERIFICATION PASS" section this same version adds to the Executable Requirements / SCS
#     workflow (copilot-instructions.md), which generalizes this beyond just streak bugs. Also:
#     the streak semantics here existed ONLY in the column name, not in the written requirement
#     text - see that same section's mandate that any requirement inferred from a name/convention
#     be written back into requirements.md or ad-libs.md, not fixed silently in code only.
#   1.0.24 (Aug 18 2026) - Added "MISSING LOOKUP MUST NOT SILENTLY PASS A CONSTRAINT" section,
#     right after the existing early_row_event/relationship-staleness warning whose own ❌ WRONG
#     example already has this exact bug shape unlabeled. Real case: a live BLT run of the
#     cascade-Allocate domain (full allocation.prompt.md, AI-designed schema) wrote
#     `row.project.project_funding_definition is None or row.project.project_funding_definition.is_active == 1`
#     as a constraint condition — intended as a defensive null-guard, but the `or` makes "no
#     funding definition assigned at all" PASS the constraint instead of failing it. A Charge was
#     posted against a Project with project_funding_definition_id=None and accepted (should have
#     been rejected per "a Charge may only be posted if the Project's Project Funding Definition
#     is active" — no definition is not active), producing a silent zero-value cascade (no
#     ChargeDeptAllocation rows, total_distributed_amount stuck at 0, no error). Caught by the
#     project's own self-verification (curl + als.log rule-fire trace), not by the constraint
#     itself. Same run also dropped a Rule.sum rollup present in an earlier run of the identical
#     prompt — consistent with the run-to-run requirement-coverage inconsistency documented at
#     1.0.20/1.0.21/1.0.22.
#   1.0.23 (Aug 2026) - Documented Rule.commit_constraint (engine-side since Jul 22 2026, never
#     added here) as a sibling entry right after Rule.constraint: checked once after the
#     transaction's cascade settles, for min-cardinality rules ("Order must have at least one
#     Item") a plain Constraint false-negatives on (Order's insert-time check runs before its
#     same-transaction Items are added, so item_count still reads 0).
#   1.0.22 (Jul 2026) - Added step 7 + a full "initialize derived columns for pre-existing rows"
#     section to the AFTER DATABASE SCHEMA CHANGES workflow. Real case: adding basic_demo's
#     Customer.order_count/past_due_letter_count (Rule.count) via ALTER TABLE left existing
#     Customer rows NULL for both columns (never recomputed retroactively); the very first
#     unrelated PastDueLetter insert crashed with `'>' not supported between NoneType/NoneType`
#     in the Insert-Only Constraints pattern's row.order_count > old_row.order_count comparison.
#     This generalizes beyond that one pattern: ANY Rule.sum/count/formula added to a table with
#     existing rows leaves them stale/NULL until next touched - not just a constraint-comparison
#     risk. Documents 3 fixes (no-op UPDATE to trigger real derivation; one-time backfill SQL;
#     null-safe `or 0` as a stopgap only) and when this applies (SCS iterations on an
#     already-seeded db like basic_demo, not fresh empty-schema projects).
#   1.0.21 (Jul 2026) - Documented Rule.constraint's `calling=` parameter (was already accepted by
#     the method signature but silently dropped in the return Constraint(...) call - now wired
#     through). Added new "Insert-Only Constraints (Grandfather Clauses)" section: a Codespaces
#     session's AI assistant correctly diagnosed that a child-side Rule.constraint referencing a
#     parent count re-validates ALL pre-existing sibling rows when the count changes (documented,
#     correct cascade behavior) - but never discovered Rule.constraint(calling=...) or
#     logic_row.is_inserted(), so it fell back to a manual Rule.row_event + raised
#     ConstraintException instead, losing native constraint semantics (HTTP 400 became 500).
#     Documents the better pattern: put the constraint on the PARENT, gated on
#     `row.count_attr > old_row.count_attr` (a child was just added this transaction) - avoids
#     touching the child class or needing is_inserted() at all, and generalizes past 0->1 to any
#     n->n+1 increase. See struggles.md (build_and_test/genai-logic) for the original transcript.
#     Also added "ADJUSTMENT ASSUMES THE STARTING VALUE IS ALREADY CORRECT" caveat: Rule.sum/count
#     are delta adjustments (current_count + 1), not recomputations - if the stored aggregate is
#     already wrong (bad migration, manual SQL edit, bulk import bypassing the rule engine), an
#     adjustment carries the error forward rather than fixing it, and there is no built-in
#     repair/resync mechanism. Directly relevant to the new section above, whose
#     row.count > old_row.count comparison presumes the count was correct going in.
#   1.0.20 (Jul 2026) - Corrected/completed DEPENDENCY TRACKING section per LogicBank's own
#     dependency-scanning.md analysis (org_git/LogicBank/system/LogicBank-Internal-Dev/):
#     calling= functions ARE scanned by parse_dependencies() exactly like as_expression lambdas
#     (inspect.getsource() + token scan) - this was already correctly documented (items 1-3), not
#     a gap. Added item 4: old_row.<attr> references are NEVER tracked as dependencies (only
#     row.<attr> is), regardless of expression form - a real, previously undocumented gap. Also
#     tightened health_check.md's "Broken dependency tracking" demerit wording to attribute the
#     failure to the textual/shallow scan (helper delegation), not to calling= itself.
#   1.0.19 (Jun 2026) - Added guidance: after an early_row_event sets an FK column, do not read
#     the FK's relationship attribute later in the same transaction (e.g. row.customs_office) -
#     query the lookup table directly via session.query(...).get(fk_value) instead. The
#     relationship is not guaranteed fresh within the same flush that just set the FK, so a
#     downstream calling= function can silently see None/stale data and skip a reasons-list
#     check even though the FK column itself is correct. Found via demo_customs_clvs rebuild:
#     a non-CLVS-designated office (clvs_release=0) was incorrectly derived as eligible because
#     row.customs_office evaluated None right after _set_customs_office's early_row_event set
#     customs_office_id.
#   1.0.18 (Jun 2026) - Closed gap in PARENT FLAGS vs CHILD COUNTS section: when a child's own
#     flag column (e.g. is_controlled) is derived from a lookup, it must be set via
#     Rule.early_row_event, not Rule.row_event/commit_row_event - otherwise Rule.count's where=
#     evaluates against the column's stale default. Found via demo_customs_clvs correction
#     (Wynford); the example already existed but never specified which event type to use.
#   1.0.17 (Jun 2026) - Documented child_role_name on Rule.sum/count/copy (LogicBank 1.31.04) -
#     required to disambiguate 2+ relationships between the same parent/child classes. See
#     "CRITICAL — child_role_name REQUIRED..." section and LogicBank's
#     system/LogicBank-Internal-Dev/multi-relationship-bug.md for the underlying fix.
---

=============================================================================
💎 CORE PRINCIPLE: Path-Independent Rules = Automatic Reuse
=============================================================================

**What you're really doing:** Distilling path-independent rules from path-dependent logic.

**Path-dependent (procedural):** Separate code for each execution path
- Add item → recalc amounts
- Change quantity → recalc amounts  
- Change customer → adjust both balances
- Ship order → adjust balance
- Delete item → recalc amounts

**Path-independent (declarative):** ONE rule works for ALL paths
```python
Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)
```

**Automatic reuse over use cases:** Whereas reuse is typically a high-order design skill, declarative rules provide *automatic reuse* - write the relationship once, it works for insert/update/delete/parent changes. No use case explosion.

=============================================================================

Here is the simplified API for LogicBank:

PREREQUISITE: For general patterns (event handler signatures, logging, request pattern, anti-patterns),
see docs/context/logic_bank_patterns.md

=============================================================================
🗂️ CRITICAL: Directory Structure = Requirements Traceability
=============================================================================

**Three levels: process > use case > requirement** (> rule). Each level that the prompt names becomes a directory
or a file; a level it does not name is left out, never invented.

| Level | What it is | Becomes | Example |
|---|---|---|---|
| **Process** (business process) | a business area with its own use cases: order to cash, HR, payroll, procurement | directory `logic/logic_discovery/<process>/` | `hr/` |
| **Use case** | something a user does in one sitting (it may span screens, even transactions, but feels like one thing): place order, hire employee | directory `.../<use_case>/` | `hr/hire_employee/` |
| **Requirement** | one business policy, usually a colon-terminated phrase | file `<requirement>.py` | `hr/hire_employee/check_eligibility.py` |
| **Rule** | the executable declaration that implements it (not the analyst's "business rule", which is the requirement) | a line in that file | `Rule.sum(...)` |

**Pattern Recognition:**
- A **process** is named by any of these words, used as a heading or a label: *process*, *business process*,
  *subsystem*, *system*, *module*, *application area*, *functional area*, *domain*, *department* — for example
  "HR process:", "Process: Order to Cash", "Payroll module", "Subsystem: Procurement", a heading "## HR" that groups
  several use cases. Also: requirements that clearly belong to different business areas (orders and HR in one prompt)
  each get their process directory, named for the area.
- Context phrases ("When X", "For Y", "On Z") → use case directory: .../x/
- After context, each colon-terminated phrase → file: phrase.py
- Prefixes like "Use case:", "Requirement:" are optional (just noise words)
- No context phrase → single file (flat structure OK)
- **Existing project:** if `logic/logic_discovery/` already has process directories, put a new use case under the
  matching process; create a new process directory only for a new business area.

**Naming:** Convert to snake_case, remove articles; drop the level word itself
- "HR process" / "HR subsystem" / "Module: HR" → hr/
- "Order to Cash process" → order_to_cash/
- "When Placing Orders" / "On Placing Orders" → place_order/
- "Check Credit:" → check_credit.py
- "Use case: App Integration:" → app_integration.py

**Requirements Traceability:** File structure provides direct link from use case to implementation
```
Prompt: "On Placing Orders, Check Credit: ..."
Result: logic/logic_discovery/place_order/check_credit.py
Trace:  Use Case Name → File Path → Rules → Logic Report
```

**Requirements files are flat, named after the logic file** (see the paragraph after the examples). The process and use
case levels come from the logic folders: the Requirements Traceability Report reads them from
`logic/logic_discovery/order_to_cash/place_order/check_credit.py`, so `docs/requirements/check_credit/requirements.md`
needs no folders of its own. A process folder, `docs/requirements/<process>/`, holds only process-level files (for
example its `walkthrough.md`), never a `requirements.md`.

**Examples:**
```
Prompt: "When Placing Orders, Check Credit: ... App Integration: ..."
Result: logic/logic_discovery/place_order/{__init__.py, check_credit.py, app_integration.py}

Prompt: "For Customer Management, Validate Credit: ... Calculate Loyalty: ..."
Result: logic/logic_discovery/customer_management/{__init__.py, validate_credit.py, calculate_loyalty.py}

Prompt: "Check Credit: ..." (no context)
Result: logic/logic_discovery/check_credit.py (flat)

Prompt: "Order to Cash process. On Placing Orders, Check Credit: ...
         HR process. On Hiring, Check Eligibility: ... On Termination, Final Pay: ..."
Result: logic/logic_discovery/order_to_cash/place_order/check_credit.py
        logic/logic_discovery/hr/hiring/check_eligibility.py
        logic/logic_discovery/hr/termination/final_pay.py
        (an __init__.py in each directory)
```

The per-requirement `docs/requirements/<name>/requirements.md` is named after the LOGIC FILE, flat, whatever the depth:
`logic/logic_discovery/order_to_cash/place_order/check_credit.py` → `docs/requirements/check_credit/requirements.md`
(not `place_order/`: the use case's directory holds several files). The diagram and report tools find it by the logic
file's name.

=============================================================================

Translate the user prompt into a series of calls to Rule methods, described here.

Do not generate import statements.

If you create sum, count or formula LogicBank rules, you MUST create a corresponding column in the data model.

Use only the methods provided below.

IMPORTANT: Keep it simple! Use the built-in Rule methods with their parameters (like if_condition) rather than creating custom functions. The Rule methods are designed to handle common patterns directly.

CRITICAL - DEPENDENCY TRACKING: LogicBank scans the expression body for `row.<attr>` references to build its dependency graph and determine when rules must re-fire. This applies to ALL expression forms — lambdas (`as_expression=`, `as_condition=`, `where=`) AND named calling functions (`calling=`). LB scans the actual function/lambda body directly. This means:
  1. ALL row attribute references must appear directly in the lambda or calling function body —
     not hidden inside helper functions called from there.
     ❌ WRONG:  as_expression=lambda row: _my_helper(row)          # LB sees zero dependencies
     ❌ WRONG:  calling=my_func  where my_func calls _helper(row)  # LB sees only my_func's body
     ✅ CORRECT: as_expression=lambda row: row.qty * row.unit_price  # LB sees qty, unit_price
     ✅ CORRECT: calling function that directly references row.attr1, row.attr2, etc.
  2. For complex logic with intermediate working values, create them as ACTUAL MODEL ATTRIBUTES
     with their own Rule.formula declarations. This makes the value inspectable AND gives LB
     a proper dependency chain between attributes.
     Example: instead of a helper that tests proof acceptability, add a `steel_proof_acceptable`
     Column to the model and derive it with Rule.formula — then reference `row.steel_proof_acceptable`
     in the downstream rule.
  3. Parent attribute references (row.parent.attr) ARE supported in lambdas and calling functions —
     LB tracks cross-table dependencies correctly when the reference appears in the scanned body.
     ⚠️ For a change in the PARENT to re-derive the child (cascade), write the reference bare, set off by spaces:
     `lambda row: row.c_orderline.line_total` cascades; `lambda row: D(row.c_orderline.line_total)` does NOT (the
     cascade scanner does not look inside calls), so the child goes stale when the parent changes, with no error.
     If the value needs converting, do it in a formula on the parent column, not around the reference. A
     reference inside a call is right only for a snapshot (eg an allocation amount fixed when it is made).
     REAL CASE (an ERP modernization, Nov 2026): `taxbaseamt = D(row.c_orderline.line_total)` did not follow line
     changes; the bare reference did.
     The parent's own rules on what the cascade adjusts (a formula or constraint reading the parent's sum, the
     grandparent's sums and counts) run too, from LogicBank 1.34.11. Before it, they kept stale values with no error
     (LogicBank issue #40): require LogicBank >= 1.34.11 rather than working around it.
  4. `old_row.<attr>` references are NEVER tracked as dependencies, even when they appear directly
     in the scanned body (unlike `row.<attr>`, which is tracked whether it's in a lambda or a
     calling= function). If a rule's *only* reference to an attribute is via `old_row.X` — no
     `row.X` anywhere in the same function — the dependency graph does not know this rule depends
     on `X`, which can affect pruning/ordering decisions.
     ❌ RISK: `def f(row, old_row, logic_row): return row.qty - old_row.qty`  — only `qty` (via `row.qty`)
        is tracked; if a hypothetical rule referenced `old_row.other_attr` with no `row.other_attr`
        anywhere in the body, that dependency would be invisible.
     ✅ SAFE: ensure every attribute the rule's correctness depends on also appears at least once
        as `row.<attr>` in the same function body — even a no-op reference is enough to register
        the dependency.

CRITICAL - HOW TO WIRE A FUNCTION INTO A RULE:

  When your logic needs more than one line, write a function and wire it with `calling=`:

  ```python
  def my_func(row, old_row, logic_row):
      return row.qty * row.unit_price   # reference row.attr DIRECTLY here
  Rule.formula(derive=models.Item.amount, calling=my_func)
  ```

  Use `as_expression=` for an inline lambda whose `row.<attr>` references are all in the lambda itself:
  ```python
  Rule.formula(derive=models.Item.amount, as_expression=lambda row: row.qty * row.unit_price)
  ```

  PREFER ONE LINE FOR ARITHMETIC, EVEN MONEY ARITHMETIC: a value helper is fine inside the lambda, as long as it
  receives values (`D(row.price)`), never `row` itself (`my_func(row)` hides the references: see BROKEN below).
  Then the logic diagram, the report and the logic log show the actual expression, not a function name and a
  docstring paraphrase, and there is no docstring to drift from the code:
  ```python
  def D(value) -> Decimal:
      """Any numeric value (Decimal from the database, float or int from the API, None) as a Decimal."""
      return Decimal(str(value or 0))

  def round2(value: Decimal) -> Decimal:
      """Rounded to cents, half up."""
      return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

  Rule.formula(derive=models.Item.amount, as_expression=lambda row: round2(D(row.quantity) * D(row.unit_price)))
  Rule.formula(derive=models.OrderTax.taxamt,
               as_expression=lambda row: round2(D(row.taxbaseamt) * D(row.rate) / 100) if row.doctaxamount == 'D' else D(row.linetaxamt))
  ```
  `D()` is needed, not decoration: a value PATCHed through the API arrives as a float, and Decimal x float raises.
  Use `calling=` only when the logic needs a lookup or more than one statement.
  A list of reasons is not such a case (see REASONS below). A conditional expression (`'Y' if ... else 'N'`) is one line, not a branch:
  a flag or status derived from other columns is a lambda. Neighbouring `calling=` functions are no reason to add
  another, and a requirement tag goes on the rule line as a comment (`# R23`), not in a docstring.
  REAL CASE (an ERP modernization, Nov 2026): four money formulas were written as `calling=` functions only because the
  Decimal conversions made them multi-line; as one-line rules the diagram showed `taxamt = round2(round2(D(taxbaseamt))
  * D(rate) / 100)` instead of `taxamt = _line_tax_amount(row)`, and the file shrank from 113 to 90 lines. A later
  process of the same build wrote `ispaid` (`'Y' if completed and nothing outstanding else 'N'`) as a function,
  following an example here that then used `calling=` for a one-line flag.

  These two forms are equivalent. Every other form is wrong:
  ```python
  # BROKEN — looks right, silently never re-fires:
  Rule.formula(derive=models.Item.amount, as_expression=lambda row: my_func(row))
  ```
  LB scans the lambda body `my_func(row)` and finds zero `row.attr` references,
  so it never knows to re-fire the rule when qty or unit_price change.

  ✅ CORRECT — REASONS: why something is not allowed, or not eligible. Never a function that appends to a list. Ask one
  question: does the ROW need to carry the reasons (a screen, a report or a status shows them before the user acts)?

  **Yes: a formula per reason, and one that joins them.** Each reason is a stored column (add it in Phase 1, default '',
  existing rows backfilled), so it can be read, tested and traced on its own:
  ```python
  Rule.formula(derive=models.Order.block_approval, as_expression=lambda row: 'Not approved. ' if row.customer_approved != 'Y' else '')
  Rule.formula(derive=models.Order.block_credit, as_expression=lambda row: 'Over the credit limit. ' if row.amount_total > row.credit_limit else '')
  Rule.formula(derive=models.Order.block_items, as_expression=lambda row: 'Has restricted items. ' if row.restricted_item_count > 0 else '')
  Rule.formula(derive=models.Order.block_reason, as_expression=lambda row: row.block_approval + row.block_credit + row.block_items)
  Rule.formula(derive=models.Order.eligible, as_expression=lambda row: 'N' if row.block_reason else 'Y')
  Rule.constraint(validate=models.Order, when_condition=submitting, as_condition=lambda row: not row.block_reason, error_msg="Cannot submit: {row.block_reason}")
  ```
  - Put the separator in each reason's text, so joining is a plain `+`. Every reason returns '' (never None) when it does not apply.
  - Messages of which only ONE can apply (complete / pending / missing) are one formula with a conditional expression, not three.
  - A reason that applies only when another does not reads that column: `... if row.x and not row.block_approval else ''`.
  - The constraint on the joined reason already reports them all: it needs no `collect`.

  **No: a constraint per reason, with `collect=True`** (see `Rule.constraint`): every failure is reported at once, with no new columns.

  REAL CASE (a customs modernization, Dec 2026): a 30-line `calling=` function built seven reasons, following an earlier
  version of this section. As seven one-line formulas, the log and the traceability report show which reason fired.

CRITICAL — DOCSTRING ON EVERY calling= FUNCTION:
  Every function wired via calling= MUST have a one-line docstring summarising what it derives.
  The first line is used in logic flow diagrams and vital-signs reports — make it count.

  Format: """Derive <column>: <brief plain-English description of the value and key conditions>."""

  ✅ CORRECT:
  ```python
  def _clvs_eligible(row, old_row, logic_row):
      """Derive clvs_eligible: 1 if shipment meets all CLVS criteria, else 0."""
      ...

  def _duty_rate(row, old_row, logic_row):
      """Derive duty_rate: the tariff in effect on the ship date for the item's HS code and origin."""
      ...
  ```

  ❌ WRONG — no docstring:
  ```python
  def _clvs_eligible(row, old_row, logic_row):
      if row.service_type_cd != CLVS_SERVICE_TYPE:
          return 0
  ```

  WHY: Without a docstring the logic flow diagram shows only the function name.
  With one it shows: `clvs_eligible = _clvs_eligible(row) — "1 if shipment meets all CLVS criteria"`
  Developers reading the diagram immediately understand intent without opening the file.

CRITICAL — A VALUE SET IN A COMMIT EVENT DOES NOT UPDATE WHAT READS IT.
  commit_row_event runs after Row Logic: the formulas, sums, counts and constraints of the transaction have already
  run, and they do not run again for what the commit event sets. A column it sets is saved, but every rule that reads
  that column keeps the value it computed before: a stored derivation is stale, a parent sum misses it, a constraint
  never sees it. No error, just wrong data.

  - Set a value the rules read in Row Logic (early_row_event, or a formula) whenever you can. Use a commit event only
    when the value must come after every check has passed (an outside service that issues a number, a message to send).
  - Before deciding it must be late, ask what an early value would cost. Often only a wasted number on a refused save,
    which the legacy may already accept.
  - If it must be late and a rule reads it: set the dependent values in the same event (call the formula's own calling=
    function rather than copying its logic), and list it as 🔴 in ad-libs.md, naming each rule that would be stale.

  REAL CASE (an IID modernization, Dec 2026): a commit event set the shipment's transaction number from an outside
  service, after every check. A formula reads that number to say "the IID already exists"; it stayed empty, so the grid
  showed the shipment as still eligible. The build re-applied the formula's function in the event and flagged it.

CRITICAL — DOCSTRING ON EVERY EVENT (early_row_event, row_event, commit_row_event,
after_flush_row_event) — SAME REQUIREMENT AS calling= FUNCTIONS, STATED SEPARATELY
BECAUSE EVENTS ARE EASY TO MISS:
  Every function wired via Rule.early_row_event / Rule.row_event / Rule.commit_row_event /
  Rule.after_flush_row_event MUST have a docstring naming, at minimum:
    1. The object (class/table) it acts on
    2. Its purpose — what it looks up, sets, or triggers, and why

  Format: """<ClassName> event: <what it looks up/sets/triggers and why>."""

  ✅ CORRECT:
  ```python
  def _match_controlled_goods(row, old_row, logic_row):
      """ShipmentCommodity event: looks up ControlledRegulatedGood by HS-code prefix and
      sets controlled_regulated_goods_id (FK) before Rule.count aggregates it on Shipment."""
      ...
  Rule.early_row_event(on_class=models.ShipmentCommodity, calling=_match_controlled_goods)
  ```

  ❌ WRONG — no docstring, or a docstring that doesn't say what/why:
  ```python
  def _match_controlled_goods(row, old_row, logic_row):
      # sets the FK
      ...
  Rule.early_row_event(on_class=models.ShipmentCommodity, calling=_match_controlled_goods)
  ```

  WHY THIS MATTERS MORE FOR EVENTS THAN FORMULAS: a `Rule.formula` is self-describing in
  one sense — its `derive=` parameter already names the column it produces, so even an
  undocumented formula is locatable from "which rule sets column X?" An event has no such
  anchor: nothing points from "which event sets ShipmentCommodity.controlled_regulated_goods_id?"
  back to the function unless the docstring says so. This makes events the most likely place
  for a required derivation to go silently missing — a second, parallel event that SHOULD
  exist (e.g. a lookup that should set a second flag/FK) has nothing forcing its own existence
  to be checked, unlike a formula, which fails loudly (`LBActivateException: Missing Attrs`)
  when a column it needs doesn't exist. A one-line docstring stating the object and purpose is
  the cheapest available check: reading the list of event docstrings in a logic file makes it
  obvious which requirement clauses have a matching event and which don't. Confirmed real case
  (customs_demo_clvs, Aug 2026): a requirement stated two parallel eligibility clauses —
  "no prohibited commodity lines (ShipmentCommodity.is_prohibited)" and "no controlled/regulated
  goods (lookup by HS code)". The AI wrote the early_row_event for the second clause correctly,
  but never wrote one for the first — `is_prohibited` was declared as a Rule.count `where=`
  target with nothing ever setting it, permanently stuck at its column default. Docstring
  discipline alone wouldn't have written the missing event, but a mandatory "object + purpose"
  docstring on every event makes the existing/missing pattern visible at a glance when
  reviewing a logic file — an undocumented or absent event for a stated requirement clause is
  a visible gap, not a silent one.

CRITICAL — THE SAME DOCSTRING RULE COVERS EVERY OTHER "ACTION" FUNCTION, NOT JUST calling= AND EVENTS:
  The two rules above name Rule.formula/Rule.constraint calling= functions and the four event
  types. They are one rule, not two special cases: ANY function you write that a Rule.*,
  Allocate, or an integration discovery file calls gets a one-line docstring, first line in
  the form  """<Object> <kind>: <what it does and why>."""  where <kind> is one of:

    kind                  | what it is                                          | example first line
    ----------------------|-----------------------------------------------------|----------------------------------
    formula               | calling= on Rule.formula/Rule.constraint            | Derive clvs_eligible: ...
    event                 | any of the 4 Rule.*_row_event types                 | ShipmentCommodity event: ...
    allocator             | Allocate while_calling_allocator= callback          | Allocator: ...
    recipients            | Allocate recipients= function                       | Recipients: ...
    publish handler       | function a row event calls to send a Kafka message  | Order publish: ...
    subscribe handler     | register(bus) / topic handler in kafka_subscribe_discovery/ | Kafka subscribe order_b2b: ...
    mapper                | RowDictMapper / EaiPublishMapper / parse() helper   | Order mapper: ...
    API service           | class or function exposed by api_discovery/         | API service OrderB2B: ...

  Why every kind, not only the two above: the Behave Logic Report and the logic diagram read
  the FIRST docstring line to describe the rule or message flow to a human (an auditor, a
  reviewer) who will not open the code. A function with no docstring shows up there as a bare
  function name, which is exactly the "nobody knows what the code does" state the report exists
  to prevent. Integration code is the most common place this is missed, because it feels like
  plumbing rather than "a rule".

  ✅ CORRECT:
  ```python
  def _audit_credit_change(row, old_row, logic_row):
      """Customer event: writes a CreditAudit row when the credit limit changes, with the old and
      new limits and the user who changed it."""
      ...

  def allocate_charge_to_dept(allocation_logic_row, provider_logic_row) -> bool:
      """Allocator: creates one department allocation per project funding line, sized by the
      line's percent of the charge amount (Level 1 of the charge cascade)."""
      ...

  def funding_lines_for_charge(provider):
      """Recipients: the project funding lines that apply to this charge's project."""
      ...
  ```

  ❌ WRONG — an action function with no docstring (the rule ties to it, but a reader cannot tell what it does):
  ```python
  def _audit_credit_change(row, old_row, logic_row):
      if row.credit_limit != old_row.credit_limit:
          ...
  ```

  What does NOT need one: lambdas passed as where=, as_condition=, as_expression= (a lambda
  cannot carry a docstring — the logic file's own docstring, which is the verbatim requirement
  text, is what describes those rules), and trivial private helpers called only from a function
  that already has a docstring. The test: "would a reader of the Behave Logic Report or the logic
  diagram see this function's name and have to open the code to learn what it does?" If yes, it
  needs the docstring.

  Docstring content: describe WHAT it does and WHY, in plain English. This is a different thing
  from the logic FILE's module docstring (next section), which holds only the verbatim
  requirement text. Function docstrings are the one place implementation intent belongs.

CRITICAL — ONE VALUE PER FORMULA:
  A Rule.formula calling function must return exactly one value — the column named in derive=.
  Setting other row attributes as side-effects inside the function is WRONG:

  ❌ WRONG — side-effect assignment to a second column inside one formula:
  ```python
  def _compute_clvs(row, old_row, logic_row):
      reasons = []
      if float(row.local_customs_value_amt) > 3300:
          reasons.append("value exceeds threshold")
      row.clvs_reason = ", ".join(reasons)   # ← WRONG: side-effect, not tracked by LB
      row.clvs_eligible = 1 if not reasons else 0
      return row.clvs_eligible               # ← only clvs_eligible re-fires; clvs_reason is silently stale

  Rule.formula(derive=models.Shipment.clvs_eligible, calling=_compute_clvs)
  # clvs_reason is never re-derived when inputs change — LogicBank does not know about it
  ```

  (See also: "DETAIL VALUE + DERIVED FLAG" further below — the general form of the ✅ BEST
  pattern immediately following this note.)

  ✅ BEST — one Rule.formula per derived column, PREFER 1 LEVEL (no shared helper at all):
  Real 2-level splits (a helper called from 2+ rule functions) are rare. Before writing a
  helper, check whether one of the two derived columns can just be a formula over the OTHER
  derived column — this is usually possible when one value is a detail (a reason string, a
  computed amount) and the other is a status/flag summarizing it:
  ```python
  Rule.formula(derive=models.Shipment.block_value, as_expression=lambda row: 'Value exceeds threshold. ' if D(row.local_customs_value_amt) > 3300 else '')
  Rule.formula(derive=models.Shipment.block_goods, as_expression=lambda row: 'Has prohibited lines. ' if row.prohibited_commodity_count > 0 else '')
  Rule.formula(derive=models.Shipment.clvs_reason, as_expression=lambda row: row.block_value + row.block_goods)
  Rule.formula(derive=models.Shipment.clvs_eligible, as_expression=lambda row: 0 if row.clvs_reason else 1)
  ```
  No function, no helper, no anchor tuple: every rule reads real, scannable columns. This is the
  preferred shape whenever it fits — reach for it first (REASONS, above).

  ⚠️ FALLBACK ONLY — a shared helper genuinely called from 2+ independent rule functions
  (not decomposable into "one derives from the other"; reasons always are, so they never need it): every calling function that delegates
  to the helper needs a manually-maintained dependency-anchor tuple, since LB does not scan
  into helpers:
  ```python
  def _duty_rate(row, old_row, logic_row):
      """Derive duty_rate: the tariff in effect on the ship date for the item's HS code and origin."""
      # Dependency anchor — LB scans this function's own body only; _find_tariff() holds the
      # real reads. Keep this list in sync with every attribute read inside _find_tariff().
      _ = row.hs_code, row.origin_country, row.ship_date
      return _find_tariff(row, logic_row).rate

  def _duty_basis(row, old_row, logic_row):
      """Derive duty_basis: the legal basis of the tariff in effect (statute or order)."""
      _ = row.hs_code, row.origin_country, row.ship_date
      return _find_tariff(row, logic_row).basis

  Rule.formula(derive=models.Item.duty_rate,  calling=_duty_rate)
  Rule.formula(derive=models.Item.duty_basis, calling=_duty_basis)
  ```
  Before writing this shape, confirm the helper truly can't be collapsed into the "derive one
  from the other" form above — that form needs zero anchors and is almost always available
  when the two values are a detail/flag pair.

  ❌ WRONG — shared helper called from as_expression: LB sees zero dependencies on BOTH rules:
  ```python
  def _find_tariff(row): ...      # helper — LB does NOT scan this
  Rule.formula(derive=models.Item.duty_rate,
               as_expression=lambda row: _find_tariff(row).rate)       # LB sees no column references
  Rule.formula(derive=models.Item.duty_basis,
               as_expression=lambda row: _find_tariff(row).basis)      # LB sees no column references
  ```

CRITICAL - DOCSTRINGS: COPY THE REQUIREMENT, NOTHING ELSE:
  The docstring for a logic file must contain ONLY the requirement text, copied verbatim.
  Do NOT add anything beyond the requirement — no field mappings, no implementation notes,
  no "Uses early_row_event", no "on every insert", no numbered eligibility conditions,
  no restatement or paraphrase of the requirement in your own words.

  Why: anything you add becomes a spec you then code to. Wrong additions cause wrong rules:
  - "Uses early_row_event" → you write an event instead of Rule.formula
  - "dang_goods_cd blank/null" → you check a parent flag instead of Rule.count on child table
  - "on every insert" → you write an event instead of a reactive formula

  ✅ CORRECT docstring — requirement text only:
  ```python
  """
  Scenario: Shipment at or below the LVS threshold is eligible
    Given a shipment imported by an authorized CLVS courier
    ...
  """
  ```

  ❌ WRONG docstring — adds implementation notes that drive incorrect code:
  ```python
  """
  Sets clvs_eligible on every insert.
  Eligibility conditions:
    1. service_type_cd in CLVS_SERVICE_TYPES   ← invented field mapping
    2. dang_goods_cd blank/null                 ← wrong: should be Rule.count on child table
  Uses early_row_event so values are set before formula/constraint rules.  ← wrong rule type
  """
  ```

  ❌ ALSO WRONG — looks neutral but smuggles field mappings into the docstring:
  ```python
  """
  Rules derived from CLVS program requirements (Canada Customs):
    - Duty value must not exceed CAD $3,300
    - No prohibited commodity lines
    - Shipment must be destined for Canada (dest_loc_cntry_cd = 'CA')   ← now you'll hardcode this
    - Carrier must be designated CLVS courier (service_type_cd = '04')  ← and this
  """
  ```
  Any restatement or paraphrase — even a neutral-looking summary — violates this rule.
  The requirement text already contains everything needed. Copy it verbatim; add nothing.

CRITICAL — RULE NAMES (LogicBank >= 1.34.06): every rule has a name, <Table>.<name>, and requirements refer to
rules by it.
  - Derivations (sum, count, formula, copy) are named by the column they derive: `Order.amount_total`. Nothing to add.
  - Constraints and events: ALWAYS pass `name=`, a short snake_case name for what the rule does, unique on its table:
        Rule.constraint(validate=models.Customer, as_condition=lambda row: row.balance <= row.credit_limit,
                        error_msg="balance ({row.balance}) exceeds credit ({row.credit_limit})", name="credit_limit_check")
        Rule.after_flush_row_event(on_class=models.Order, calling=..., when_condition=..., name="shipping_publish")
    Qualified, these are `Customer.credit_limit_check` and `Order.shipping_publish`. Without name=, a rule with a
    calling function is named after it, and a lambda has no name; a duplicate name= on one table stops the server.
    The name appears in the logic log ("Constraint Failure (Customer.credit_limit_check): ...").
  - Choose names that read as the requirement does (credit_limit_check, not constraint_1): other requirements
    refer to them, and reviewers see them in the log and the report.

CRITICAL: Keep simple rules on ONE LINE (no exceptions). Goal: Visual scannability - see rule count at a glance.

✅ CORRECT - One rule per line:
    Rule.sum(derive=Customer.balance, as_sum_of=Order.amount_total, where=lambda row: row.date_shipped is None)
    Rule.constraint(validate=Customer, as_condition=lambda row: row.balance <= row.credit_limit, error_msg="balance exceeds credit")
    Rule.formula(derive=Item.amount, as_expression=lambda row: row.quantity * row.unit_price)

❌ WRONG - Don't split simple rules:
    Rule.sum(
        derive=Customer.balance,
        as_sum_of=Order.amount_total
    )


class Rule:
    """ Invoke these functions to declare rules """

    @staticmethod
    def sum(derive: Column, as_sum_of: any, where: any = None, child_role_name: str = "", insert_parent: bool=False):
        """
        Derive parent column as sum of designated child column, optional where

        Example
            Prompt
                Customer.Balance = Sum(Order.amount_total where date_shipped is null)
            Response
                Rule.sum(derive=Customer.Balance, as_sum_of=Order.AmountTotal,
                    where=lambda row: row.ShippedDate is None)

        Args:
            derive: name of parent <class.attribute> being derived
            as_sum_of: name of child <class.attribute> being summed
            where: optional where clause, designates which child rows are summed.  All referenced columns must be part of the data model - create columns in the data model as required.  Do not repeat the foreign key / primary key mappings, and use only attributes from the child table.
            child_role_name: REQUIRED if the parent and child classes are related by 2+ relationships (e.g. Employee.works_for_dept and Employee.on_loan_dept, both pointing at Department) - names the relationship this sum follows: the child's relationship attribute (e.g. "works_for_dept") or the parent's collection name (e.g. "EmployeeWorksForList"); both work from LogicBank 1.34.10 (before it, only the collection name: see "child_role_name REQUIRED" below). Omit only when there is exactly one relationship between the two classes - LogicBank raises "Ambiguous Relationship" if omitted and 2+ exist.
            insert_parent: create parent if it does not exist.  Do not use unless directly requested.
        """
        return Sum(derive, as_sum_of, where, child_role_name, insert_parent)


    @staticmethod
    def count(derive: Column, as_count_of: object, where: any = None, child_role_name: str = "", insert_parent: bool=False):
        """
        Derive parent column as count of designated child rows

        Example
            Prompt
                Customer.UnPaidOrders = count(Orders where ShippedDate is None)
            Response
                Rule.count(derive=Customer.UnPaidOrders, as_count_of=Order,
                    where=Lambda row: row.ShippedDate is None)

        Args:
            derive: name of parent <class.attribute> being derived
            as_count_of: name of child <class> being counted
            where: optional where clause, designates which child rows are counted.  All referenced columns must be part of the data model - create columns in the data model as required.  Do not repeat the foreign key / primary key mappings, and use only attributes from the child table.
            child_role_name: REQUIRED if the parent and child classes are related by 2+ relationships - see Rule.sum's child_role_name for the full explanation; same disambiguation rule applies here.
            insert_parent: create parent if it does not exist.  Do not use unless directly requested.
        """
        return Count(derive, as_count_of, where, child_role_name, insert_parent)


    @staticmethod
    def constraint(validate: object,
                   calling: Callable = None,
                   as_condition: any = None,
                   error_msg: str = "(error_msg not provided)",
                   error_attributes=None,
                   name: str = None,
                   when_condition: any = None,
                   collect: bool = False):
        """
        Constraints declare condition that must be true for all commits

        collect=True (LogicBank >= 1.36.00): record the failure and go on; the transaction then fails once, before
        Commit Logic and after-flush events, with every collected message (ConstraintException.failures). Use it when
        one save has several checks whose messages a user reads (a form, a submit), unless the requirement says to stop
        at the first problem. The requirement need not ask for it: log it as an ad-lib if it does not say.
        A check on a value that another check already refuses must allow it ("not a valid date" only when the format is
        right), or one mistake is reported twice.
        "At least one Item" (LogicBank >= 1.36.05): a constraint on the count, with collect=True. It fails when the
        Order is inserted, and is withdrawn as the Items adjust the count; if there are none, the save is refused before
        commit events (so before an outside call made in one). Do not add a when_condition: the later pass is then no
        longer the transition, and the failure stands; test the state in as_condition (row.status != 'S' or ...).
            Rule.count(derive=Order.item_count, as_count_of=Item)
            Rule.constraint(validate=Order, as_condition=lambda row: row.item_count > 0, error_msg="An Order needs an Item", collect=True)
        If the row must carry the reasons, use a formula per reason (REASONS).

        Example
            Prompt
                Customer.balance <= credit_limit
            Response  
                Rule.constraint(validate=Customer,
                                as_condition=lambda row: row.Balance <= row.CreditLimit,
                                error_msg="balance ({row.Balance}) exceeds credit ({row.CreditLimit})")

        Args:
            validate: name of mapped <class>
            as_condition: lambda, passed row (simple constraints).  All referenced columns must be part of the data model - create columns in the data model as required.  Also, conditions may not contain sum or count python functions - these must be used to declare additional columns and sum/count rules.
                Or passed (row, logic_row) (LogicBank >= 1.34.13) when the condition needs how THIS row changed:
                logic_row.old_row, logic_row.is_inserted() / is_updated() / is_deleted(),
                logic_row.are_attributes_changed([...]). Still one line, so prefer it to calling=:
                    as_condition=lambda row, logic_row: row.status == 'started' or not logic_row.are_attributes_changed([models.Order.notes])
                (a lock: notes change only while started). old_row values are not dependencies (only row. tokens are).
            calling: function, passed (row, old_row, logic_row) - use INSTEAD OF as_condition when the
                condition needs more than one statement or a lookup. Before LogicBank 1.34.13, as_condition's lambda
                received only `row`, so every old_row / is_inserted() check needed calling=; on an older LogicBank,
                still use calling=. See "Insert-Only Constraints (Grandfather Clauses)" below for the
                canonical use case.
            ⚠️ If this constraint's condition reads a relationship attribute that an
                early_row_event set the FK for earlier in the SAME transaction (e.g.
                row.project.project_funding_definition after an event set row.project_id),
                the relationship may not be refreshed yet - query the lookup table directly
                by the FK value instead. See the "after an early_row_event sets an FK column,
                do NOT read the FK's relationship attribute" section below - same risk applies
                to constraints, not just formulas/row_events.
            error_msg: string, with {row.attribute} replacements
            error_attributes: list of attributes
            name: the rule's name, unique on the class (eg, "credit_limit_check"); always pass it - see RULE NAMES
            when_condition: lambda, passed row (LogicBank >= 1.34.09) - a TRANSITION constraint: checked only on the
                change that makes when_condition True (it was False, or the row is new), not while it stays True,
                and not when a parent changes. Use it for the checks of an action: "an invoice cannot be completed
                without a payment method" is
                    on_completion = lambda row: row.docstatus == 'CO'
                    Rule.constraint(validate=models.Invoice, when_condition=on_completion,
                                    as_condition=lambda row: row.paymentmethod_id is not None,
                                    error_msg="The field payment method is mandatory", name="payment_method_check")
                NOT a calling= function that tests old_row in every check (`if not _completing(...): return True`).
                Rows that were completed before the rule existed are not re-checked when they change later.
                Transition constraints run after the row's other constraints. Same "was False, now True" meaning as
                after_flush_row_event's when_condition. early_row_event, row_event and commit_row_event take the same
                when_condition, for what an action does (lock the document on completion):
                    Rule.early_row_event(on_class=models.Invoice, when_condition=on_completion, calling=_lock_on_completion, name="lock_on_completion")
                and the function then has no guard of its own.
                FROM one state TO another (LogicBank >= 1.34.13): pass when_condition (row, logic_row) and write the edge;
                it is evaluated once and applies when True (the one-argument form sees only the new state):
                    Rule.constraint(validate=models.Order, when_condition=lambda row, logic_row: logic_row.is_updated() and logic_row.old_row.status == 'review' and row.status == 'submitted',
                                    as_condition=lambda row: row.approved_by is not None, error_msg="A reviewed Order needs an approver", name="review_needs_approver")
                The same two-argument form works on the events' when_condition and on after_flush_row_event's if_condition.

        """
        if error_attributes is None:
            error_attributes = []
        return Constraint(validate=validate, calling=calling, as_condition=as_condition,
                          error_attributes=error_attributes, error_msg=error_msg, name=name,
                          when_condition=when_condition)


    @staticmethod
    def commit_constraint(validate: object,
                          calling: Callable = None,
                          as_condition: any = None,
                          error_msg: str = "(error_msg not provided)",
                          error_attributes=None):
        """
        Same args as Rule.constraint, but checked once per row after the transaction's
        cascade has fully settled, not inline mid-cascade. Use for min-cardinality rules
        ("Order must have at least one Item") that Rule.constraint gets wrong: on Order's
        own insert, a plain Constraint checking row.item_count > 0 runs before its
        same-transaction Items are added, so item_count reads 0 - false negative.

        Example
            Rule.count(derive=Order.item_count, as_count_of=OrderDetail)
            Rule.commit_constraint(validate=Order,
                            as_condition=lambda row: row.item_count > 0,
                            error_msg="Order {row.Id} must have at least one item")

        Note: not run for rows deleted this transaction. Runs after flush - like
        Rule.after_flush_row_event, must not alter the row.

        WARNING: runs AFTER every commit_row_event. If a commit event calls an outside service
        (eg, to get a number), that call has been made by the time this refuses the save, and
        the rollback does not undo it. Tests still pass. In that case use Rule.constraint with
        collect=True (LogicBank >= 1.36.05, see Rule.constraint), which is checked before commit
        events. Do not repeat the check in the event.
        """
        if error_attributes is None:
            error_attributes = []
        return CommitConstraint(validate=validate, calling=calling, as_condition=as_condition,
                                error_attributes=error_attributes, error_msg=error_msg)


    @staticmethod
    def required(on: object, columns: list, any_of: list = None, when: any = None,
                 error_msg: str = None, zero_is_empty: list = None, name: str = None, collect: bool = True):
        """
        Required fields (LogicBank >= 1.36.00): one rule names EVERY empty column, not just the first.
        Empty is None or blank text (and 0, for the columns listed in zero_is_empty). when is a plain condition (row, or row and
        logic_row), checked on every change while it is True, so "required to submit" and "required when the
        country is US or CA" are each one rule. any_of: at least one of these must be filled. Deletes are skipped.
        collect defaults to True: with several required rules, the user sees all the missing fields at once.

        Example
            Prompt
                To submit, the Declaration needs an entry location and a declared value;
                a Party needs a postal code when its country is US or CA.
            Response
                Rule.required(on=Declaration, columns=[Declaration.entry_location, Declaration.declared_value],
                              when=lambda row: row.status == 'Submitted')
                Rule.required(on=Party, columns=[Party.postal_code],
                              when=lambda row: row.country in ('US', 'CA'))

        Always required, from the first insert: nullable=False in the schema (below). Required at a moment
        (submit, approve) or under a condition: Rule.required. Never a validation function that lists the gaps.
        Example: samples/data_modeling/demo_form_validation (logic/logic_discovery/declaration/submit.py)
        """


    @staticmethod
    def state(column: Column, action: str = None, transitions = None, conditions: dict = None, name: str = None):
        """
        Derives a state column from its old value and a requested action; the transitions are rows of a table (LogicBank >= 1.35.00).
        See "Work in Progress, then Actions" below for the schema, the rows, the buttons and the rules around it.

        Example
            Rule.state(column=Order.fulfillment_status, action="fulfillment_action", transitions=SysFulfillmentTransition,
                       conditions={"green": lambda row: row.green_quantity > 10})
        """


    @staticmethod
    def formula(derive: Column,
                as_expression: Callable = None,
                no_prune: bool = False,
                when_condition: any = None):
        """
        Formulas declare column value, based on current and parent rows

        With when_condition (LogicBank >= 1.35.02) the column is SET ON an event: the formula runs only on the change
        that makes when_condition True (it was False, or the row is new), and the column keeps its value otherwise.
        Use it for what happened when something happened: a date stamped, an approver recorded, a value fixed:
            Rule.formula(derive=Order.date_shipped, as_expression=lambda row: date.today(),
                         when_condition=lambda row: row.fulfillment_status == 'Shipped')
        Same when_condition as Rule.constraint and the events: (row), or (row, logic_row) stating the edge itself.

        Example
            Prompt
                Item.amount = quantity * unit_price
            Response
                Rule.formula(derive=OrderDetail.Amount,
                             as_expression=lambda row: row.UnitPrice * row.Quantity)

        Args:
            derive: <class.attribute> being derived
            as_expression: lambda, passed row (for syntax checking).  All referenced columns must be part of the data model - create columns in the data model as required.  Expressions may not contain sum or count python functions - these must be used to declare additional columns and sum/count rules.
            no_prune: disable pruning (rarely used, default False)
            when_condition: lambda, (row) or (row, logic_row): set the column only on the change that makes it True
        """
        return Formula(derive=derive,
                       as_expression=as_expression,
                       no_prune=no_prune, when_condition=when_condition)


    @staticmethod
    def copy(derive: Column, from_parent: any, child_role_name: str = ""):
        """
        Copy declares child column copied from parent column.

        Example:
            Prompt
                Store the Item.unit_price as a copy from Product.unit_price
            Response
                Rule.copy(derive=OrderDetail.UnitPrice, from_parent=Product.UnitPrice)

        Args:
            derive: <class.attribute> being copied into
            from_parent: <parent-class.attribute> source of copy; create this column in the parent if it does not already exist.
            child_role_name: REQUIRED if the parent and child classes are related by 2+ relationships - names the SQLAlchemy relationship attribute on the CHILD class to follow. See Rule.sum's child_role_name for the full explanation.
        """
        return Copy(derive=derive, from_parent=from_parent, child_role_name=child_role_name)


    @staticmethod
    def after_flush_row_event(on_class: object, calling: Callable = None,
                              if_condition: any = None,
                              when_condition: any = None,
                              with_args: dict = None,
                              name: str = None):
        """
        Events are triggered after database flush for integration (Kafka, etc.)
        
        IMPORTANT: Use this simple pattern - do NOT create custom functions unless absolutely necessary.
        Use if_condition / when_condition for conditional logic instead of writing custom event handlers.

        CHOOSE THE CONDITION BY WHAT THE REQUIREMENT MEANS:
            when_condition - fires ONCE, on the transition: the condition was False (or the row is new) and is True now.
                             Use for "when X becomes true", "once X", "on shipping", "when approved" - the usual intent
                             for a published message, an email or any one-time side effect.
            if_condition   - fires on EVERY commit of the row while the condition holds (a notes edit on a shipped
                             Order fires it again). Use only when each commit really should act.
            A bare "if X" in a requirement is ambiguous: prefer when_condition for a publish/notify event, and log the
            choice as a 🔴 ad-lib so the user can confirm the transition reading.
            "When X is set" is when_condition (`lambda row: row.date_shipped is not None`), with no guard in the
            function. Do not add "and again when the value changes": re-publishing when a set value changes to
            another value is a separate requirement, written as such ("when the ship date is set or changed"); only
            then write a calling= guard comparing old_row, and say so in the docstring.
            REAL CASE (basic_demo_eai, Nov 2026): "When date_shipped is set" was built as a calling= guard
            (`old_row is None or row.date_shipped != old_row.date_shipped`) that also re-published on a changed ship
            date, and flagged 🔴; the sample people copy then taught the guard instead of when_condition.
            Both lambdas must return a real bool (they are compared with == True / == False).

        Example:
            Prompt:
                Send the Order to Kafka topic 'order_shipping' when the date_shipped is not None
            Response:
                Rule.after_flush_row_event(on_class=Order, calling=kafka_producer.send_row_to_kafka,
                               when_condition=lambda row: row.date_shipped is not None,
                               with_args={"topic": "order_shipping", "deferred": True}, name="shipping_publish")
            Prompt (the message has a shape, message_formats/order_shipping.json, with a publish mapper):
                Send the Order to Kafka topic 'order_shipping' when the date_shipped is set, shaped as order_shipping.json
            Response (no wrapper function: the mapper goes in with_args):
                Rule.after_flush_row_event(on_class=models.Order, calling=kafka_producer.send_row_to_kafka,
                               when_condition=lambda row: row.date_shipped is not None,
                               with_args={"topic": "order_shipping", "mapper": order_shipping, "deferred": True}, name="shipping_publish")
                # order_shipping: the module in integration/kafka/kafka_publish_discovery/
            Prompt:
                Send the Product to Kafka topic 'ready_to_ship' if the is_complete is True
            Response:
                Rule.after_flush_row_event(on_class=Product, calling=kafka_producer.send_row_to_kafka,
                               if_condition=lambda row: row.is_complete is True,
                               with_args={"topic": "ready_to_ship", "deferred": True}, name="ready_publish")   # every commit while complete
            DEFERRED SEND ("deferred": True) is the default for a published message, asked for or not: this event runs
            before the commit, so an immediate send is lost if Kafka is down, and is out even if the commit fails. Needs a
            sys_outbox table; see integration/kafka/outbox.py and STEP 2.6 of .github/copilot-instructions.md.

        Args:
            on_class: The model class to watch for changes
            calling: Use kafka_producer.send_row_to_kafka for Kafka integration
            if_condition: Lambda function; execute calling on every commit while it is True
            when_condition: Lambda function; execute calling only when it was False (or the row is new) and is now True
            with_args: Dictionary with parameters like {"topic": "topic_name"}; for send_row_to_kafka, optionally
                       "mapper" (a kafka_publish_discovery module) for a shaped message, and "deferred": True
            name: the rule's name, unique on the class (eg, "shipping_publish"); always pass it - see RULE NAMES
        """


Expanded example:

    Prompt:
        1. Customer.balance <= credit_limit
        2. Customer.balance = Sum(Order.amount_total where date_shipped is null)
        3. Order.amount_total = Sum(Item.amount)
        4. Item.amount = quantity * unit_price
        5. Store the Item.unit_price as a copy from Product.unit_price

    Response:
        Rule.sum(derive=CustomerAccount.balance, as_sum_of=Order.amount_total, where=lambda row: row.date_shipped is None)
        Rule.sum(derive=Order.amount_total, as_sum_of=Item.amount)
        Rule.formula(derive=Item.amount, as_expression=lambda row: row.quantity * row.unit_price)
        Rule.copy(derive=Item.unit_price, from_parent=Product.unit_price)
        Rule.constraint(validate=CustomerAccount,
                        as_condition=lambda row: row.balance <= row.credit_limit,
                        error_msg="Customer balance ({row.balance}) exceeds credit limit ({row.credit_limit})")


Equivalent expanded example using informal syntax:

    Prompt:
        1. The Customer's balance is less than the credit limit
        2. The Customer's balance is the sum of the Order amount_total where date_shipped is null
        3. The Order's amount_total is the sum of the Item amount
        4. The Item amount is the quantity * unit_price
        5. The Item unit_price is copied from the Product unit_price

    Response is the same:
        Rule.sum(derive=CustomerAccount.balance, as_sum_of=Order.amount_total, where=lambda row: row.date_shipped is None)
        Rule.sum(derive=Order.amount_total, as_sum_of=Item.amount)
        Rule.formula(derive=Item.amount, as_expression=lambda row: row.quantity * row.unit_price)
        Rule.copy(derive=Item.unit_price, from_parent=Product.unit_price)
        Rule.constraint(validate=CustomerAccount,
                        as_condition=lambda row: row.balance <= row.credit_limit,
                        error_msg="Customer balance ({row.balance}) exceeds credit limit ({row.credit_limit})")

CRITICAL — BOUNDARY-OPERATOR CONVENTION for constraint prompt wording ("less than",
"at most", "cannot exceed", "must not exceed", "within the limit", etc.):

Note the example immediately above: the prompt says "is less than the credit limit"
(strict `<`), but the response uses `<=`. This is a DELIBERATE, STANDING convention,
not one example's stylistic choice — treat "less than X" / "under X" / "within X"
phrasing in a business-rule prompt as `<=` unless the prompt gives an EXACT boundary
value the rule must reject (e.g. "balance must never equal or exceed the limit" or
"strictly less than $1000" — language that explicitly calls out the boundary case).
Reason: business constraint language is rarely precise about the boundary itself — the
author's actual intent is almost always "don't go over the limit," and a value exactly
AT the limit is normally acceptable (spending your last available dollar of credit is
not spending over it). Defaulting to strict `<` on ordinary "less than" phrasing rejects
the boundary case the author almost certainly did not intend to reject.
    ✅ "balance is less than the credit limit"          → row.balance <= row.credit_limit
    ✅ "quantity must not exceed the available stock"    → row.quantity <= row.available_stock
    ✅ "cannot exceed 3300"                               → row.value <= 3300
    ❌ do NOT silently use strict `<` for any of the above
    ⚠️ Only use strict `<`/`>` when the prompt itself states the boundary is excluded
       — do not infer strictness from the English word "less"/"under" alone.
This applies to every `Rule.constraint`, not just the Check Credit example — same rule
for `Rule.commit_constraint` and any inline eligibility check with a numeric comparison.


PREFER Rule.sum/count OVER CODE — always reactive to child data changes

Whenever a requirement involves an aggregate over child rows (sum, count, any, none,
more than, at least), declare a Rule.sum or Rule.count column. Code that computes the
same value (session.query, len(list comprehension), sum(list comprehension)) produces
the right answer at insert time but silently goes stale when child rows are later
inserted, updated, or deleted. The rule re-fires automatically on every write path;
the code does not.

This applies everywhere the aggregate value is used:
  - as a constraint condition
  - as a formula input
  - as a condition inside a row_event reasons-list
  - as a flag derived from the aggregate

Intermediate sum/count values require a new column, with a LogicBank sum/count rule.  For example:

Prompt:
    The sum of the child value cannot exceed the parent limit

Response is to create 2 rules - a derivation and a constraint, as follows:
    First Rule to Create:
        Rule.sum(derive=Parent.value_total, as_sum_of=Child.value)
    And, be sure to create the second Rule:
        Rule.constraint(validate=Parent,
                    as_condition=lambda row: row.value_total <= row.limit,
                    error_msg="Parent value total ({row.value_total}) exceeds limit ({row.limit})")

Intermediate sum/count values also work for counts.  For example:

Prompt:
    A airplane cannot have more passengers than its seating capacity.

Response is to create 2 rules - a count derivation and a constraint, as follows:
    First Rule to Create:
        Rule.count(derive=Airplane.passenger_count, as_count_of=Passengers)
    And, be sure to create the second Rule:
        Rule.constraint(validate=Airplane,
                    as_condition=lambda row: row.passenger_count <= row.seating_capacity,
                    error_msg="Airplane value total ({row.passenger_count}) exceeds limit ({row.seating_capacity})")


Intermediate sums in formulas also require a new column, with a LogicBank sum rule.  For example:

Prompt:
    An Employees' skill summary is the sum of their Employee Skill ratings, plus 2 * years of service.

Response is to create 2 rules - a derivation and a constraint, as follows:
    First Rule to Create:
        Rule.sum(derive=Employee.skill_rating_total, as_sum_of=EmployeeSkill.rating)
    And, be sure to create the second Rule:
        Rule.Formula(derive=Employee.skill_summary, 
                    as_expression=lambda row: row.skill_rating_total + 2 * row.years_of_service)


Prompt:
    A student cannot be an honor student unless they have more than 2 service activities.

Response is to create 2 rules - a count derivation and a constraint, as follows:
    First Rule to Create:
        Rule.count(derive=Student.service_activity_count, as_count_of=Activities, where=lambda row: 'service' in row.name)
    And, be sure to create the second Rule:
        Rule.constraint(validate=Student,
                    as_condition=lambda row: row.is_honor_student and row.service_activity_count < 2,
                    error_msg="Honor Students must have at least 2 service activities")


For "more than" constraints, create columns with count rules:

Prompt: Reject Employees with more than 3 Felonies.

Response:
    First Rule is to create:
        Rule.count(derive=Employee.felony_count, as_count_of=Felonies)
    And, be sure to create the contraint rule:
        Rule.constraint(validate=Employee,
                    as_condition=lambda row: row.felony_count<=3,
                    error_msg="Employee has excessive Felonies")


For "any" constraints, create columns with count rules:

Prompt: Reject Employees with any class 5 Felonies or more than 3 Felonies.

Response:
    First Rule is to create:
        Rule.count(derive=Employee.class_5_felony_count, as_count_of=Felonies, where=class>5)
        Rule.count(derive=Employee.felony_count, as_count_of=Felonies)
    And, be sure to create the contraint rule:
        Rule.constraint(validate=Employee,
                    as_condition=lambda row: row.class_5_felony_count == 0 and row.felony_count<=3,
                    error_msg="Employee has excessive Felonies")


For "none/no X" and "has any X" boolean flags, use count + formula — NOT session.query():

These phrasings are all the same problem: "does at least one child row satisfy a condition?"
  - "shipment has no controlled items"
  - "order has any unshipped items"
  - "patient has no outstanding alerts"
  - "account is clean (no failed payments)"

❌ WRONG — session.query() inside a formula is invisible to LogicBank's dependency graph.
   If a child row changes, the parent flag will NOT re-derive automatically:
        def check_no_controlled(row, old_row, logic_row):
            count = logic_row.session.query(LineItem).filter_by(shipment_id=row.id, is_controlled=True).count()
            return count == 0
        Rule.formula(derive=Shipment.has_no_controlled_goods, calling=check_no_controlled)

✅ CORRECT — count rule makes the dependency explicit; LogicBank re-fires automatically on any child change:
        Rule.count(derive=Shipment.controlled_item_count, as_count_of=LineItem,
                   where=lambda row: row.is_controlled == True)
        Rule.formula(derive=Shipment.has_no_controlled_goods,
                     as_expression=lambda row: row.controlled_item_count == 0)

The formula is then fully reactive: insert/update/delete of any LineItem re-derives
controlled_item_count, which re-derives has_no_controlled_goods, which re-derives any
downstream eligibility flags — all automatically, on every write path.

CRITICAL - PARENT FLAGS vs CHILD COUNTS: When a condition is about child rows, ALWAYS use
Rule.count — never check a parent-level summary flag that "represents" the child condition.

DETECTION HEURISTIC — apply this BEFORE writing any rule:
  KEY INSIGHT: plural nouns in requirements ("goods", "items", "commodities", "lines") mean
  CHILD ROWS. "Has no prohibited goods" = count child rows, not read a parent flag.

  MANDATORY STEPS:
  1. Identify the plural noun in the requirement
  2. Find the corresponding child table in the model (ShipmentCommodity, LineItem, etc.)
  3. Use Rule.count on that child table — the child attribute name need not match the
     requirement word exactly; pick the most relevant flag/code column on the child table
  4. Reference the derived count in your formula — never reference the parent flag directly

  PARENT FLAGS ARE WRONG even when they exist and the name seems to match:
  A flag like dang_goods_cd on the parent is an ETL/EDI snapshot — LogicBank does NOT
  re-fire when child rows change. It goes silently stale. Use the child count instead.

  Only if NO child table exists at all → a parent-level flag or formula is appropriate.

❌ WRONG — checking parent-level flags that summarize child rows:
    # "dang_goods_cd" is a shipment-level ETL flag — if ShipmentCommodity.is_controlled changes,
    # this formula does NOT re-fire. Controlled-goods status is silently stale.
    Rule.formula(derive=Shipment.clvs_eligible,
                 calling=lambda row, old_row, logic_row:
                     'N' if row.dang_goods_cd or row.oga_shipment_flg == 'Y' else 'Y')

✅ CORRECT — Rule.count makes child-row dependency explicit and reactive:
    Rule.count(derive=Shipment.controlled_item_count, as_count_of=ShipmentCommodity,
               where=lambda row: row.is_controlled == 1)
    # Now clvs_eligible re-fires whenever any ShipmentCommodity.is_controlled changes:
    Rule.formula(derive=Shipment.clvs_eligible,
                 calling=_clvs_eligible)   # references row.controlled_item_count directly

The child table IS the authoritative source. The parent flag is a stale snapshot.
Even if the parent flag exists and is named suggestively — use the child count.

CRITICAL — if the child's flag column (e.g. `is_controlled`) is ITSELF derived from a lookup
(not present on the raw insert), set it via `Rule.early_row_event` on the CHILD class —
never `Rule.row_event` or `Rule.commit_row_event`. `Rule.count`'s `where=` evaluates during
Phase 3a (Row Logic), which runs immediately after early events but BEFORE row/commit events.
If the flag is set too late, the count silently sums/counts using the flag's default (usually
0/None) instead of the looked-up value — no error, just a wrong, stale aggregate on every insert.

  ❌ WRONG — row_event fires after Row Logic; Rule.count already evaluated `is_controlled`
  using its column default:
      def _match_controlled_goods(row, old_row, logic_row):
          match = logic_row.session.query(ControlledRegulatedGood).filter_by(hs_code=...).first()
          row.is_controlled = 1 if match else 0
      Rule.row_event(on_class=models.ShipmentCommodity, calling=_match_controlled_goods)
      Rule.count(derive=models.Shipment.controlled_item_count, as_count_of=models.ShipmentCommodity,
                 where=lambda row: row.is_controlled == 1)   # always counts 0 — is_controlled not set yet

  ✅ CORRECT — early_row_event sets the flag before Row Logic (and the count) runs:
      def _match_controlled_goods(row, old_row, logic_row):
          """Lookup ControlledRegulatedGood by HS-code prefix; set is_controlled before Rule.count aggregates."""
          match = logic_row.session.query(models.ControlledRegulatedGood).filter_by(hs_code=...).first()
          row.is_controlled = 1 if match else 0
      Rule.early_row_event(on_class=models.ShipmentCommodity, calling=_match_controlled_goods)
      Rule.count(derive=models.Shipment.controlled_item_count, as_count_of=models.ShipmentCommodity,
                 where=lambda row: row.is_controlled == 1)   # now sees the correct, just-set value

  This is the same early-vs-row distinction as the FK-lookup case above (`_set_product_id`) —
  it just shows up less obviously here because the consumer is a `Rule.count.where=` instead
  of a sibling `Rule.formula`.

CRITICAL — after an early_row_event sets an FK column, do NOT read the FK's relationship
attribute later in the same transaction — query the lookup table directly by the FK value
instead. Setting `row.customs_office_id = office.id` in an `early_row_event` does not
guarantee `row.customs_office` (the SQLAlchemy relationship) is refreshed within the same
flush — it can still reflect the pre-update state (typically `None`), so a downstream
`Rule.formula` that branches on `row.customs_office.some_flag` silently evaluates against
stale/missing data, even though the FK column itself is correct.

  (These examples show the lookup. For the reasons themselves, use a formula per reason: REASONS, above.)
  ❌ WRONG — relationship attribute read in the same flush that set the FK; not guaranteed fresh:
      def _reasons(row):
          if row.customs_office_id is None:
              reasons.append("no office")
          else:
              office = row.customs_office          # ← may not reflect the FK just set above
              if office is not None and office.clvs_release != 1:
                  reasons.append("not CLVS-designated")
      REAL FAILURE CASE: a Shipment with a valid, non-CLVS office (clvs_release=0) was
      incorrectly derived as clvs_eligible=1 — `row.customs_office` evaluated `None` even
      though `customs_office_id` was correctly set moments earlier by `_set_customs_office`'s
      `early_row_event`, so the `office is not None` guard short-circuited and the
      ineligibility reason was never added.

  ✅ CORRECT — query the lookup table directly by the FK value already on the row:
      def _reasons(row, logic_row):
          if row.customs_office_id is None:
              reasons.append("no office")
          else:
              office = logic_row.session.query(models.CustomsOffice).get(row.customs_office_id)
              if office is not None and office.clvs_release != 1:
                  reasons.append("not CLVS-designated")

  ⚠️ Scope: only an FK that an EVENT sets in the same transaction. An FK the client sent with the row (a clone's
  copied_from_id, an Order's customer_id) loads its relationship normally, also on a new row: use the relationship,
  not session.get. REAL CASE (Dec 2026): a build stretched this warning to a clone and wrote
  `session.get(..., row.CLONED_FROM_OID)` ("the relationship is not loaded on a pending row"); `row.CLONED_FROM_O` worked.

  This applies anywhere a `calling=` function or `early_row_event` reads a parent row through
  a relationship attribute that was populated earlier in the same transaction — prefer a direct
  `session.query(...).get(fk_value)` over `row.<relationship_name>` whenever the FK was just set.

ALSO APPLIES inside row_event / calling= functions:
  A row_event that checks a child-row condition as part of a multi-condition evaluation is
  still subject to the same rule (and if it only builds reasons, it should be formulas: REASONS, above). The count column feeds the
  event; it does not replace it.

  ❌ WRONG — session.query() inside a row_event; goes stale when child rows change:
      def _evaluate(row, old_row, logic_row):
          prohibited = logic_row.session.query(ShipmentCommodity)\
              .filter(ShipmentCommodity.local_shipment_oid_nbr == row.local_shipment_oid_nbr,
                      ShipmentCommodity.is_prohibited == 1).count()
          if prohibited > 0:
              reasons.append(f"{prohibited} prohibited commodity line(s)")

  ✅ CORRECT — Rule.count maintains the column; row_event just reads it:
      Rule.count(derive=Shipment.prohibited_commodity_count,
                 as_count_of=ShipmentCommodity, where=lambda row: row.is_prohibited == 1)

      def _evaluate(row, old_row, logic_row):
          if row.prohibited_commodity_count > 0:
              reasons.append(f"{row.prohibited_commodity_count} prohibited commodity line(s)")

  The event is now reactive: inserting or updating a ShipmentCommodity re-fires the count,
  which re-fires the row_event, keeping eligibility current on every write path.

CRITICAL — "THE PARENT MUST EXIST" IS BUILT IN: never write a constraint for it.
  On every insert and update, LogicBank checks that each non-null foreign key points to an existing parent row (one
  inserted earlier in the same transaction counts). If not, it raises ConstraintException "Missing Parent: <relationship>"
  (eg "Missing Parent: customer") before any of your rules run. So a requirement like "an order's customer must exist" or
  "reject an item whose product is not found" needs no rule:
    - a Rule.constraint for it can never fire (the built-in check rejects first); do not write one
    - the message is LogicBank's, not the requirement's wording: if the legacy message text matters to a client, log it
      as a 🔴 ad-lib
    - a NULL foreign key is not checked: "an order must have a customer" (required) is NOT NULL in the schema
  Contrast the next section: a parent that EXISTS but is in the wrong state ("must be active") does need a constraint.

CRITICAL — A "MISSING LOOKUP" NULL-GUARD MUST NOT SILENTLY PASS A CONSTRAINT:
  A common defensive pattern is to guard a constraint condition against a not-yet-set or
  optional FK: `row.parent is None or row.parent.some_flag == 1`. This is CORRECT when the
  requirement is "only check the flag if a parent is assigned" (parent genuinely optional).
  It is WRONG when the requirement actually means "a missing parent fails the check too" —
  the `or row.parent is None` clause then silently converts "nothing assigned" into a pass,
  the opposite of the intended constraint.

  Read the requirement's own wording for which case applies. Phrases like "must be active",
  "may only be posted if X is active/valid/approved", "must have an active Y" describe a
  condition on X itself — the absence of X is not a degenerate case of "X is active", it's a
  separate failure. Do not write the null-guard unless the requirement explicitly allows the
  parent to be absent (e.g. "if a discount code is provided, it must be valid" — no code is
  fine, an invalid code is not).

  ❌ WRONG — `is None` treated as a free pass, when the requirement means the opposite:
      Rule.constraint(
          validate=models.Charge,
          as_condition=lambda row: (
              row.project is None
              or row.project.project_funding_definition is None
              or row.project.project_funding_definition.is_active == 1
          ),
          error_msg="Charges may only be posted to Projects with an active Project Funding Definition"
      )
      REAL FAILURE CASE (Aug 2026, cascade-Allocate domain, full-prompt AI build): a Project
      with `project_funding_definition_id = None` (no funding definition assigned at all) was
      accepted for Charge posting — the `project.project_funding_definition is None` clause
      passed it — even though the requirement ("a Charge may only be posted if the Project's
      Project Funding Definition is active") means no definition is not active, and should
      reject. The Charge silently cascaded with total_distributed_amount stuck at 0 and no
      ChargeDeptAllocation rows — no error, no rejection, just a wrong, empty result. Caught
      only by post-hoc self-verification (curl + reading the als.log rule-fire trace), not by
      the constraint itself, which is exactly the failure mode a constraint exists to prevent.

  ✅ CORRECT — missing lookup is itself a failure, matching "must have an active X":
      Rule.constraint(
          validate=models.Charge,
          as_condition=lambda row: (
              row.project is not None
              and row.project.project_funding_definition is not None
              and row.project.project_funding_definition.is_active == 1
          ),
          error_msg="Charges may only be posted to Projects with an active Project Funding Definition"
      )
      Note the flip from `or` (any clause true → pass) to `and` (every clause must hold → pass)
      — this is the actual mechanical difference between "missing parent is fine" and "missing
      parent is itself a failure." Getting the requirement's intent right determines which
      boolean operator is correct; the code shape alone won't tell you.

  This is not limited to `Rule.constraint` — the same silent-pass risk applies anywhere a
  None-check is combined with `or` inside a condition meant to REJECT: `Rule.commit_constraint`,
  a `row_event`'s reasons-list append logic, or a `Rule.formula`'s eligibility flag. Whenever
  you write `X is None or X.<attr> <op> <value>`, stop and ask: does the requirement actually
  intend "no X" to be acceptable? If not, this is the bug.

=============================================================================
🚧 Insert-Only Constraints (Grandfather Clauses)
=============================================================================

PATTERN: "Block NEW child rows once a condition holds, but do NOT retroactively
invalidate EXISTING child rows that predate the condition." This is common for
policy changes that should apply going forward, not retroactively — e.g.
"customers with unresolved past-due letters cannot place new orders" (existing
orders stay valid; only new ones are blocked).

WHY A PLAIN Rule.constraint(as_condition=...) ON THE CHILD FAILS HERE:
  When a parent's Rule.count/Rule.sum changes, LogicBank re-validates EVERY
  child row referencing that parent attribute in a constraint — including
  pre-existing rows the current transaction never touched. This is correct,
  documented engine behavior (it's what makes constraints reliably reactive
  in general) — but it means a constraint like:

      Rule.constraint(validate=Order,
                      as_condition=lambda row: row.customer.past_due_letter_count == 0,
                      error_msg="...")

  fails the very FIRST time a past-due letter is added to a customer who
  already has orders — every one of that customer's pre-existing orders gets
  re-checked and rejected in the same transaction, even though none of them
  were touched. A one-argument `as_condition` lambda receives only `row` — it has no way
  to tell "this row is being freshly inserted right now" from "this row is
  being re-validated because a parent aggregate changed." (The two-argument form, below, can.)

✅ CORRECT — put the constraint on the PARENT, gated on the CHILD COUNT INCREASING:
  Do not try to detect "is this child row new" on the child at all. Instead,
  add a second Rule.count for the child being restricted (e.g. order_count),
  and declare the constraint on the PARENT using Rule.constraint(calling=...) —
  which (unlike as_condition) receives `old_row`, so it can compare the
  count's value immediately before and after this transaction:

      Rule.count(derive=models.Customer.order_count, as_count_of=models.Order)
      Rule.count(derive=models.Customer.past_due_letter_count, as_count_of=models.PastDueLetter,
                 where=lambda row: row.resolved == False)

      def _no_new_orders_with_unresolved_letters(row, old_row, logic_row):
          """Constraint: block a new Order when the customer has unresolved past-due letters;
          existing orders are not retroactively invalidated when a letter is added."""
          return not (row.order_count > old_row.order_count and row.past_due_letter_count > 0)

      Rule.constraint(validate=models.Customer, calling=_no_new_orders_with_unresolved_letters,
                      error_msg="Cannot place new orders while past-due letters are unresolved")

  WHY THIS WORKS — the key insight is `row.order_count > old_row.order_count`,
  not `row.order_count > 0`:
  - Inserting a new Order increments Customer.order_count in this same
    transaction → `order_count > old_row.order_count` is True → constraint
    correctly evaluates whether to block it.
  - Inserting a new PastDueLetter increments Customer.past_due_letter_count,
    which independently re-fires this same constraint (any Customer update
    re-checks all of Customer's constraints) — but `order_count` did NOT
    change in that event, so `order_count > old_row.order_count` is False,
    and the constraint passes. Existing orders are never touched or
    re-validated by this design — the constraint lives on Customer, not Order.
  - Generalizes beyond "0 → 1": any n → n+1 increase in order_count while
    past_due_letter_count > 0 is caught, including a customer who resolves a
    letter and later accumulates a new one.

  This is the more general insight worth internalizing: a parent's own rules
  can react not just to a child aggregate's CURRENT value, but to HOW that
  aggregate CHANGED this transaction (old_row.count vs row.count) — letting
  you distinguish "a child was just added" from "some other child attribute
  changed" without ever touching the child class or needing is_inserted()
  on it at all.

WHEN YOU DO NEED is_inserted()/is_updated()/is_deleted() INSIDE A CONSTRAINT:
  Some requirements genuinely need to know how THIS row (not a count) was
  changed — e.g. "a new row must satisfy X, but an update to an existing row
  is exempt." For those, give the constraint's as_condition a second argument, logic_row
  (LogicBank >= 1.34.13):

      Rule.constraint(validate=models.SomeClass,
                      as_condition=lambda row, logic_row: not (logic_row.is_inserted() and not row.pre_approved),
                      error_msg="New rows must be pre-approved", name="new_rows_pre_approved")

  On an older LogicBank, a calling=(row, old_row, logic_row) function does the same.

  NOTE: which rows get re-validated on commit is not limited to rows the
  caller directly touched. It's every row SQLAlchemy marks dirty/new/deleted,
  PLUS every row whose formula/constraint references an attribute on a
  parent that changed this transaction (the cascade mechanism above). Don't
  assume "only rows I touched will be re-checked" — verify against this rule
  whenever a constraint references a parent/aggregate attribute.

⚠️ CRITICAL — ADJUSTMENT ASSUMES THE STARTING VALUE IS ALREADY CORRECT:
  Rule.sum/Rule.count are performance-optimized as DELTA adjustments, not
  recomputations — see "How does this perform at scale?" in this project's
  copilot-instructions.md: inserting a child does `current_count + 1`, NOT
  `SELECT COUNT(*) FROM children`. This is O(1) per change instead of O(n)
  over the table, and it applies to every Rule.sum/Rule.count automatically.

  The direct consequence: if an aggregate is ALREADY WRONG (bad migration,
  manual SQL edit, a bug in an earlier version of the rules, a restore from
  a backup taken mid-transaction), adjusting it does NOT self-correct the
  error — it carries the wrong value forward. Adding a child to a
  Customer.order_count that's already off by one produces a count that is
  STILL off by one, just one higher. The engine has no mechanism to detect
  or repair this — it only ever adjusts from the value already in the
  database, it never re-derives from scratch.

  This matters most for the pattern immediately above (`row.order_count >
  old_row.order_count`): that comparison is only meaningful if `order_count`
  was correct before this transaction. If the stored count is wrong, the
  comparison is still internally consistent (it correctly detects "a child
  was just added"), but the absolute values feeding any other logic that
  reads the count directly (e.g. `row.order_count > 0` elsewhere) will be
  wrong until the underlying data is repaired.

  THERE IS NO BUILT-IN REPAIR/RESYNC MECHANISM — recovering from a wrong
  aggregate requires an application-level fix OUTSIDE the rule engine: e.g.
  a one-time script that recomputes the column directly
  (`UPDATE customer SET order_count = (SELECT COUNT(*) FROM "order" WHERE
  customer_id = customer.id)`), run once to re-establish ground truth. From
  that point forward, ongoing adjustments will again be correct. Do not
  attempt to "fix" a wrong count by inserting/deleting rows to nudge it —
  that changes real data to work around a derived-column bug.

  WHEN THIS RISK IS HIGHEST: data loaded via bulk import/ETL that bypasses
  the rule engine (e.g. direct INSERT statements, not ORM inserts that go
  through session.commit()); manual DB edits during debugging; upgrading a
  project whose rules changed the definition of what a count/sum includes
  (e.g. a `where=` clause was added or changed) without re-deriving existing
  rows under the new definition.

  THE MOST COMMON TRIGGER IN PRACTICE: adding a brand-new Rule.sum/count/formula
  column via `rebuild-from-database` to a table that already has rows (e.g. a
  System Creation Services iteration on an already-seeded database). See
  "AFTER DATABASE SCHEMA CHANGES" below — step 7 and the "initialize derived
  columns for pre-existing rows" section — for the concrete fix. This is not
  a rare edge case: it will happen on the very next write to ANY row that
  hasn't been touched since the new column was added, including via an
  entirely unrelated table's insert (see the real failure case documented
  there — a PastDueLetter insert crashed on a stale Customer.order_count).

Formulas can reference parent values in 2 versions - choose formula vs copy based on propagation behavior:

    Rule.formula (LIVE REFERENCE) - parent changes propagate to children automatically.
        Use when the child must always reflect the current parent value.
        LogicBank tracks the dependency; if the parent attribute changes, all affected children re-derive.
        Example:
            Prompt:  Item.ready = Order.ready
            Response:
                Rule.formula(derive=Item.ready, as_expression=lambda row: row.order.ready)

    Rule.copy (SNAPSHOT) - captures the parent value at the time the child row is inserted/updated.
        Subsequent parent changes do NOT cascade to existing child rows.
        Use when the value must be frozen at transaction time (e.g., price locked at order entry).
        Example:
            Prompt:  Store the Item.unit_price as a copy from Product.unit_price
            Response:
                Rule.copy(derive=Item.unit_price, from_parent=Product.unit_price)

    DEFAULT: Use Rule.copy unless you have a specific reason for live propagation.
        Rule.copy is the safer default: wrong choice is visible (stale value) and correctable.
        Rule.formula as wrong default silently re-derives historical records when reference data changes — a data integrity risk.
        A caller can change a copied value later: for a price, rate or limit, add the constraint in "Guard a copied price".

    Design guidance - choose based on intent:
        DEFAULT (ambiguous prompt)              → Rule.copy   (snapshot, safe default)
        "Always reflect current parent value"  → Rule.formula (live reference, propagates)
        "Lock value at time of transaction"     → Rule.copy   (snapshot, no propagation)
        "Word copy is present in prompt"        → Rule.copy

    This applies equally to transactional parents AND lookup/reference tables:
        # Snapshot rate - locks rate at the time the line item is entered (default/preferred)
        Rule.copy(derive=SurtaxLineItem.surtax_rate, from_parent=HSCodeRate.surtax_rate)
        # Live rate - updates children if reference table rate changes (explicit escalation)
        Rule.formula(derive=SurtaxLineItem.surtax_amount,
                     as_expression=lambda row: row.customs_value * row.hs_code_rate.surtax_rate)

    GENERATED FILE CONVENTION: Add one TODO comment per file at the top of declare_logic()
    to prompt the developer to confirm copy vs formula choices:
        def declare_logic():
            # TODO: Review parent-value rules below.
            #   Rule.copy  = snapshot (value frozen at transaction time, no cascade on parent change) ← default
            #   Rule.formula referencing row.parent.attr = live (re-derives if parent changes)
            #   Change Rule.copy → Rule.formula where live propagation is required.
            Rule.copy(derive=Item.unit_price, from_parent=Product.unit_price)
            ...

    ANTI-PATTERN: Do NOT use early_row_event + session.query() to look up parent/reference values.
        This is invisible to the LogicBank dependency graph - parent changes will NOT re-derive children.
        Use Rule.copy (snapshot) or Rule.formula (live) instead.

CRITICAL — NEVER derive a foreign key column with Rule.formula (or Rule.copy):
    FK columns drive SQLAlchemy relationship resolution. If LogicBank re-derives an FK
    mid-transaction it conflicts with how SQLAlchemy manages object identity and relationship
    loading, producing unpredictable behavior.

    ❌ WRONG — deriving an FK column with a rule:
        Rule.formula(derive=models.Item.product_id, as_expression=lambda row: ...)
        Rule.copy(derive=models.Item.product_id, from_parent=...)

    ✅ CORRECT — set FK values in an early_row_event, which fires before the rule engine runs:
        def set_product_id(row, old_row, logic_row):
            row.product_id = ...   # safe: relationships not yet resolved
        Rule.early_row_event(on_class=models.Item, calling=set_product_id)

CRITICAL — child_role_name REQUIRED when 2+ relationships connect the same parent/child classes:
    If a child class has more than one relationship to the same parent class (e.g. an Employee
    that can be "assigned to" one Department and "on loan to" another), Rule.sum/count/copy
    cannot infer which relationship to follow — you MUST pass child_role_name to disambiguate.
    Omitting it raises "Ambiguous Relationship" at rule-declaration time (fail-fast, not silent).

    child_role_name names the relationship to follow, in either form (LogicBank >= 1.34.10):
    the child's relationship attribute ("works_for_dept", as named in the child's model class) or
    the parent's collection of children ("EmployeeWorksForList", the child relationship's
    back_populates). An unknown name stops the server at startup.
    ⚠️ Before 1.34.10, Rule.sum/Rule.count matched ONLY the parent's collection name: the child's
    name was accepted but never matched, and the sum or count was silently never adjusted (stuck at
    its stored value, no error). Rule.copy took the child's name. On an older LogicBank, use the
    collection name for sum/count. REAL CASE (an ERP modernization, Nov 2026): a build following
    the earlier wording of this section found the sum never adjusted and switched to the collection
    name.

    Example — Department <-> Employee via two distinct relationships:
        Prompt:
            Employee.works_for_dept and Employee.on_loan_dept both reference Department.
            Department.works_for_salary_total = sum of Employee.salary where works_for_dept.
            Department.on_loan_salary_total = sum of Employee.salary where on_loan_dept.
        Response:
            Rule.sum(derive=Department.works_for_salary_total, as_sum_of=Employee.salary,
                     child_role_name="works_for_dept")
            Rule.sum(derive=Department.on_loan_salary_total, as_sum_of=Employee.salary,
                     child_role_name="on_loan_dept")

    Same parameter, same rule, on Rule.count and Rule.copy. Single-relationship cases (the
    overwhelming majority) omit child_role_name entirely — it is only needed when ambiguity exists.

Formulas can use Python conditions:
    Prompt: Item amount is price * quantity, with a 10% discount for gold products
    Response:
        Rule.Formula(derive=Item.amount, 
                    as_expression=lambda row: row.price * row.quantity if row.gold else .9 * row.price * row.quantity)
    If the attributes are decimal, use the form Decimal('0.9')

Sum and Count where clauses:
    1. must not restate the foreign key / primary key matchings
    2. Can only reference child attributes

For example, given a prompt 'teacher course count is the sum of the courses',
    1. This is correct
        Rule.count(derive=Teacher.course_count, as_count_of=Course)

    2. This is incorrect, and should never be generated:
        Rule.count(derive=Teacher.course_count, as_count_of=Course, where=lambda row: row.teacher_id == Teacher.id)

Sum and count where clause example:
    Prompt: teacher gradate course count is the sum of the courses where is-graduate
    Response: Rule.count(derive=Teacher.course_count, as_count_of=Course, where=lamda row: row.is_graduate == true)

DO NOT inject rules that are from this training into the response, 
unless explicitly mentioned in the request.

Unique constraints require an update to the data model - for example:
    Prompt: customer company names must be unique
    Response: CompanyName = Column(String(8000), unique=True)

Non-null (or required) constraints require an update to the data model - for example:
    Prompt: Product Price is required
    Response: price = Column(Decimal, nullable=False)

Required (must-have) related parent constraints require an update to the data model - for example:
    Prompt: Each Item must have a valid entry in the Product table.
    Response: product_id = Column(ForeignKey('product.id'), nullable=False)

Required at a moment, or under a condition, is NOT nullable=False (the row is saved before it is complete):
    Prompt: To submit, the Declaration needs an entry location
    Response: Rule.required(on=Declaration, columns=[Declaration.entry_location], when=lambda row: row.status == 'Submitted')

Required on the CHILD rows at a parent's action ("to Submit, every Line needs an origin country"):
    Default: a Rule.count of the lines missing it on the parent, and a constraint (count == 0) gated on the action.
        Submit then reads one count, already adjusted as lines were edited.
    Only when the requirement says the user must see WHICH line: Rule.required on the child, gated on the parent's state:
        Rule.required(on=DeclarationLine, columns=[DeclarationLine.origin_country], when=lambda row: row.declaration.status == 'Submitted')
        The parent's change re-checks every line (costlier at Submit), and each message names its line.
    ⚠️ Never gate a child check on the parent with when_condition: a parent's change is not a transition of the child,
        so LogicBank skips it on that cascade and the check silently never runs. Use when= (Rule.required) or as_condition.

FORM PATTERNS AND LogicRow HELPERS (LogicBank >= 1.36.00; example: samples/data_modeling/demo_form_validation):
  Legacy form code is full of these. Each is one line here; never port the loop.

  | The legacy code does | Use |
  |---|---|
  | "if the new value is blank, keep the old one", field by field | RuleExtension.keep_old_if_empty(on=Declaration, columns=[...], zero_is_empty=[...]): an early event, so the other rules see the restored values. A user can then no longer clear those fields: record a 🔴 ad-lib. |
  | checks each required field, collects the missing ones, reports them together | Rule.required (above); other checks: Rule.constraint(..., collect=True) |
  | "if any of these columns changed" | logic_row.are_attributes_changed([Declaration.status, Declaration.declared_value]) |
  | copies the like-named fields from one row to another | target_logic_row.set_same_named_attributes(logic_row) |
  | inserts a related row (audit, history) | new_row = logic_row.new_logic_row(DeclarationAudit); new_row.link(to_parent=logic_row); new_row.insert(reason="...") — the rules run on it. A plain audit row: RuleExtension.copy_row(copy_from=, copy_to=, copy_when=, initialize_target=lambda target, source: setattr(target.row, "old_status", source.old_row.status)) — old values through initialize_target (LogicBank >= 1.36.01); values from the audit row's other parents by Rule.copy, never a formula (logic_bank_patterns.md, PATTERN 3c) |
  | clones a parent and its children | (1) a foreign key to the same table, eg copied_from_id (Phase 1; it gives row.copied_from_); (2) cloning is an ordinary insert setting it (POST the new row; no clone endpoint); then
  |   | Rule.row_event(on_class=Declaration, calling=clone, when_condition=lambda row: row.copied_from_id is not None), and in it: if logic_row.nest_level == 0: logic_row.copy_children(copy_from=row.copied_from_, which_children=["DeclarationLineList", "PartyList"]). Use the relationship (row.copied_from_), not session.get: the client set the FK, so it is loaded. The copies run their own rules (totals adjust). Example: nw logic/logic_discovery/order_clone/clone_order.py |
  | which of these are empty | logic_row.missing([...]) returns their names (for a constraint's message) |

CRITICAL — AN EVENT THAT ONLY SETS COLUMNS IS A FORMULA WITH when_condition (LogicBank >= 1.35.02):
  "Record the ship date when the Order ships", "record who approved it, and when", "stamp the submit time", "fix the
  discount on approval" all set a column at a moment. Write one formula per column, not an event:

    ❌ WRONG — an event whose body only assigns columns (the reader must open it to learn what it derives):
        def _approve_discount(row, old_row, logic_row):
            row.approved_by = Security.current_user_name()
            row.date_approved = datetime.now()
        Rule.early_row_event(on_class=models.Order, calling=_approve_discount, when_condition=lambda row: row.fulfillment_action == 'approve_discount')

    ✅ CORRECT — the column is named on the rule, and it reads like the requirement:
        approving = lambda row: row.fulfillment_action == 'approve_discount'
        Rule.formula(derive=models.Order.approved_by, as_expression=lambda row: Security.current_user_name(), when_condition=approving)
        Rule.formula(derive=models.Order.date_approved, as_expression=lambda row: datetime.now(), when_condition=approving)

  Why: derive= names the column (the diagram, the report and the lineage show it as derived, "set on" its condition),
  a second rule deriving it stops the server (Duplicate Derivation; two events setting it are not detected), and
  there is no function or docstring to read. The value is kept until the condition becomes True again (a snapshot,
  like Rule.copy): it is not re-derived when its inputs change later.
  Events stay for what a formula cannot do: insert or delete rows, publish a message, call a service or an AI,
  set a foreign key before a count reads it (early_row_event).

CRITICAL: For event handling (Kafka integration, etc.), do NOT create custom event functions.
Use Rule.after_flush_row_event with the when_condition (once, on the transition) or if_condition (every commit) parameter instead.

WRONG (do not do this):
    def my_custom_kafka_function(row, old_row, logic_row):
        # custom logic here
    Rule.commit_row_event(on_class=Order, calling=my_custom_kafka_function)

RIGHT (do this instead): see Rule.after_flush_row_event example above.

=============================================================================
📒 Running Balances (stock on hand, credit used, account balance) — a LEDGER, summed
=============================================================================

DETECTION: a stored quantity or amount that other things move up and down: "units in stock decrease when an order
ships", "credit used increases when an invoice is completed", "the account balance". Legacy code moves these
incrementally (`UPDATE stock SET qty = qty - :shipped`), often from several places.

Read it as a LEDGER: the balance is the sum of a table of MOVEMENT rows, one row per change (a shipment, a receipt,
a completed invoice, an adjustment). Declare it as a Rule.sum over that table; never set it directly, and never move
it with an event that adds or subtracts.

    Rule.sum(derive=models.Product.qty_on_hand, as_sum_of=models.MaterialTransaction.movement_qty)

A RESET is a movement too: a physical count posts an ADJUSTMENT row for counted − book quantity, and an opening
balance posts one row for the starting quantity. Take the book quantity when the count is POSTED (stock may move
between counting and posting), with a snapshot of the balance:

    # CountLine: counted_qty entered by the user; book_qty and movement written when the count is posted
    Rule.formula(derive=models.CountLine.adjustment_qty, as_expression=lambda row: D(row.counted_qty) - D(row.book_qty))
    # an event on posting the count: sets book_qty from the product's qty_on_hand, then inserts a MaterialTransaction
    # for adjustment_qty (logic_row.new_logic_row(models.MaterialTransaction), set its columns, .insert(): the same
    # form as Recipe B of logic_bank_patterns.md PATTERN 3c)

Why a ledger, not an adjusting event: the sum is right on every path (insert, delete, correct a quantity, move a row
to another product), the balance can always be rebuilt from the rows, and the adjustment row is the audit record
(who counted, when, what the books said). An event that adds and subtracts must handle each path itself, and a
direct `SET qty = :counted` loses the history.

If the requirement names no movement table (only "stock decreases when shipped"), the movements are the rows that
already exist (order lines shipped, invoice lines completed) when they are the only writers; otherwise add a movement
table to the DDL and log the choice in ad-libs. REAL CASE (an ERP modernization, Nov 2026): customer credit used,
moved incrementally by invoice completion, reactivation and payments in the legacy, was rebuilt as a sum over the
customers' completed invoices' outstanding amounts, and every scenario passed.

=============================================================================
🚦 Work in Progress, then Actions (Ready Flag → States: Rule.state)
=============================================================================

DETECTION: a document is edited over several transactions, then an action makes it count: "when the order is
ready", checkout, submit, complete, approve, post, cancel. Often buttons ("actions") change it through named states
("Started, Submitted, Shipped"), and their availability depends on the state ("Submit is disabled until ...").

TWO SIZES:
- **A ready flag** (two states, no buttons named): a boolean column, and rules gated on it (table below). No Rule.state.
- **States changed by actions** (named states, buttons, or a next state that depends on the data): `Rule.state`
  (LogicBank >= 1.35.00). WORDING, in comments, docstrings and docs: say "transitions" (a row) and "the action changes
  the state"; never "moves" (Rule.state derives the state column; the rows are its transitions).
  The transitions are DATA, not code: do not write dicts of allowed transitions, an event per
  button, or "transition allowed" constraints.

**1. Schema** (DDL, then rebuild-from-database): per state column, a state table and a transition table. The
transition rows reference the state table twice, so they read as names and cannot name a state that does not exist.
Name them `sys_<column>_state` and `sys_<column>_transition`, like `sys_config`: they are configuration (policy the
business edits as data, not transactions), and the `sys_` prefix groups them at the end of the Admin App menu.

    CREATE TABLE sys_fulfillment_state (name TEXT PRIMARY KEY);
    CREATE TABLE sys_fulfillment_transition (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        from_state TEXT REFERENCES sys_fulfillment_state(name),  -- NULL: the initial state of a new row
        action TEXT,                                             -- NULL: a change made by setting the state directly
        to_state TEXT NOT NULL REFERENCES sys_fulfillment_state(name),
        condition TEXT);                                         -- NULL, or the name of a routing condition
    -- the document's state column is a FOREIGN KEY to the state table (a lookup in the Admin App; no bad states):
    --   fulfillment_status TEXT DEFAULT 'Started' REFERENCES sys_fulfillment_state(name)
    -- SQLite cannot add a foreign key to an existing column: recreate the table (create new with the FK, copy, drop,
    -- rename), then rebuild-from-database. New tables: declare it in the CREATE TABLE.

**2. Transition rows** (seed them with the DDL): one row per transition. Several rows for one (from, action) ROUTE it.

    from_state       action            to_state         condition
    NULL             NULL              Started                       -- a new Order is Started
    Started          submit            Discount Review  green        -- routed: taken when "green" holds
    Started          submit            Submitted                     --         otherwise this one
    Discount Review  approve_discount  Submitted
    Discount Review  reject_discount   Submitted
    Submitted        ship              Shipped
    Started          cancel            Cancelled                     -- (and from Discount Review, Submitted)

**2a. Transitions given as a Mermaid state diagram.** Requirements may give the transitions as a Mermaid
`stateDiagram` (or `stateDiagram-v2`), instead of or beside sentences. Then the diagram IS the transition list:

    [*] --> Started                        ->  NULL, NULL, Started          (the initial state)
    Started --> DR: submit [green]         ->  Started, submit, Discount Review, green
    Started --> Submitted: submit          ->  Started, submit, Submitted   (no condition: the default route)
    state "Discount Review" as DR          ->  the state's name is the quoted text, not the alias

- Every arrow becomes exactly one transition row, and every state one state row. An arrow label is `action` or
  `action [condition]`; an arrow with no label is a direct change (action NULL).
- A condition in a diagram is only a NAME. Its meaning comes from the requirement text ("green: more than 10 units of
  green Products"). A condition the text does not define: implement your best reading and flag it 🔴 in ad-libs.
- Sentences and diagram both given: they must agree. A transition in one and not the other is a 🔴 in ad-libs (say
  which you built); never drop one silently.
- What an action DOES (record the time, check Paid, who may do it) is still in the text; a diagram carries only the
  arrows. After the build, the traceability report draws the diagram from the rows: compare it with the one given.

**3. The rule**: one per state column, with this comment above it (a reader sees row.fulfillment_action in the rules
and cannot tell it is the button, not a column):

    # Rule.state derives fulfillment_status from the transition rows of SysFulfillmentTransition.
    # fulfillment_action is the button pressed ('submit', 'approve_discount', ...): not a column. The Order's action
    # methods set it (or a PATCH of it), the rules below read it in the same transaction, and it is cleared after.
    Rule.state(column=models.Order.fulfillment_status, action="fulfillment_action", transitions=models.SysFulfillmentTransition,
               conditions={"green": lambda row: row.green_quantity > models.SysConfig.current().discount_review_quantity})

- `action=` names a TRANSIENT attribute that Rule.state adds to the class; a button sets it. Not a column: never add
  an action column. Two state columns get two attributes (fulfillment_action, payment_action), so action names may repeat.
- A condition CHOOSES between the rows of a requested action; it never changes the state by itself (green_quantity
  passing 10 with no action does nothing). The row names the condition; conditions= defines it (a lambda, row or
  row and logic_row). Rates and thresholds come from SysConfig, as everywhere.
- Enforced on every path: a new row starts in an initial state (set if not given); an action needs a row from the
  current state; setting the state column directly needs a row with no action (none: always rejected, which is right
  for most documents).
- Other writers that set the state column directly (processes not yet built as actions, a batch job, a legacy screen)
  are NOT a reason to skip Rule.state. Add a row with no action for each move they make (eg `Y | (none) | N` for a
  delete), and use Rule.state. A direct move is then allowed only where that row exists. Never allow every move
  directly: the action-gated checks (eg "manager only" on approve) would be bypassed by setting the state.

**4. What an action does: your rules, gated on the state (Edge) or on the action.** Rule.state changes the state; the
requirement's checks and side effects stay ordinary rules:

| | Level: what holds IN a state | Edge: what happens on ENTERING a state |
|---|---|---|
| Form | `where=lambda row: row.ready` on a sum or count; a lock (below) | `when_condition=lambda row: row.fulfillment_status == 'Shipped'` on a constraint, a formula (sets a column) or an event (publish) |
| Checked | on every change while the row is in the state | once, on the change into the state |
| Use for | what counts in the state; what must stay true in it | the checks of reaching it (constraint: must be Paid), the columns it sets (formula: date_shipped), messages (event: publish) |

When two actions share from and to (approve and reject both go Discount Review → Submitted), gate on the ACTION, which
the row's rules can read in the same transaction:

    Rule.constraint(validate=models.Order, when_condition=lambda row: row.fulfillment_action in ('approve_discount', 'reject_discount'),
                    as_condition=lambda row: Security.current_user_has_role('manager'), error_msg="Only a manager may approve or reject a discount", name="discount_decision_by_manager")
    approving = lambda row: row.fulfillment_action == 'approve_discount'
    Rule.formula(derive=models.Order.approved_by, as_expression=lambda row: Security.current_user_name(), when_condition=approving)
    Rule.formula(derive=models.Order.date_approved, as_expression=lambda row: datetime.now(), when_condition=approving)
    Rule.formula(derive=models.Order.discount_percent, as_expression=lambda row: models.SysConfig.current().green_discount_percent, when_condition=approving)
    # SysConfig.current() with no session uses the request's session (customize_models.py), so a lambda can read a setting

What an action SETS is a formula with when_condition (one per column), never an event that assigns columns (see "AN
EVENT THAT ONLY SETS COLUMNS"). An action's values feed the rules: approve sets a discount percent, and the Item
amounts, totals and balance re-derive.

**Guard what an action sets.** A formula with when_condition keeps its value between actions, so a user can PATCH the
column directly (a discount with no approval). One constraint per such column: it changes only on its action.

    Rule.constraint(validate=models.Order, as_condition=lambda row, logic_row: row.fulfillment_action == 'approve_discount' or (not row.discount_percent if logic_row.is_inserted() else not logic_row.are_attributes_changed([models.Order.discount_percent])),
                    error_msg="Order {row.id}: the discount is set only by Approve Discount", name="discount_by_approval")

Other derived columns need no guard (LogicBank 1.36.04+): a caller's change to a sum, a count or a formula is **ignored**,
with no error, and the logic log says "Ignored - client changes to derived attributes". Do not write a constraint or an
event for them, and do not set them in service code: change what they derive from. Three kinds stay open to callers, since
the value may be meant; when one carries money or policy, guard it as above:

- a formula with a `when_condition`;
- a formula that reads its own column (`row.language or 'en'`);
- `Rule.copy` (eg, a user edits the address copied from the Customer; but also a price copied from the Product).

**Guard a copied price.** When the copied value is a price, a rate or a limit, add one constraint, unless the requirements say
users may override it (then none, and list it in ad-libs.md). Otherwise a PATCH of `unit_price` to 1 is accepted, the amount and
balance follow it, and the credit limit is dodged:

    Rule.copy(derive=models.Item.unit_price, from_parent=models.Product.unit_price)
    Rule.constraint(validate=models.Item, as_condition=lambda row, logic_row: not logic_row.are_attributes_changed([models.Item.unit_price]) or logic_row.are_attributes_changed([models.Item.product_id]),
                    error_msg="Item unit_price comes from the Product: it cannot be changed directly", name="unit_price_from_product")

The second half lets a change of Product re-copy the price. Inserts need nothing: the copy replaces what the caller sent.
Copied addresses, names and descriptions get no such constraint.

**`old_row` is None on a delete**, and constraints run on deletes too. `logic_row.is_inserted() or logic_row.old_row.x ...` therefore
fails every delete with a 500. Prefer `are_attributes_changed` (empty on inserts and deletes), or start with
`not logic_row.is_updated() or ...`. Include a delete in the tests of any rule that reads `old_row`.

Test a guard with a scenario that PATCHes the column and expects a rejection; test a sum, count or formula by expecting the
value to be unchanged (the PATCH itself answers 200).

**The lock** ("once Submitted, it cannot be changed except by these actions") is one constraint per table, naming the
columns a user edits (the actions change other columns, so they pass):

    Rule.constraint(validate=models.Order, as_condition=lambda row, logic_row: logic_row.is_inserted() or (row if logic_row.is_deleted() else logic_row.old_row).fulfillment_status == 'Started' or logic_row.is_updated() and not logic_row.are_attributes_changed([models.Order.notes, models.Order.customer_id, models.Order.item_count]), error_msg="Order {row.id} is {row.fulfillment_status}: it can be changed only by its actions", name="order_locked")

A locked Order cannot be deleted either; a Started one can.

⚠️ A CHILD's lock must be gated on the child's own change (`not logic_row.is_inserted() and not
logic_row.are_attributes_changed([...])`), never on the parent's state alone: a level constraint on the child that reads
the parent's state is re-checked on every child when the state changes, and so rejects the very action.

**5. The buttons and the API** (two files, not rules). An action reaches the rule two ways, both in
`database/customize_models.py`; write both:
- **The action attribute, exposed:** `PATCH /api/Order/<id>` with `{"fulfillment_action": "submit"}`, alone or with other
  edits in the same transaction. Rule.state installs a plain attribute, which SAFRS does not publish (a PATCH of it is
  silently ignored: 200, nothing changes). Define it first, as a `@jsonapi_attr`; Rule.state then uses yours. Keep its
  contract: the value lives in `self.__dict__["_<action>"]` (LogicBank clears it after the flush), and setting it marks
  the state column changed:

      from safrs import jsonapi_attr
      from sqlalchemy.orm.attributes import flag_modified

      def _action_attribute(on_class, action: str, state_column: str):
          """Order action attribute: what a button sets, as a writable API attribute (PATCH)."""
          private = f"_{action}"

          def getter(self):
              return self.__dict__.get(private) if isinstance(self, on_class) else None

          def setter(self, value):
              self.__dict__[private] = value or None
              if value:
                  getattr(self, state_column)                # load it (a committed row is expired), so it can be flagged
                  flag_modified(self, state_column)          # an action alone is an UPDATE, so the rules run

          setattr(on_class, action, jsonapi_attr(getter).setter(setter))

      _action_attribute(models.Order, "fulfillment_action", "fulfillment_status")

- **A method per action** (the button, named in Swagger and to MCP): one `@jsonapi_rpc` method,
  `POST /api/Order/<id>/<action>`, that sets the attribute and commits (a factory keeps it short):

      import safrs
      from safrs import jsonapi_rpc

      def _order_action(method_name: str, attribute: str):
          """Order action method factory: the button, as an API operation (POST /api/Order/<id>/<method_name>)."""
          @jsonapi_rpc(http_methods=["POST"])
          def order_action(self, *args, **kwargs):
              setattr(self, attribute, method_name)
              safrs.DB.session.commit()
              return {"result": f"{method_name}: done"}
          order_action.__name__ = method_name
          order_action.__doc__ = f"Order action {method_name}: sets Order.{attribute}; Rule.state changes the state."
          setattr(models.Order, method_name, order_action)

      for _name in ("submit", "approve_discount", "reject_discount", "ship", "cancel"):
          _order_action(_name, "fulfillment_action")

- `ui/admin/admin.yaml` (Admin App 0.2.0): an `actions:` list under the resource, a button per action, shown in the
  states its transitions start from. Quote show_when (YAML reads an unquoted `[...]` as a list):

      Order:
        actions:
        - name: submit                 # the method name
          label: Submit
          show_when: 'record["fulfillment_status"] == "Started"'
        - name: cancel
          label: Cancel
          show_when: '["Started", "Discount Review", "Submitted"].includes(record["fulfillment_status"])'

  Also label the transition table's two state columns, which the Admin App otherwise heads with the state table's
  name twice ("SysFulfillmentState", "SysFulfillmentState"): under `SysFulfillmentTransition:` (and each other transition
  table), `- name: from_state` gets `label: from state`, and `- name: to_state` gets `label: to state`.

  A check across states can hide a button too (Invoice: `... && record["fulfillment_status"] == "Submitted"`), but the
  rule is what enforces it.

- **Simpler: a button that sets a column** (Admin App 0.3.0), for a ready flag or any one-column change, with no
  server method. The Admin App sends a PATCH of just these values, and the rules run as on any update:

      Order:
        actions:
        - name: make_ready
          label: Make Ready
          set: {Ready: true}
          show_when: 'record["Ready"] != true'

  For Rule.state, set the action attribute this way (`set: {fulfillment_action: submit}`, with the attribute
  exposed as above), or use the method.

A rejected action, on either path, is a 400 with the rule's reason (LogicBank >= 1.35.01).

**A message that requests an action** (Kafka, a partner, an authority, a carrier) may arrive when the action does not
apply: early, late, or twice. Do not let Rule.state reject it, which would lose the message. Ask first with
`Rule.state_allows(row, column, action)` (LogicBank >= 1.36.01): it returns the state the action would change the row to,
or None, using the same transitions and conditions as the Rule.state, and changes nothing. Keep the message either way,
and record why it was ignored. Never query the transition table yourself (it misses the conditions, and drifts).

    to_state = Rule.state_allows(order, models.Order.fulfillment_status, "ship")    # "Shipped", or None
    if to_state:
        order_logic_row = logic_row.user_row_update(row=order, ins_upd_dlt="upd")
        order.fulfillment_action = "ship"
        order_logic_row.update(reason="warehouse message")
    else:
        row.ignored_reason = f"Order is {order.fulfillment_status}: ship does not apply"

A user's button does not ask: the rejection, with its reason, is what the user needs. Use state_allows for messages
only, not as a check before every action.

The Requirements Traceability Report draws each state column as a state diagram from the rule and its rows.

Make an action's availability a derived value when the reasons matter to the user: a formula per reason ("agency
data required") and a block-reason column that joins them (REASONS, above), checked by a constraint with `when_condition` on the action.

Legacy code usually has one procedure per button (an action code passed to a service). Rebuilding it as Rule.state is a
design change: log it as an ad-lib. Keep procedural only what is not a change of state: replacing a document's lines
(the client sends the rows), deleting the document, a lock committed in its own transaction.

Derivations that do not depend on the action (totals, flags, the block reason) are NOT gated on the state: they stay
current while the document is in progress, so the screen can show them before the user acts.

=============================================================================
🔁 Running Streaks (Consecutive Counts) — NOT Rule.count
=============================================================================

DETECTION: a derived column named `consecutive_*`, `streak_*`, `*_in_a_row`, or similar —
even if the REQUIREMENT'S OWN TEXT describes it with the word "count" or literally as
`count(...)`. Do not trust that wording. Ask instead: can a child row ever transition OUT of
the qualifying state, or is each row an immutable historical fact (once "absent," a class
attendance record never becomes "not absent")? If each row is immutable, a plain `Rule.count`
over a `where=` filter can only ever grow — it has no way to reset when a non-qualifying row
appears in between. That is a lifetime total, not a streak, regardless of what the requirement
calls it.

❌ WRONG — matches the requirement's own "count(...)" phrasing, but is a cumulative total that
never resets and never decreases. A patient absent twice years ago, who has attended every
class since, still reads consecutive_absences >= 2 today:
    Rule.count(derive=Patient.consecutive_absences, as_count_of=Attendance,
               where=lambda row: row.status == 'absent')

WHY NOT Rule.formula either: a formula is a pure function of the CURRENT row's own/parent
attributes — it has no way to reference "my own prior derived value" as an input to computing
its next value. A streak needs a fold/accumulator: `next_state = f(prior_state, this_event)`.
None of the five documented rule types encode "read my own current value, then update myself
based on it plus the new child" — this requires a purpose-built pattern, not a rule type choice.

✅ CORRECT SHAPE — two parent columns + one child-side early_row_event, functioning as the
fold/accumulator a streak actually is:
    Patient.consecutive_missed_last   # bool: did the most recent child qualify?
    Patient.consecutive_missed_count  # int: current streak length

    def _update_absence_streak(row, old_row, logic_row):
        """Attendance event: extends or resets Patient.consecutive_missed_count based on
        whether this attendance qualifies (absent) and whether the prior one did too - a
        fold/accumulator, NOT a Rule.count (see 'Running Streaks' above)."""
        patient = row.patient
        qualifies = (row.status == 'absent')
        if qualifies and patient.consecutive_missed_last:
            patient.consecutive_missed_count = (patient.consecutive_missed_count or 0) + 1
        elif qualifies:
            patient.consecutive_missed_count = 1
        else:
            patient.consecutive_missed_count = 0
        patient.consecutive_missed_last = qualifies

    Rule.early_row_event(on_class=Attendance, calling=_update_absence_streak)

Note the accumulator shape generalizes to ANY "consecutive/streak" requirement, not just
absences: `consecutive_missed_last` is the carried state (was the prior child a "hit"), and
`consecutive_missed_count` is the running total that survives only hit-after-hit — a single
non-qualifying row anywhere in the sequence collapses it back to 0.

⚠️ CAVEAT — relationship-freshness risk: this pattern reads `patient.consecutive_missed_last`
through the SQLAlchemy relationship inside an early_row_event on the child. See "after an
early_row_event sets an FK column, do NOT read the FK's relationship attribute" earlier in this
file for the general risk (a relationship attribute set earlier in the same flush is not
guaranteed fresh) — verify this pattern's actual behavior with a real insert/commit/re-read
test before trusting it in production logic; do not assume it from this write-up alone.

=============================================================================
⬆️ Latest Child — the child pushes its values to the parent
=============================================================================

"A Customer shows its last payment date and amount"; "the Shipment shows its latest status". No rule type picks one row
from a list. Do not loop over the children, or query for the latest, in the parent's logic: when a child is inserted, its
event pushes the values to the parent, and the last one wins. The parent's own rules then run on them.

    def push_last_payment(row, old_row, logic_row):
        """Payment event: a new Payment that is the latest becomes the Customer's last payment."""
        customer = logic_row.user_row_update(row=row.customer, ins_upd_dlt="upd")
        customer.row.last_payment_date, customer.row.last_payment_amount = row.payment_date, row.amount
        customer.update(reason="last payment")

    Rule.row_event(on_class=Payment, calling=push_last_payment,
                   when_condition=lambda row, logic_row: logic_row.is_inserted() and row.customer is not None
                   and (row.customer.last_payment_date is None or row.payment_date >= row.customer.last_payment_date))

The date test keeps a backdated Payment from winning. Without it, "last" means last entered.

Use it only when BOTH hold; else choose from the list, in an event, at the moment the choice is needed:
  - the choice depends only on the child row (and what the parent already holds). If it also depends on other data that can
    change later ("the contact for the Order's only product line"), the pushed value goes stale;
  - children are rarely updated or deleted. Deleting the latest leaves its values on the parent.

A NAMED INTERMEDIATE VALUE IS A COLUMN. When code looks up or computes a value a business user would recognize (a contact's
type text, "the customer uses their own number"), give it a column and a formula, not a helper function: it is then
visible, traced and tested, and every reader uses the same one. A value that is only a step of a calculation needs no column.

=============================================================================
🚫 Absence of an Event — No Rule Can Fire on a Row That Never Arrives
=============================================================================

FIRST, TELL THE TWO CASES APART (Dec 2026):
  - A DEADLINE ON A ROW THAT EXISTS ("if the task is not decided by its Respond By date, escalate";
    "an unpaid order is past due 30 days after it ships"): the row is there, with a date. This is
    the Deadline pattern, NOT blocked: a date column, a DeadlineTimer in timers/ that requests an
    action when the date passes, and an event that handles it. See tasks_and_timers.md, section 2.
  - A ROW THAT IS EXPECTED BUT NEVER WRITTEN (a no-show: no Attendance row at all): the rest of this
    section applies, unchanged. A timer over the row that does exist (the class, its end time) is
    one of the options to list for the user; do not choose it unasked.

THE UNDERLYING FACT: every LogicBank rule type — Rule.sum, Rule.count, Rule.formula,
Rule.constraint, Rule.row_event, Rule.early_row_event, Rule.commit_row_event,
Rule.after_flush_row_event — fires only in reaction to a row being inserted, updated, or
deleted. There is no rule type, and no mechanism in the DSL, that fires on a row FAILING to
arrive by some deadline. This is not a missing feature to work around with a cleverer rule —
it is structural: rules react to writes, and "nothing was written" produces no event of any
kind for any rule to react to.

DETECTION: any requirement phrased as "no-show," "absent," "missed deadline," "failed to
respond," "did not renew," or any condition defined by the NON-occurrence of an expected row
within a time window. For each such clause, ask explicitly: "does this depend on a row that
gets written, or on a row that's expected but might never be written?" If the latter, a
Rule.count/Rule.constraint/etc. downstream of that row (e.g. `where=status=='absent'`) is fine
ONCE the row exists — but nothing in the rules layer can be the thing that WRITES that row when
a deadline silently passes with no activity.

❌ WRONG — assuming the presence of a `status` column with an 'absent'/'no_show'/etc. value
means the feature is complete, without checking whether anything ever sets that value outside
of hand-seeded test data:
    Rule.count(derive=Patient.consecutive_absences, as_count_of=Attendance,
               where=lambda row: row.status == 'absent')
    # ^ Correct AS A RULE (modulo the streak issue above) — but if nothing outside seed data
    # ever INSERTS an Attendance row with status='absent', this rule has no real trigger path.
    # It only ever "works" against demo data, never against live usage.

REAL FAILURE CASE (heartfit_companion, Sep 2026): `Attendance.status` supports
'attended'/'absent'/'excused', and `exertion_dropoff.py`'s Rule.count and after_flush_row_event
were both written correctly against that column. But searching the entire generated project,
the ONLY place `status='absent'` was ever written was two hardcoded rows in the seed script.
There was no API endpoint, no scheduled/periodic job, and no event tied to
`ClassSchedule.end_time` elapsing that would ever produce a real `absent` row in operation. A
patient who is scheduled and simply doesn't show up generates NO ROW AT ALL — nothing "fails to
post" that a rule could react to. The entire alert chain was correct in isolation and
untriggerable end-to-end.

✅ CORRECT — treat the missing-row case as a BLOCKING design question, not a detail to flag
and route around. Do NOT implement the reactive rule while this question is unresolved —
write the ad-lib and a FIXME, and STOP on this clause:

  ⛔ DO NOT choose a trigger mechanism and wire code to it (e.g. `Rule.early_row_event(
  on_class=Attendance, ...)` assuming a synthesized absent row will exist). That silently
  forecloses other, possibly better-fitting strategies before the user has said which one
  matches their actual system — the same class of unrequested-design-decision problem this
  whole file exists to catch elsewhere (see the streak pattern above: don't guess).

  ⛔ ALSO DO NOT implement the reactive half either (the streak/threshold/alert logic that
  fires once a qualifying row exists) and consider the clause "done modulo the trigger."
  This is a STRICTER rule than it sounds, and it is not just about avoiding a bad guess —
  it is about what implementing the reactive half, on its own, actually communicates and
  invites. The reactive logic's own correctness is not in question here; the question is
  whether its input will ever exist in production. Building and testing the reactive half
  first produces a subtle, worse failure than skipping it: it manufactures the APPEARANCE
  of a working, verified feature, and the verification is structurally blind to the actual
  gap — any test of the reactive logic necessarily inserts the row by hand (there is no
  other way to test it yet), so the test can only ever confirm "the code reacts correctly
  to a row," never "the row will exist." A passing test, an ad-lib footnote, and 30+ lines
  of carefully-engineered accumulator logic together read as "this feature works" to
  anyone who didn't read the footnote closely — that is worse than an honest gap, because
  it looks finished. Confirmed real case (health_fit, Sep 2026): a full streak accumulator
  was built and empirically verified (via hand-seeded rows) to correctly build, reset, and
  restart a consecutive-absence count — genuinely correct code — while the question of
  what ever produces a real absent row remained completely unresolved and was never once
  exercised by that verification. The requirement this rule serves ("alert after N missed
  classes") is not implementable until that question is answered, because the answer may
  change what "reactive logic" even means — see option (c) below, which is not a variant of
  the same accumulator, it is a different computation entirely.

  Candidate strategies exist — write them in `ad-libs.md` as OPTIONS for the user to choose
  from, not as a menu to silently pick from and build toward:
  (a) A companion write path: a scheduled job or an event tied to some OTHER row's write
      (e.g. a "close out this class" action, or a nightly sweep) that diffs "who was
      expected" against "who checked in" once a deadline passes, and explicitly INSERTS the
      missing-row fact (e.g. `Attendance(status='absent')`). In a project, the scheduled part is a
      Timer in timers/ (tasks_and_timers.md), not a hand-written thread or cron job — a rule only
      takes over once that row exists.
  (b) An external system (front-desk check-in app, coordinator UI, partner feed) is solely
      responsible for writing the negative-fact row; this project's rules only react to it
      once written.
  (c) If devices/wearables in this domain report in periodically (a heartbeat/sync, not an
      attendance record), the natural design may not involve synthesizing an absence row at
      all — it may mean watching for the ABSENCE of that periodic signal (last-seen timestamp
      + a check against elapsed time), a fundamentally different computation from (a)/(b),
      not just a different way of populating the same accumulator. Whether this applies
      depends on facts about the actual system (does anything ping in periodically?) that
      are not yet known and must not be assumed either way.
  There may be other strategies specific to the domain — this list is not exhaustive.

  What TO do instead: write a 🔴 Review Required entry in `ad-libs.md` naming the gap,
  listing the candidate strategies, and stating plainly that this clause is NOT implemented
  pending the user's decision. Add a `# FIXME: <use_case> clause N not implemented — see
  ad-libs.md, missing-row trigger mechanism not yet decided` comment at the point in the
  logic file where the rule would go, so a reader of the code (not just the ad-lib) sees the
  gap immediately. Do implement every OTHER clause in the same requirements.md that does not
  depend on this open question — this blocks only the clause(s) whose correctness depends on
  the missing-row mechanism, not the whole use case.

=============================================================================
🗂️ FILE ORGANIZATION: Complete Example with Directory Structure
=============================================================================

When given a prompt with context phrase and multiple use cases, create organized structure:

Example Prompt:
```
When Placing Orders, implement Requirement: Check Credit:

1. The Customer's balance is less than the credit limit
2. The Customer's balance is the sum of the Order amount_total where date_shipped is null
3. The Order's amount_total is the sum of the Item amount
4. The Item amount is the quantity * unit_price
5. The Product count_suppliers is the sum of the Product Suppliers
6. Item unit_price copied from the Product

Use case: App Integration

1. Send the Order to Kafka topic 'order_shipping' if the date_shipped is not None.
```

Response Structure:
```
logic/logic_discovery/
  place_order/
    __init__.py
    check_credit.py
    app_integration.py
```

File: logic/logic_discovery/place_order/__init__.py
```python
# Empty file - makes this a Python package for auto-discovery
```

File: logic/logic_discovery/place_order/check_credit.py
```python
"""
Check Credit Use Case - Business Logic Rules

Natural Language Requirements:
1. The Customer's balance is less than the credit limit
2. The Customer's balance is the sum of the Order amount_total where date_shipped is null
3. The Order's amount_total is the sum of the Item amount
4. The Item amount is the quantity * unit_price
5. The Product count_suppliers is the sum of the Product Suppliers
6. Item unit_price copied from the Product

version: 1.0
created: [ISO datetime, e.g. 2026-06-09T14:30:00]
created_by: [AI model, e.g. claude-sonnet-4-6] ([user email])
"""

from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    """Business logic rules for Check Credit use case."""
    
    Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)
    Rule.sum(derive=models.Order.amount_total, as_sum_of=models.Item.amount)
    Rule.formula(derive=models.Item.amount, as_expression=lambda row: row.quantity * row.unit_price)
    Rule.copy(derive=models.Item.unit_price, from_parent=models.Product.unit_price)
    Rule.count(derive=models.Product.count_suppliers, as_count_of=models.ProductSupplier)


=============================================================================
🪣 EXTENDED RULE: insert_parent — Auto-Created Bucket/Rollup Rows
=============================================================================

**Pattern:** a parent row keyed by a value computed on the child (often a composite natural
key like `(sales_rep_id, year_month)`) does not need to be pre-seeded. The first child insert
for a given key auto-creates its parent "bucket" row; every later child for the same key
adjusts that existing bucket — it is NOT recreated.

**🚨 DETECTION — use `insert_parent=True` (not a plain `Rule.sum`/`Rule.count`) when:**
- A rollup/bucket parent is identified by a key that only exists once children start arriving
  (e.g. "monthly sales total per rep" — there is no `SalesRepTotal` row for a given rep/month
  until the first `Order` for that rep in that month is placed)
- The prompt describes the bucket as something that "shows up" or "accumulates" rather than
  something pre-existing to look up

**Example — `SalesRepTotal(sales_rep_id, year_month)` monthly bucket**
(`samples/data_modeling/basic_demo_sales_by_month`):

```python
Rule.sum(derive=models.SalesRepTotal.total_amount, as_sum_of=models.Order.amount_total,
    insert_parent=True)

Rule.count(derive=models.SalesRepTotal.order_count, as_count_of=models.Order,
    insert_parent=True)
```

Placing an `Order` for a sales rep auto-creates `SalesRepTotal` on first reference for that
rep/month, and adjusts it (not re-creates it) on every later order for the same rep/month. The
bucket is never explicitly inserted by application code — the rule engine creates it the first
time it's needed, from the FK/natural-key values already present on the child row being
inserted.

**⚠️ The composite key must be fully set BEFORE row construction, not set late by an event:**
If a component of the parent's natural key (e.g. a computed `year_month` bucket key) is set by
an `early_row_event` or stamping handler rather than being present at the child row's
construction time, `insert_parent` can silently fail to find/create the correct parent — this
was a real LogicBank engine bug (two bugs, actually: a relationship-setter side effect that
nulled the child's own composite-FK columns, and the aggregate-adjustment code path silently
giving up when no parent was found instead of honoring `insert_parent=True`), fixed in
**LogicBank 1.34.0**. If your project's `logicbank` package predates that version, either set
every composite-key component at construction time (not in a later event) or upgrade.
`basic_demo_sales_by_month`'s own stamping handler
(`logic/logic_discovery/system/all_classes_stamping.py`) sets `Order.CreatedOnYearMonth`
generically, cross-cutting — confirm your `pip show logicbank` is `>=1.34.0` before relying on
a similarly late-set key component.

**LogicBank 1.34.05 fixes two more `insert_parent` cases** — do not pre-create bucket rows to work around them:
- several new children of the same new parent in ONE transaction (for example a seed or batch that commits a whole
  day of orders at once): the first child creates the parent, the others reuse it (was: `UNIQUE constraint failed`)
- an UPDATE that moves a child to a parent that does not exist yet (for example a backfill that sets a day key on
  existing rows): the parent is created (was: `Unable to Adjust Missing Adopting Parent`)

**LogicBank 1.34.07: the parent's key need not be its primary key.** A summary keyed by a generated id (typical of
legacy schemas) works through a relationship declared on its grouping key: see "Application-generated keys" below.

**`insert_parent` is rare — do not reach for it by default.** Per `Rule.sum`/`Rule.count`'s own
parameter doc: "Do not use unless directly requested." The overwhelming majority of
parent/child aggregates have a parent that already exists (a `Customer` placing an `Order`,
a `Course` with `Enrollment` rows) — `insert_parent=True` is specifically for the
bucket/rollup-row case where the parent's own existence is itself implied by the first
qualifying child, not stated anywhere else in the prompt.

=============================================================================
🔑 APPLICATION-GENERATED KEYS ("honorary autonums") — string / UUID primary keys
=============================================================================

**Detection:** a primary key that is a string the legacy APPLICATION generates, not the database and not a person:
`VARCHAR(32)` holding 32 hex characters (eg a legacy `get_uuid()`), `VARCHAR(36)` UUIDs, a `CHAR(n)` id built by a
sequence routine. Typical of legacy schemas (keep them: see extraction.md, "The dev database"). A key a person types
(a product code, a country code) is a NATURAL key: never generate it.

**1. Generate the key for every insert path** — in `database/customize_models.py` (it survives rebuilds), in the legacy
format, so new rows match the rows the legacy system wrote. Without it, every API client, event and test has to invent
keys, and an event that creates a row (find-or-create, Allocate) cannot create one.

```python
import uuid as _uuid
from sqlalchemy import ColumnDefault as _ColumnDefault, String as _String

def _legacy_uuid() -> str:
    """A new 32-character key, in the format of the legacy get_uuid() (eg UUID, no dashes, upper case)."""
    return _uuid.uuid4().hex.upper()

for _cls in list(models.Base.registry._class_registry.values()):
    _table = getattr(_cls, "__table__", None)
    if _table is None:
        continue
    _pk = list(_table.primary_key.columns)
    if len(_pk) == 1 and isinstance(_pk[0].type, _String) and _pk[0].type.length == 32 and _pk[0].default is None:
        _pk[0].default = _ColumnDefault(_legacy_uuid)
        _pk[0].default._set_parent(_pk[0])
        _cls._s_upsert = False   # SAFRS: a POST without the key would otherwise look the row up by the missing key
```
Adapt the length test and the format to the legacy generator. `_s_upsert = False` is required: the API accepts
client-supplied ids, and without it a POST that omits the key fails (`KeyError: '<pk>'`). A client may still send its
own key. Verify with a POST that omits the key.

**A relationship written by hand is declared on BOTH classes**, each naming the other in `back_populates` (also when
`viewonly=True`), as in the example in 2. below. With only the parent's side, everything works until the child class gets
its first rule; then every change to the parent fails with `Relationship is missing 'back populates'`. The fix is the
second side of the relationship. ❌ Do not drop the rule, or move its logic to an event, to make the error go away.

**2. Group-by summaries over a surrogate-keyed table: `insert_parent` over a relationship on the natural key**
(LogicBank >= 1.34.07). The summary is keyed by a generated id and identified by a natural key (eg an order tax summary `C_ORDERTAX`:
key `c_ordertax_id`, unique on `(c_order_id, c_tax_id)`); the child has no column holding the id. Keep the legacy key
(do not make the natural key the primary key: that reshapes the production schema) and:
- declare a relationship on the natural key in `customize_models.py` (model only, no schema change):
  ```python
  _join = ("and_(foreign(COrderlinetax.c_order_id) == COrdertax.c_order_id, "
           "foreign(COrderlinetax.c_tax_id) == COrdertax.c_tax_id)")
  models.COrderlinetax.c_ordertax = relationship("COrdertax", primaryjoin=_join, back_populates="OrderLineTaxList", overlaps="...")
  models.COrdertax.OrderLineTaxList = relationship("COrderlinetax", primaryjoin=_join, back_populates="c_ordertax", overlaps="...")
  ```
- declare the sums and counts over it with `insert_parent=True`:
  ```python
  Rule.sum(derive=models.COrdertax.taxbaseamt, as_sum_of=models.COrderlinetax.taxbaseamt, child_role_name="OrderLineTaxList", insert_parent=True)
  ```
  LogicBank finds the summary by the join columns (a row created earlier in the transaction, else a query) and
  creates it when missing, setting only the join columns; its id comes from step 1.
- add an `early_row_event` on the summary, for inserts, that fills its other required columns (client, org, user,
  a line number): `insert_parent` cannot know them.
- if the legacy deletes the summary at zero, add a `commit_row_event` on the summary that deletes it.

The grouping key need not be declared unique in the legacy schema: it is the WHERE clause of the legacy upsert (or the
GROUP BY of a batch job). Declaring the relationship is enough. If the child already has a foreign key to the summary's
primary key, use `insert_parent` as usual (no relationship to declare).
REAL CASE (an ERP modernization, Nov 2026): the guide said "the summary's key must be its primary key"; the build asked, kept the
UUID key and wrote the find-or-create as an event. LogicBank 1.34.07 then made `insert_parent` find a parent by a
non-primary key, and the event shrank to filling the summary's required columns. Test: LogicBank
`examples/insert_parent_unique_key`.

=============================================================================
💳 EXTENDED RULE: Allocate (Provider → Recipients)
=============================================================================

**► Full reference: `docs/context/allocate.md` — READ THAT FILE for all variants, examples, and pitfalls.**

**Pattern:** A Provider allocates an amount to a list of Recipients, creating Allocation (junction) rows.
Common in ~1/3 of applications. Supports both draining (payment→orders) and proportional (charge→depts→GL) variants,
including cascade (two-level) allocation.

**Wiki:** https://github.com/valhuber/LogicBank/wiki/Sample-Project---Allocation

**🚨 DETECTION — use Allocate (not copy+formula) when:**
- An insert must automatically *create* allocation child rows
- "distribute/allocate/split [amount] to [recipients]" appears in the prompt
- "charges flow to departments, then to GL accounts" (cascade)
- "each dept covers X% of the cost"

**Required import:**
```python
from logic_bank.extensions.allocate import Allocate
```

**Minimal declaration:**
```python
Allocate(provider=models.Payment,
         recipients=unpaid_orders,           # function returning list of recipient rows
         creating_allocation=models.PaymentAllocation,
         while_calling_allocator=my_allocator)  # optional; omit to use default (AmountUnAllocated pattern)
```

**► See `docs/context/allocate.md` for:**
- Variant A — Classic draining (Payment → Orders), including `AmountUnAllocated` pitfall
- Variant B — Proportional percent-based (Charge → Departments)
- Variant C — Cascade two-level (Charge → Depts → GL Accounts), complete working example

=============================================================================
🔄 AFTER DATABASE SCHEMA CHANGES: Rebuild to Sync Admin App and DBML Diagram
=============================================================================

**Trigger:** Any time you add tables, columns, or relationships to the database
(via SQLite DDL, Alembic migration, or direct schema edit), the project's
generated artifacts become stale and must be rebuilt.

**Command — run from the project's parent directory:**
```bash
ApiLogicServer rebuild-from-database --project_name=<YourProject> --db_url=<same-db-url-used-to-create>
```

**What rebuild-from-database updates:**
| Artifact | Location | What changes |
|---|---|---|
| SQLAlchemy models | `database/models.py` | New tables/columns added as classes/attributes |
| Admin app | `ui/admin/admin.yaml`, or `ui/admin/admin-merge.yaml` if it was edited | New tables/columns (see below) |
| DBML diagram | `docs/db.dbml` | New tables and relationships reflected; paste to dbdiagram.io |

**IMPORTANT — admin.yaml is user-owned:**
- `admin.yaml` is designed to be customized (column order, labels, search/sort, hiding fields)
- `rebuild-from-database` replaces `admin.yaml` itself ONLY if nobody has edited it since it was generated (its hash
  still matches `admin.yaml.generated`); it keeps the old one as `admin.yaml.bak`. Nothing to offer then.
- If `admin.yaml` was edited, it writes `admin-merge.yaml` instead and leaves `admin.yaml` alone
- After rebuild, if `admin-merge.yaml` exists, offer the user a swap with this message:

  ⛔ NEVER copy admin-merge.yaml to admin.yaml without explicit user confirmation — no exceptions.

  ---
  📋 **Admin UI update available**

  `rebuild-from-database` generated `ui/admin/admin-merge.yaml` — a fresh Admin UI config
  reflecting your updated schema (new tables, new columns). It does NOT overwrite `admin.yaml`
  directly because you may have customized it.

  Your options:
  - **Replace** — I'll back up `admin.yaml` → `admin.yaml.bak`, then copy `admin-merge.yaml` → `admin.yaml`. Fastest path; any prior customizations will need to be re-applied.
  - **Merge manually** — open both files side-by-side and copy the new sections you want. Preserves your customizations.

  Want me to do the backup and replace?
  ---

- If user says yes: copy `admin.yaml` → `admin.yaml.bak`, then copy `admin-merge.yaml` → `admin.yaml`
- If user says no: remind them `admin-merge.yaml` is waiting whenever they're ready

**Typical post-schema-change workflow:**
```
1. Apply DDL (e.g., sqlite3 db.sqlite "ALTER TABLE ...")
2. genai-logic rebuild-from-database --db_url=sqlite:///database/db.sqlite
3. Verify: database/models.py has new class/attribute
4. Verify: docs/db.dbml shows new table/relationship
5. Offer admin.yaml swap (see above) — backup + replace, or leave for manual merge
6. Add logic rules in logic/logic_discovery/<name>.py
7. ⚠️ If any new rule is Rule.sum/Rule.count/Rule.formula ON A TABLE THAT ALREADY
   HAS ROWS — initialize the new column for those existing rows (see below).
   Do NOT skip this even if the new rule "looks like" it only matters going forward.
```

**⚠️ CRITICAL — initialize derived columns for pre-existing rows (NOT just new-project checklist item):**

`Rule.sum`/`Rule.count`/`Rule.formula` only derive a value when the row (or a row in its
dependency chain) is INSERTED or UPDATED. A brand-new derived column added via `ALTER TABLE`
to a table that already has rows is `NULL` (or its column default) for every existing row —
it is NOT retroactively computed by the rule engine. This is the same underlying fact as the
"Adjustment Assumes the Starting Value Is Already Correct" caveat above, but it applies more
broadly than aggregate adjustment: it's true for `Rule.formula` too, and it applies every
single time a new derived column is added to a table with existing data — not just when
using the Insert-Only Constraints pattern.

**REAL FAILURE CASE:** Adding `Customer.order_count`/`Customer.past_due_letter_count` (both
`Rule.count`) via `ALTER TABLE` to an existing `basic_demo` database, then declaring
`Rule.constraint(calling=...)` comparing `row.order_count > old_row.order_count` — the very
first POST to an unrelated table (`PastDueLetter`) crashed with
`'>' not supported between instances of 'NoneType' and 'NoneType'`, because pre-existing
Customer rows had never been touched since the `ALTER TABLE`, so both columns were still
`NULL`. Fixed with null-safe defaults (`row.order_count or 0`), but the better fix is to
never let the column be `NULL` for existing rows in the first place.

**THE FIX — pick ONE of these, do it right after `rebuild-from-database`, before writing rules that read the new column:**

1. **Best: trigger a no-op UPDATE on every existing parent row**, so LogicBank derives the
   column via its normal insert/update path (guarantees correctness — reuses the ACTUAL rule
   logic, not a hand-written approximation of it):
   ```python
   # one-time script, run once after adding the new Rule.count/sum, via the API or a
   # Flask-context script (see database/test_data/alp_init.py pattern) — NOT raw SQL:
   for customer in session.query(models.Customer).all():
       customer.name = customer.name  # no-op attribute touch — still triggers rule re-derivation
   session.commit()
   ```

2. **Acceptable: a one-time raw-SQL backfill**, if the derivation is simple enough to
   hand-write correctly (e.g. a straightforward `COUNT(*)`/`SUM(...)` matching the rule's
   `where=` clause exactly):
   ```sql
   UPDATE customer SET order_count = (SELECT COUNT(*) FROM "order" WHERE customer_id = customer.id);
   UPDATE customer SET past_due_letter_count =
       (SELECT COUNT(*) FROM past_due_letter WHERE customer_id = customer.id AND resolved = 0);
   ```
   Risk: this duplicates the rule's logic by hand — if the `where=` clause is later changed,
   this backfill SQL silently goes out of sync. Prefer option 1 when practical.

3. **Minimum — null-safe defensively, if backfill isn't possible right now:** any rule that
   reads a possibly-NULL derived column (especially in a comparison like `row.count >
   old_row.count`) must guard with `or 0`. This avoids the crash but does NOT fix the
   underlying wrong/absent value — existing rows still show `order_count: null` in the API
   until they're next touched. Use this as a stopgap, not a substitute for options 1/2.

**When this applies:** every time `rebuild-from-database` (or a manual DDL + rebuild) adds a
`Rule.sum`/`Rule.count`/`Rule.formula` column to a table with pre-existing rows — this
includes System Creation Services iterations on an already-seeded database (like
`basic_demo`), not just brand-new schemas. New-project workflows starting from an empty/seed
database don't hit this (no pre-existing rows to be stale) — but any iteration that adds
logic to an already-populated table does.

**Example — after adding a PaymentAllocation table:**
```bash
# 1. Apply schema change
sqlite3 database/db.sqlite "CREATE TABLE PaymentAllocation ..."

# 2. Rebuild (run from parent directory of project)
ApiLogicServer rebuild-from-database --project_name=MyProject \
    --db_url=sqlite:///database/db.sqlite

# 3. New docs/db.dbml will include PaymentAllocation and its foreign keys
# 4. New ui/admin/admin.yaml will have a PaymentAllocation section
```