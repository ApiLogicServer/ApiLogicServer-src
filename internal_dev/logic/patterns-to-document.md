---
title: Logic patterns - new samples and new rules
date: 2026-12-11
status: notes for later doc work (Docs Logic page, logic_patterns.md, logic_bank_api.md)
---

# Logic patterns: new samples and new rules

Two lists, from a review of the Logic Patterns table (Dec 11 2026):

- **Part A, new samples:** patterns we support (or nearly) but do not document, teach or show.
- **Part B, new rules:** common requirements with no declarative answer today.

&nbsp;

# Part A - New samples (supported, not documented)

The Logic Patterns table (Docs `Logic.md`, "Logic Patterns: name them in your requirements") has 17 rows. These six
are common in business apps, are supported (or mostly), and have no row, no CE guidance and no cited example. Without
guidance the AI improvises, usually with procedural events.

Each needs, when we get to it: a row in the Docs table, a row in gold `prototypes/base/docs/training/logic_patterns.md`
(with the indirect phrasings), and, where marked, a how-to section in `logic_bank_api.md` and a tested example.

&nbsp;

## 1. Delete rules

**Say it like:** "A Customer with Orders can't be deleted"; "deleting an Order deletes its Items"; "posted Invoices are
never deleted, only voided".

**Construct:**

- cascade: the relationship's `cascade="all, delete"` (or `delete-orphan`) in `models.py` / `customize_models.py`;
  LogicBank adjusts the parent's sums and counts as the children go
- restrict: a constraint using the two-argument form, `as_condition=lambda row, logic_row: not logic_row.is_deleted() or row.order_count == 0`
- "never deleted, only voided": a State (`void` action), plus the restrict constraint

**Status:** supported, untaught. `Rule.parent_cascade` exists in LogicBank but is commented out ("disabled, per ORM
support"); the ORM cascade replaced it. **To verify before documenting:** that a constraint runs on delete with
`is_deleted()` true (Rule.commit_constraint says it is not run for deleted rows; check Rule.constraint), and what a
delete of a parent with children does with no cascade declared (nullify, or an FK error).

**Needs:** a short section in `logic_bank_api.md`, and a test.

## 2. Document copy

**Say it like:** "Create an Order from a Quote"; "reorder last month's order"; "a new Project copies its template's
milestones and staff".

**Construct:** `logic_row.copy_children(copy_from=..., which_children=[...])` in a row event on the new parent
(also `RuleExtension.copy_children`). Children are inserted through the rules, so their sums, counts and copies run.

**Status:** supported and tested: LogicBank `examples/copy_children` (Project cloned from a template Project,
MileStones with their Deliverables, and Staff). Not in the CE: `copy_children` does not appear in `logic_bank_api.md`.

**Needs:** a section in `logic_bank_api.md` from that example (row event, `nest_level == 0` guard, the child-list spec).

## 3. Effective dating

**Say it like:** "the tax rate in effect on the order date"; "prices change on January 1"; "the salary band valid at
hire".

**Construct:** a rate table with `valid_from` / `valid_to`; an early event on the child that finds the row in effect
on the document's date and sets its foreign key; then `Rule.copy` (snapshot) of the rate. Changing the date re-runs the
lookup (the event's `when_condition` on the date changing).

**Status:** supported with existing rules, no example. Overlaps the Lookup and Snapshot rows, but the date range is
what people get wrong (a lookup by code alone picks the current rate, not the one in effect).

**Needs:** a section in `logic_bank_api.md` and an example; a constraint on the rate table against overlapping ranges
is part of it (see Part B, Overlap: today it needs a query).

## 4. Hierarchy rollups

**Say it like:** "a Department's budget includes its sub-departments"; "a project's cost includes its sub-projects".

**Construct:** a self-referencing relationship (`parent_department_id`, `remote_side`) and `Rule.sum` of the child
department's total into the parent's (a recursive sum: each level adds its own amount and its children's totals).

**Status:** probably supported, **untested**. LogicBank's `copy_children` example has a self-referencing Project
relationship, but no rule sums over it. **Verify** with a 3-level test (insert, move a department to another parent,
delete) before documenting.

## 5. Numbering

**Say it like:** "invoice numbers are sequential per year, with no gaps"; "line numbers 10, 20, 30"; "order number
ORD-2026-00042".

**Construct:** a counter column on a parent (the year bucket, the Order, or `sys_config`), incremented by an early
event on insert, which also sets the child's number. Not the database autoincrement, which leaves gaps on rollback.

**Status:** no rule type; an event works. "No gaps" is a legal requirement for invoices in many countries, and the
concurrency question (two inserts at once) belongs in the doc: the counter row is updated in the same transaction, so
the second one waits or fails on its lock.

**Needs:** an example, and a concurrency test on a real database (SQLite serializes writes, so it hides the problem).

## 6. Row access

**Say it like:** "sales reps see only their own customers"; "a branch sees its own orders".

**Construct:** a security grant with a filter (`security/declare_security.py`), not logic.

**Status:** supported (security). The pattern row only routes it: requirements state it alongside logic, and the AI
should not write it as a rule.

&nbsp;

# Part B - New rules (not supported today)

Common requirements that rules do not cover. The first three fit LogicBank as new rule types; the rest are not rules,
and should become "not a rule: do this instead" rows in the Logic Patterns table, so the AI routes them instead of
faking them with events.

&nbsp;

## B1. Min / max / latest (new rule type: highest priority)

**Say it like:** "the customer's last order date"; "the highest bid"; "the earliest due date of the open tasks".

**Why rules don't cover it:** there is no `Rule.min` / `Rule.max`. Sum and count adjust by delta; a max cannot: when
the current maximum is deleted or lowered, the new one is unknown without reading the other children.

**Today:** an event with a session query (stale when children change: the anti-pattern the CE warns against), or a
formula reading a sorted child relationship.

**Proposed:** `Rule.max(derive=Customer.last_order_date, as_max_of=Order.date_ordered, where=...)` and `Rule.min`.
Adjust on insert and on an increase (compare with the stored value); re-query the children only when the row holding
the current extreme is deleted, decreased, or leaves the `where`. Same parameters as sum (`where`, `child_role_name`).

**Why first:** very common, keeps surfacing in builds as stale event code, and fits the existing aggregate machinery.

## B2. Decision tables (new rule type: high priority)

**Say it like:** "Gold customers get 10% on orders of 1000 or more, 5% otherwise; Silver get 3% over 1000"; shipping
cost by region and weight; risk score; approval level; commission rate. Requirements often arrive as a table.

| customer tier | order total | discount % |
|---|---|---|
| Gold | >= 1000 | 10 |
| Gold | any | 5 |
| Silver | >= 1000 | 3 |
| any | any | 0 |

**Why rules don't cover it:** an outcome chosen by matching inputs against rows is not a formula over one row.

**Today:** either a formula with if/elif (reactive, but the table is code: the business cannot see or edit it), or a
lookup table plus an early event that queries the matching row (data, but the matching is hand-written and its
dependency on the inputs is invisible to LogicBank).

**Precedent:** `Rule.state`'s transition table is a decision table: rows are data, matched on (state, action), with
named conditions defined in code.

**Proposed:**

```python
Rule.decision(derive=models.Order.discount_pct, table=models.SysDiscountRule,
              match={"tier": Order.customer_tier, "total": Order.amount_total},
              hit="first")    # rows in priority order; or "unique": two matches is an error
```

- the rows live in a `sys_` table, like the state tables: policy the business edits as data
- column conventions for ranges (`total_min` / `total_max`) and "any" (null)
- reactive to the inputs: they are `row.` references, so a changed tier or total re-derives the outcome
- **design decision: editing the table.** Existing rows keep their derived value (snapshot, like copy) and get the new
  value on their next change. That is usually wanted (an order's discount should not change when policy changes), but
  state it, and offer an explicit re-derive (eg for open orders only)
- effective dating (Part A, 3) becomes a special case: a date-range column in the table
- the traceability report can print the table as the requirement, and the Admin App edits it

**Why high:** the classic business-rules feature (DMN, the decision tables of Drools and other rule products), and
analysts and regulators write requirements this way.

## B3. Overlap / uniqueness among siblings (new rule type, or a constraint helper)

**Say it like:** "a room can't be double-booked"; "rate periods can't overlap"; "one active contract per employee".

**Why rules don't cover it:** the check compares a row with its siblings by a range or a condition, not through a sum
or count on the parent.

**Today:** a constraint with a session query. It works, but it is not reactive to the siblings, and two concurrent
inserts can both pass.

**Proposed:** a constraint form, eg `Rule.no_overlap(validate=Booking, group_by=Booking.room_id,
range=(Booking.start, Booking.end), where=...)`, that queries the siblings excluding the row itself. "One active per X"
is the degenerate case (a count with a where and a constraint already covers it: document that instead). Concurrency
needs a database constraint or lock to be complete; say so in the doc.

&nbsp;

## Not rules: route them

These should not get rule types. Each gets a Logic Patterns row saying what to do instead.

| Pattern | Say it like this | Why not a rule | Do this instead |
|---|---|---|---|
| **Time-triggered** | "invoices overdue after 30 days"; "expire unconfirmed orders after 1 hour" | rules fire on writes; the clock does not write | a scheduled job that writes the row (eg sets `overdue`), then rules react. Today only the "Absence of an event" row hints at this; we have no supported scheduler or example job: consider one |
| **Sequence-dependent totals** | "running balance on each statement line"; "rank of each salesperson" | a row's value depends on its siblings' order, not its parent | compute at read time (a query or view), or store only the parent total |
| **Multi-party workflow** | "assign to a reviewer, escalate after 2 days, notify the next approver" | Rule.state covers one document's states, not inboxes, assignment or timers | not provided; states plus a scheduled job cover simple cases. The Versata process-engine idea, if ever |
| **Cross-service transactions** | "reserve stock in the warehouse system, then charge the card" | rules run inside one database transaction | Kafka plus the Request Pattern; compensation (undo on failure) written by hand |
