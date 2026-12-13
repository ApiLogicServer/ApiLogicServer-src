---
title: Decision Tables - design proposal
status: proposal, not implemented
created: 2026-12-12
---

# Decision Tables: design proposal

A decision table maps inputs to a computed value (~ a formula): given a quantity and a customer tier, the discount
is 10%. It is a formula shorthand, and as restrictive: **one decision derives one column**, its cases written as rows
instead of an if/else ladder. Business users own the rows and change them without a redeploy; the other rules stay as
they are.

**The approach in one line:** a decision table is **a formula whose cases are versioned data**. Each decision gets its own
tables (a version header and its lines), edited in the Admin App or loaded from a file, tested against real rows, approved
by a role, and activated on a date. At runtime a formula looks up the matching line of the version in force.

This follows the `Rule.state` precedent: policy as rows in `sys_` tables, not code.

**Why, over an if/elif in a formula:**

1. **Visual:** the cases read as a table, not a long if/elif ladder.
2. **Owned by business users:** they change the rows without a redeploy.
3. **Checkable:** overlaps and gaps are found by the system, each decided row records the line that decided it, and
   two versions diff as rows. A ladder is checked only by reading it.

The governance (stored tests, what-if, approver other than author) is what makes 2 safe: without it, a row edit is a
production logic change with no review.

&nbsp;

## 1. Schema

### Diagram

Running example: **item_discount** (discount percent from quantity and customer tier).

```mermaid
erDiagram
    sys_item_discount ||--o{ sys_item_discount_line : "has lines"
    sys_item_discount ||--o{ sys_item_discount_test : "has test cases"
    sys_decision_status ||--o{ sys_item_discount : "status"
    sys_decision_status ||--o{ sys_decision_transition : "from / to"
    sys_item_discount_line ||--o{ item : "decided (provenance)"
    item ||--o{ sys_item_discount : "test subject"

    sys_item_discount {
        int id PK
        int version_no "1, 2, 3 (unique)"
        text status FK "draft, approved, retired"
        datetime effective_from "activation: date/time, or now"
        text created_by
        text approved_by
        datetime approved_on
        text notes
        int line_count "Rule.count"
        int failed_test_count "Rule.count"
        datetime lines_changed_on "stamped by any line change"
        datetime tested_on "stamped by a passing test"
        text is_tested "formula: tested_on after lines_changed_on"
        int test_item_id FK "the subject row to try"
        text test_result "the answer, stored here"
    }
    sys_item_discount_line {
        int id PK
        int version_id FK
        int priority "first match wins"
        text qty "condition cell: > 100, 10 <= qty <= 99, blank = any"
        text tier "condition cell: == 'gold', blank = any"
        text discount_percent "output: a value or an expression"
    }
    sys_item_discount_test {
        int id PK
        int version_id FK
        int qty "input"
        text tier "input"
        numeric expected_discount_percent
        numeric actual_discount_percent "derived on evaluate"
        text passed
    }
    sys_decision_status {
        text name PK
    }
    sys_decision_transition {
        int id PK
        text from_state FK
        text action
        text to_state FK
        text condition
    }
    item {
        int id PK
        numeric discount_percent "Rule.formula reads the table"
        int discount_line_id FK "which line decided"
    }
```

### Tables

| Table | One per | Holds |
|---|---|---|
| `sys_item_discount` | decision | **One row per version** of the table: its status, effective date/time, who made and approved it, its test flag and its test subject and result |
| `sys_item_discount_line` | decision | **One row per line** of a version: typed input columns, output columns, priority |
| `sys_item_discount_test` | decision | Test cases for a version: inputs and expected outputs |
| `sys_decision_status`, `sys_decision_transition` | project (shared) | The version life cycle, as `Rule.state` rows; every decision uses the same ones |

**Lines are normalized rows, not a blob.** Why:

- The Admin App edits them with no new UI (the version page has a Lines tab).
- Constraints check each line when it is saved: every cell parses, and uses only declared inputs.
- A decided row records *which line* decided it (`item.discount_line_id`): "why 15%?" has an answer.
- Each line can be audited with `RuleExtension.copy_row`.
- A markdown or CSV file is a way to *load* lines, not how they are stored.

**Each input is a column; each cell is a condition in Python syntax.** The column names the input, the cell holds the
test, and blank means "any":

| cell | means |
|---|---|
| `> 100` | the column name is supplied on the left: `qty > 100` |
| `10 <= qty <= 99` | a full expression, when the input appears in it |
| `'gold'` | a plain value means equality: `tier == 'gold'` |
| `in ('gold', 'silver')` | membership |
| `credit_code > 2 and tier == 'gold'` | a full expression may use any declared input |
| (blank) | any value |

Outputs are a value (`15`) or an expression over the inputs (`qty * 0.1`).

**Restricted Python, parsed, never `eval`'d as written.** When a line is saved, a constraint parses each cell with
`ast.parse(..., mode="eval")` and walks the tree against a whitelist: comparisons, `and`/`or`/`not`, arithmetic,
`in`, constants, and names that are declared inputs or `sys_config` columns. No calls, attributes, subscripts, lambdas
or imports. A cell that fails is rejected with the reason ("`open` is not an input"). Compiled once per version and
cached with it. Python syntax costs business users little (`==` for equals is the one surprise; a plain value avoids
it) and needs no new language.

What the cells give up against typed columns: the database cannot check them, and overlaps cannot be proven by SQL.
The test runs find them instead (section 4).

### DDL (sketch)

```sql
CREATE TABLE sys_decision_status (name TEXT PRIMARY KEY);   -- draft, approved, retired

CREATE TABLE sys_item_discount (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    version_no        INTEGER NOT NULL UNIQUE,
    status            TEXT NOT NULL DEFAULT 'draft' REFERENCES sys_decision_status(name),
    effective_from    DATETIME,
    created_by        TEXT,
    approved_by       TEXT,
    approved_on       DATETIME,
    notes             TEXT,
    line_count        INTEGER DEFAULT 0,      -- Rule.count
    failed_test_count INTEGER DEFAULT 0,      -- Rule.count
    lines_changed_on  DATETIME,               -- stamped by an event on any line insert, update or delete
    tested_on         DATETIME,               -- stamped when a test run passes
    is_tested         TEXT,                   -- formula: 'yes' if tested_on is after lines_changed_on
    test_item_id      INTEGER REFERENCES item(id),  -- the subject row to try (section 4)
    test_result       TEXT                    -- the answer for that row: line matched, value, failed conditions
);

CREATE TABLE sys_item_discount_line (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    version_id       INTEGER NOT NULL REFERENCES sys_item_discount(id),
    priority         INTEGER NOT NULL,
    qty              TEXT,                -- condition cell (Python syntax), blank = any
    tier             TEXT,                -- condition cell; a plain value means ==
    discount_percent TEXT NOT NULL        -- output: a value ('15') or an expression over the inputs
);
```

**One decision, one derived column.** Like `Rule.formula`: the decision is named by the column it derives
(`Item.discount_percent`, see RULE NAMES), and a second decision or formula on that column is a duplicate derivation.

Example lines of one version:

| priority | qty | tier | discount_percent |
|---|---|---|---|
| 1 | `>= 100` | `'gold'` | 15 |
| 2 | `>= 100` | | 10 |
| 3 | `10 <= qty <= 99` | | 5 |
| 4 | | | 0 |

&nbsp;

## 2. Versions

- **A version owns its lines.** Version 3 is the `sys_item_discount` row with `version_no = 3` and its lines.
- **A draft is worked on over several sessions:** edit lines, try a row, run the tests, edit again. Nothing is in force
  until it is approved.
- **"Tested" is a flag, not a state: "nothing changed since the last successful test".** Any line insert, update or
  delete stamps the version's `lines_changed_on`; a passing test run stamps `tested_on`; `is_tested` is a formula
  (`tested_on` after `lines_changed_on`). Approve requires `is_tested`. A flag rather than a state, because a draft
  goes back and forth between tested and changed many times, and the flag stays right without anyone moving it.
- **Life cycle**, as a `Rule.state` on `sys_item_discount.status`, rows in `sys_decision_transition`:

  ```
  draft --approve--> approved --retire--> retired
  ```

  Approve requires: `is_tested`, an `effective_from` (a date/time; "now" is an option on the action), and an approver
  other than the author.
- **Once approved, a version never changes.** A lock constraint (the `Rule.state` lock pattern) rejects line edits on
  an approved or retired version. To change it, the "new version" action copies its lines into a new draft.
- **"In force" is computed, not a stored status.** An approved version is in force from its `effective_from` until a
  later approved version's `effective_from`. Nothing has to change the status when that moment comes (a stored
  `active` status would need a scheduled job: passing time writes nothing, so no rule can fire on it). The Admin App
  can show it as a non-stored attribute (`in_force`, computed on read).
- **Rollback** = approve a copy of the prior version with a new `effective_from` (history stays linear).
- **Cost:** one copy of all lines per version. Decision tables are usually tens to hundreds of lines, so this is cheap
  for complete history. Diffing two versions is comparing two sets of rows.

&nbsp;

## 3. How a table is defined

| Way | How |
|---|---|
| **Offline** | A markdown table (also CSV, xlsx) in `docs/requirements/<name>/`. A loader (CLI command, or a POST to an API) creates a draft version from it. In git: history and review. |
| **Online** | The Admin App: open the draft version, edit its Lines tab. Constraints on the lines check each edit. |
| **AI** | "implement reqs" recognizes a table in the requirements (a new row in `logic_patterns.md`) and creates the schema, the seed version and the formula. It can also draft a table from regulation text. |

&nbsp;

## 4. How it is deployed (no redeploy)

It is data, so nothing is redeployed. What replaces a deploy:

**Authorization** (`security/declare_security.py`):

- an author role inserts and edits draft versions and their lines
- an approver role runs the approve action
- separation of duties, as a constraint on the approve transition: `approved_by != created_by`
  (`Security.current_user_name()`)

**Testing** — three levels:

1. **Show me values for this row:** on the draft version, pick a subject row (`test_item_id`, a lookup to Item in the
   Admin App) and press "try row". The answer is stored on the version, in `test_result`: the line that matched, the
   value, for higher-priority lines the condition that failed, and **every other line that also matched** (the
   answer is still the first match; the others are reported). **The subject row is not changed.** Stored, not
   just returned, so it survives across sessions and shows on the version page. (API: `POST
   /api/SysItemDiscount/<id>/try_row`.) One decision derives one column of one table, so the subject is a real foreign
   key to that table, not a string.
2. **What-if:** re-derive the open rows (eg unshipped Items) against the draft, inside a transaction that is rolled
   back. Reports what would change ("37 items change, total impact -$4,120"), and the rows that matched more than
   one line, grouped by the lines involved.
3. **Stored test cases:** `sys_item_discount_test` rows, evaluated by the `test` action. `failed_test_count` is a
   `Rule.count`; a run with no failures and `line_count > 0` stamps `tested_on`, which sets the tested flag.

**Activation:** the `approve` action with an `effective_from` date/time (or "now"). It requires `is_tested`.

**Hit policy: first match** by priority, so every input gets exactly one answer. **Multiple hits are reported, not
rejected:** every test (try row, what-if, stored test cases) lists the inputs that matched more than one line. Often
that is intended (a catch-all last line matches everything), so it is information for the author, not a failure. A
stored test case whose inputs match no line fails, unless the decision declares a no-match default (section 5).

&nbsp;

## 5. Runtime

**The formula:**

```python
Rule.formula(derive=models.Item.discount_percent,
             as_expression=lambda row: decide("item_discount", qty=row.quantity, tier=row.order.customer.tier))
```

`decide()` receives values, never `row`, so LogicBank sees the `row.` dependencies (CE rule: no `my_func(row)`).
Later this can become `Rule.decision(derive=models.Item.discount_percent, table=models.SysItemDiscount, inputs={...})`
in LogicBank (a formula shorthand, so `derive=` like `Rule.formula`), which would also stamp the
provenance column; the helper is enough to start.

**Choosing the version:** the approved version whose `effective_from` is the latest one not after the decision date.

**The decision date:** now (the time of the transaction) by default. A decision can use a date on the row instead (an
order date, a ship date: the customs surtax `effective_date` is a real case), so a row is decided by the version in
force on its own date. Little complication: the formula passes the date, and it becomes a dependency like any other
input (change the order date, the discount is re-decided):

```python
Rule.formula(derive=models.Item.discount_percent,
             as_expression=lambda row: decide("item_discount", qty=row.quantity, tier=row.order.customer.tier, as_of=row.order.order_date))
```

**Cache vs check on each use:**

- Versions are immutable once tested, so their lines are cached by version id, forever.
- Only "which versions are approved" must be fresh. Cache all approved versions with their dates, and pick by date in
  memory: a future activation needs no job.
- Freshness: **one read of a generation counter per transaction** (`sys_config.decision_generation`, incremented by
  the approve and retire actions). Not per row, and not time-based. In-process invalidation is not enough: other
  gunicorn workers and k8s replicas would not see it.

**No matching line:** declared per decision: reject (constraint failure with the inputs), use a default output, or
log it.

**Provenance:** the target row stores the line that decided it (`item.discount_line_id`), which also gives the version.
The logic log shows `Decision item_discount v3 line 7`. An MCP agent can answer "why did this item get 15%?".

**Existing rows are not re-derived on activation.** A formula fires only when the row or its inputs change, so
approved values behave as a snapshot (like `Rule.copy`). Usually right: a shipped order keeps its discount. To apply a
new version to open rows, an explicit "apply to open rows" action re-derives them and reports what changed (the
what-if, committed).

**Dependency tracking:** LogicBank does not know the formula depends on line rows. That is deliberate: it is what
keeps the snapshot.

&nbsp;

## 6. Other considerations

- **Scope:** decision tables are single-row lookups. Anything that aggregates or spans tables stays as rules: that is
  the point `Docs/docs/Logic-Why.md` makes about Rete ("Rete: too coarse").
- **Audit:** line changes recorded with `copy_row` (PATTERN 3c), in addition to the immutable versions.
- **Governance outputs:** the Requirements Traceability Report, logic diagram and ontology show the decision, its
  version in force and its lines.
- **Modernization:** legacy if/else ladders and lookup procedures are candidate decision tables: a new legacy
  signature for `system/modernization/extraction.md`.
- **Performance:** lines are cached in memory; with large tables, index the input columns of the line table.
- **Standards:** DMN import/export (hit policies, decision table XML) for teams that already use a DMN tool.
- **Admin App:** buttons for the actions (new version, test, approve, retire) via `actions:` in `admin.yaml`, shown by
  status, as for `Rule.state`.

&nbsp;

## 7. Phasing

| Phase | Contents |
|---|---|
| **P1** | Per-decision header and line tables, the cell parser (restricted Python), the life cycle as `Rule.state`, the `decide()` helper, the evaluate endpoint, grants, the generation-counter cache |
| **P2** | Markdown/CSV loader, stored test cases, what-if and "apply to open rows", provenance stamping, overlap/gap checks |
| **P3** | `Rule.decision` in LogicBank, report/diagram/ontology support, `logic_patterns.md` row and training doc, DMN, the extraction signature |

Where it lands in gold, when built: LogicBank (`Rule.decision`), `prototypes/base` (`customize_models.py` helper,
`docs/training/decision_tables.md`, a `logic_patterns.md` row), a sample (a `basic_demo` variant, as for states), and a
Docs page.

&nbsp;

## 8. Decisions

Decided (Dec 12 2026):

- **Activation:** an effective date/time on approve, with "now" as an option. Approve requires the tested flag
  (section 2).
- **`active` status:** not stored; "in force" is computed from the effective dates (section 2).
- **Typed tables per decision:** yes. Schema visibility is worth the DDL + rebuild-from-database per new decision (a new
  decision is a design change; changing its lines is not).
- **Trying a row:** the subject row and the answer are stored on the version header; the subject row is not changed
  (section 4).

- **Decision date:** now by default; a decision can use a date on the row (`as_of=`, section 5).
- **Hit policy:** first match by priority. Tests report every input that matched more than one line (section 4).
- **Expressions:** condition cells and outputs are restricted Python, parsed against a whitelist when the line is
  saved (section 1).

Open: none.

&nbsp;

## Appendix: build effort and cost (gross estimate, Dec 12 2026)

A rough guess, to be replaced by a measurement: time the first spike session (cell parser + `decide()` on a
hand-made `item_discount`) with `system/ApiLogicServer-Internal-Dev/ai_usage.py`, and multiply by the session count.

**Effort by piece** (S = small, M = medium, L = large):

| Piece | Size | Note |
|---|---|---|
| Cell parser and whitelist, compile, cache | S | ~100 lines of `ast`, unit-testable |
| `decide()`: version by date, first match, matched line | S | a loop over cached compiled lines |
| Generation-counter cache check | S | one query per transaction, plus a hook on approve/retire |
| Tables, life cycle, lock, tested flag | S–M | existing `Rule.state` and lock patterns; verify that decisions can share one transition table |
| Grants, approver ≠ author | S | existing security rules |
| Try row (stored on the header) | S–M | plus the failed-condition and multiple-hit report |
| Stored test cases | S | the same evaluation as try row |
| Reusable for any decision | M | the real design work: generic code over per-decision tables, and a CLI or CE step for a new decision's DDL |
| What-if | M | defining "open rows" per decision; a clean rollback |
| Markdown/CSV loader | S | |
| Admin App buttons, lookups, cells | S–M | `actions:` exists; cells as text to start |
| `Rule.decision` in LogicBank; report, diagram, ontology | M–L | P3: engine plus three generators |

**Time:** P1 is about 3–5 working sessions of 1–2 hours each, mostly reviewing design choices and trying it in the
Admin App; about a week, part-time. P2 is similar; P3 is the larger step.

**AI cost** (Opus 5.5 rates: $4 per million input tokens, $20 per million output tokens including thinking, $0.20 per
million cached input tokens):

| Per session (~2 h, ~200 turns, ~120K tokens of context per turn) | Tokens | Cost |
|---|---|---|
| Cached input (the context re-read every turn) | ~24M | ~$5 |
| New input (files read, tool output) | ~1M | ~$5 |
| Output, including thinking | ~0.2–0.3M | ~$4–6 |
| **Per session** | | **~$15–20** |

| Phase | Estimate |
|---|---|
| **P1** (4–6 sessions, plus rework) | **~$100** (range $50–150) |
| P2 | about the same as P1 |
| P3 | about double P1 |

On a Claude Max subscription there is no extra charge: the sessions count against its usage limits.

**What moves the number most:** how generic P1 is. Building it once for `item_discount` and generalizing in P2
makes P1 about half the work, at the price of some rework later.
