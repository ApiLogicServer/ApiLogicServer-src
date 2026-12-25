---
title: Logic Patterns - recognize them, named or not
version: 1.8 (Dec 24 2026) - Latest child; Existence check uses collect=True (LogicBank 1.36.05). 1.7 (Dec 24 2026) - Reasons on the row; Show all errors is the default for several checks in one save. 1.6 (Dec 24 2026) - Conditional row (a row that exists only while a condition holds). 1.5 (Dec 23 2026) - Task and Deadline patterns (tasks_and_timers.md); Absence of an event: a deadline on a row that exists is a Deadline. 1.4 (Dec 15 2026) - Clone made explicit (a self foreign key; cloning is an insert that sets it; nest_level guard; nw example). 1.3 (Dec 14) - Keep if blank, Required fields, Show all errors, Clone (LogicBank 1.36.00); sample demo_form_validation
used_by: .github/copilot-instructions.md ("implement reqs", Phase 1) and implement_requirements.md (ad-libs template)
human_version: https://apilogicserver.github.io/Docs/Logic/#logic-patterns-name-them-in-your-requirements
---

# Logic Patterns: recognize them, named or not

Plain rules come from plain sentences: "the balance is the sum of the unpaid orders" is a sum. The patterns below go
beyond a single rule. Each one changes the schema or calls for a specific construct, and a requirement often
describes it **without naming it**. Written literally, such a requirement becomes procedural code (dicts, events,
queries); recognized, it becomes the construct below.

**When to read this:** in Phase 1 of "implement reqs" (schema impact), before the DDL list is written. Most patterns
add tables or columns, so they belong on the one DDL list.

**What to do with each requirement:**

1. Compare it with the **Say it** and **Also sounds like** columns. Match the meaning, not the words.
2. On a match, use the construct, and add its schema to the DDL list. **Where it is explained** gives the detail; read
   that section before writing the logic.
3. Record it in ad-libs.md, under **Patterns recognized** (Pre-Coding Analysis):
   - the requirement named the pattern: nothing to record;
   - it did not, and the reading is clear: 🟡, with the phrase that matched;
   - it did not, and the reading is a judgment call: 🔴, with the phrase and the alternative you rejected.
4. A phrase that looks like a pattern, implemented with plain rules instead: say why, as a 🟡.

## The patterns

| Pattern | Say it | Also sounds like | Construct | Where it is explained |
|---|---|---|---|---|
| **States** | "Submit changes an Order from Started to Submitted; Ship needs Paid" | a Mermaid `stateDiagram` (each arrow is a transition: `action [condition]`); "once the manager signs off, it goes to the warehouse"; "it can't ship until it's paid"; "the customer hands it in when done"; named steps, buttons, an approval pressed on the row itself (a queue, an assignee or a deadline makes it a Task) | `Rule.state`: tables sys_<col>_state and sys_<col>_transition (like sys_config), the state column a foreign key; actions as buttons | logic_bank_api.md, "Work in Progress, then Actions" |
| **Ready flag** | "Orders are edited over time, then made ready" | "draft"; "when they're done, then check it"; one yes/no step, no buttons | a boolean column, rules gated on it (the simplest form of States) | logic_bank_api.md, "Work in Progress, then Actions" |
| **Lock** | "Once Submitted, the Order cannot change" | "after it's sent, no edits"; "frozen once approved" | one constraint per table (`are_attributes_changed`), gated on the state | logic_bank_api.md, "Work in Progress, then Actions" (4) |
| **Audit** | "Every change to credit limit is recorded, with the old value, who and when" | "we need to see what it used to be"; "history of changes"; "who changed it" | an audit table, filled by `copy_row` or an event | logic_bank_patterns.md, PATTERN 3c |
| **Keep if blank** | "A field left blank on the form keeps its stored value" | "only overwrite what they filled in"; legacy code: `if new is None: new = old`, field by field | `RuleExtension.keep_old_if_empty(on=, columns=)`; a 🔴 ad-lib (users cannot clear those fields) | logic_bank_api.md, "FORM PATTERNS AND LogicRow HELPERS" |
| **Required fields** | "To submit, a Declaration needs a location and a value" | "mandatory"; "must be filled in before ..."; "required when the country is US"; a validation routine that checks fields one by one | `Rule.required(on=, columns=, when=)`; `nullable=False` only if required from the first insert | logic_bank_api.md, `Rule.required` |
| **Show all errors** | "Report every problem at once, not just the first" | "list all errors"; legacy code that collects messages into a list, then raises; several checks on one form or one submit | `collect=True` on `Rule.constraint` (the default for `Rule.required`), unless the requirement says to stop at the first; never a validation service | logic_bank_api.md, `Rule.constraint` (collect) |
| **Reasons on the row** | "An Order shows every reason it cannot be submitted" | "not available while ...: <reason>"; "why is the button disabled?"; a function that appends to a list of reasons, or joins messages | a `Rule.formula` per reason (a column each) and one that joins them; never a function. If the reasons are needed only when the user saves: Show all errors | logic_bank_api.md, "REASONS" |
| **Clone** | "Copy a Declaration, with its lines and parties" | "duplicate"; "start from an existing one"; "copy as new" | Two parts. (1) Schema: a **foreign key to the same table** (`copied_from_id`, added in Phase 1 like any foreign key; it gives the event its relationship). (2) Cloning is an **ordinary insert** that sets it: POST a new row naming the one it copies, with no clone endpoint or custom method. Then one event, `when_condition` the key is set, at `nest_level == 0`, calling `logic_row.copy_children`; the copied children run their own rules | logic_bank_api.md, "FORM PATTERNS AND LogicRow HELPERS"; examples: nw `logic/logic_discovery/order_clone/clone_order.py` (`Order.CloneFromOrder`), demo_form_validation |
| **Stamping** | "Every row records who created and last changed it, and when" | "we need to know who entered each order"; "last modified by" | configure `logic/logic_discovery/system/all_classes_stamping.py`, once; never in a use case | logic_bank_patterns.md, PATTERN 3c (stamping note) |
| **Types** | "Employees are hourly or salaried; only salaried have a salary" | "contractors don't get benefits"; "wholesale customers get a different price"; "some X also have Y" | one table with a type column; per-type columns, rules and `show_when` | .github/copilot-instructions.md, Step 4d (type hierarchy) |
| **Disbursal** | "A payment is applied to the open invoices, oldest first, until used up" | "spread the payment across what they owe"; "split the charge over the departments" | `Allocate` | allocate.md |
| **Running balance** | "Units in stock go down when an order ships" | "the account balance"; "credit used"; a stored amount others add to and take from | a ledger table and a `Rule.sum` over it, never a stored value set by events | logic_bank_api.md, "Running Balances ... a LEDGER, summed" |
| **Constants** | "Orders over 10 green units need review (10 is policy)" | a rate, threshold, limit or date fixed by policy, not by each row | a `sys_config` column, read with `SysConfig.current()` | implement_requirements.md, "SysConfig: Runtime-Configurable System Constants" |
| **Lookup** | "Tax depends on the customer's region" | a classification, rate or schedule by category | a lookup table, an integer foreign key, a copy | implement_requirements.md, "Create Lookup Tables for Rates, Classifications, and Schedules" |
| **Snapshot vs. live** | "The Item price is the Product price when ordered" | "the price must not change if the catalog changes later" (snapshot); "always the current price" (live) | `Rule.copy` (snapshot) or a formula reading the parent (live) | logic_bank_api.md, `Rule.copy` |
| **Existence check** | "An Order must have at least one Item" | "can't submit an empty order"; "only if it has any" | a `Rule.count` and a constraint, never a query; with `collect=True` for "at least one" checked at insert (LogicBank 1.36.05) | logic_bank_api.md, `Rule.count`, `Rule.constraint` (collect) |
| **Conditional row** | "An Order has a customs form only if it has a hazardous Item" | "otherwise there is none"; "remove it when no line needs it"; legacy code that deletes and re-inserts a row on each save, under an `if` | a `Rule.count` of what the condition depends on (`hazardous_item_count`), and a `commit_row_event` on the parent, `when_condition` the count is 0, that removes the row (a commit event: on insert, the children are counted after the parent's own logic). The API only maps the row's fields; if it also decides, a later change to the Items leaves the row behind. Remove it with `logic_row.delete(reason="...", row=the_row)`, which runs the deleted row's own logic, so sums and counts it feeds are adjusted (LogicBank 1.36.04 or later; `session.delete` in a commit event does not). To refuse instead of remove (a 🔴 ad-lib if the requirement does not say which): a constraint | logic_bank_api.md, `Rule.count`, `commit_row_event` |
| **Integration** | "When an Order is Shipped, publish it to Kafka" | "tell the warehouse system"; "send a message when ..." | `after_flush_row_event` with a `when_condition` | logic_bank_api.md, `after_flush_row_event`; eai_subscribe.md (incoming) |
| **Request pattern** (judgment calls) | "Choose the best supplier for each Item" | "pick", "decide", "recommend", "the cheapest that can deliver by ..."; "send an email offering a discount" (finding the overdue orders is a Deadline) | a row is created to run a service (AI, email, MCP): the service decides, rules check | RequestObjectPattern.md |
| **Grandfather clause** | "Customers with unresolved past-due letters cannot place new orders" | "block new X while Y is open"; "don't retroactively invalidate existing X"; a gate on new inserts by a count of related rows | `Rule.constraint(calling=)` on the PARENT comparing a child count with its old value (`row.order_count > old_row.order_count`); never a constraint on the child | logic_bank_api.md, "Insert-Only Constraints (Grandfather Clauses)" |
| **Buckets** | "Total sales per rep per month" | a rollup row "per <key>" that does not exist until the first child arrives; "shows up", "accumulates" | `insert_parent=True` on the `Rule.sum` / `Rule.count`; the key components set at construction | logic_bank_api.md, "EXTENDED RULE: insert_parent" |
| **Streaks** | "Alert after 3 consecutive missed classes" | `consecutive_*`, `streak_*`, "in a row", even when the requirement says "count" | not `Rule.count` (it never resets): two parent columns and an early event on the child | logic_bank_api.md, "Running Streaks (Consecutive Counts)" |
| **Latest child** | "A Customer shows its last payment date and amount" | "latest status"; "most recent"; code that loops over the children, or sorts them, to find the last one | the child's `row_event` pushes its values to columns on the parent; the last one wins. Only if the choice depends on the child alone, and children are rarely changed or deleted | logic_bank_api.md, "Latest Child" |
| **Task** | "The opportunity goes to the approver team for approval; Mark Paid needs it approved" | "sent to <role or team> for approval"; "the manager must sign off"; "assigned to"; "approvers work from a queue"; "escalate if not approved"; work that goes to someone other than the person editing the row | a `sys_task_<process>` table (FK to its subject, `task_status` under `Rule.state`: Queued, Claimed, the decisions), created by an event when the subject reaches its state; claim, release, decide; snapshots at open and close; the decision requests the subject's action. Not a request-pattern table: no `request` column | tasks_and_timers.md, section 1 |
| **Deadline** | "If not decided within 3 days, escalate to Pat" | "past due 30 days after it ships"; "remind after 2 days"; "expires after"; "if unpaid by the due date, email the customer"; "did not respond within 5 days" (on a row that exists) | a date column (never a late flag or an age), set by a formula; a `DeadlineTimer` in `timers/` that requests an action; an event that handles it. A block ("no new orders while one is past due") is a constraint on the dates, no timer | tasks_and_timers.md, section 2 |
| **Absence of an event** | "A patient who doesn't show up is a no-show" | "no-show"; "missed the class"; "did not renew"; a row that is **expected but never written** | no rule fires on a row that never arrives: do not implement the clause; write a 🔴 ad-lib listing who could write the row (a timer over the row that does exist, a job, an external system) and a FIXME. A deadline on a row that **exists** is a Deadline, above | logic_bank_api.md, "Absence of an Event"; tasks_and_timers.md, section 4 |
| **Generated keys** | "Primary keys are 32-character UUIDs the application generates" | a `VARCHAR(32)` or UUID primary key in a legacy schema; "group totals per order and tax" keyed by a generated id | a key default in `database/customize_models.py`, in the legacy format, for every insert path; a relationship on the natural key for group-by summaries | logic_bank_api.md, "APPLICATION-GENERATED KEYS" |

## Extending this table (your organization's patterns)

This file is the starter kit. Two ways to change it, both through the Manager's `system/project_context_engineering/`
(copied into every new project's `docs/training/`):

- **Add patterns** (recommended): a file named `logic_patterns_<anything>.md`, for example `logic_patterns_acme.md`,
  with a table in the same columns. Read every such file after this one: its rows are added to these, and a row with the
  same **Pattern** name replaces the row here. Your additions keep working as this starter kit gains rows.
- **Replace the table:** a file named `logic_patterns.md` overrides this one entirely. You then stop receiving new rows.
