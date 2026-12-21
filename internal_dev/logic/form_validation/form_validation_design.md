---
title: Form validation helpers - design proposal (keep old if empty, required, collect all failures)
status: implemented in LogicBank 1.36.00 (Dec 14 2026); sample samples/data_modeling/demo_form_validation
created: 2026-12-14
---

# Form validation helpers: design proposal

Three patterns that every legacy form-based system has, and that LogicBank has no direct answer for today. Without one,
the AI writes a validation service instead of rules. The case that found them: a modernization trial (an import
declaration system), whose build wrote a 1,100-line lifecycle service; about 300 lines of it were these three patterns,
and nothing in the system called it.

The subject file: `IID-re-impl/CE 12-13/eai_5162_ccbs_rewrite/logic/logic_discovery/iid_declaration_lifecycle/lifecycle.py`, replicated in this containing folder.

| # | Pattern | Proposal | Kind |
|---|---|---|---|
| 1 | Keep the old value when the new one is blank | `RuleExtension.keep_old_if_empty(on=, columns=)`, over `LogicRow.keep_old_if_empty()` | helper plus a one-line extension, like `copy_row` |
| 2 | Required fields, often conditional | `Rule.required(on=, columns=, when=)`, over `LogicRow.missing()` | a thin new rule type over `Rule.constraint` |
| 3 | Report every failure at once, not the first | `collect=True` on constraints (and the default for `Rule.required`) | engine change |

They are designed to be used together: on Submit, every required field and every check runs, and the user gets the whole
list.

&nbsp;

## 1. Keep the old value when the new one is blank

**The need.** A legacy form saves every field, blanks included. A blank must not wipe a stored value, because the screen
that sent it may not show that field. Some numeric columns treat zero as blank too. In the trial, 19 columns of the
declaration header (`PRESERVE_IF_EMPTY_FIELDS`, line 99), with the declared value counted blank at zero.

**Say it like:** "if the field is left blank, keep the existing value"; "a save does not clear fields it does not send";
"zero means not entered".

**Proposal:**

```python
# LogicRow helper: returns the names of the columns restored
restored = logic_row.keep_old_if_empty([IidShipment.ENTRY_LOC_CD, IidShipment.REMARKS_FLG, ...],
                                       zero_is_empty=[IidShipment.TOTAL_VALUE_DUTY_AMT])

# the one-line form, like RuleExtension.copy_row: registers an early_row_event that calls the helper
RuleExtension.keep_old_if_empty(on=IidShipment,
                                columns=[IidShipment.ENTRY_LOC_CD, IidShipment.REMARKS_FLG, ...],
                                zero_is_empty=[IidShipment.TOTAL_VALUE_DUTY_AMT])
```

- **Empty** means None, or a string that is blank after strip; for the `zero_is_empty` columns, also 0.
- Updates only: on insert there is no old value.
- It runs as an **early row event**, so formulas, sums and constraints see the restored values.
- It logs one line per restored column (`keep_old_if_empty: ENTRY_LOC_CD kept 'YVR' (incoming blank)`), so the
  traceability report's logic log shows it.

**Consequence to state in the ad-libs:** with this rule, a user cannot clear one of these fields from that form. That is
the legacy behavior, but it should be a 🔴 decision, not inherited silently.

&nbsp;

## 2. Required fields

**The need.** "These columns are required", usually conditional: "state and postal code are required when the country is
US or CA"; "for CFIA shipments, at least fax or email". In the trial, about 40 required fields across the header,
parties and commodities (`_add_missing_issue`, `_validate_party`, lines 374 and 407).

**Say it like:** "required", "mandatory", "must be entered", "cannot be blank", "before submitting, X must be filled in".

**Proposal:**

```python
Rule.required(on=ShipmentParty,
              columns=[ShipmentParty.COMPANY_NM, ShipmentParty.CITY_NM, ShipmentParty.COUNTRY_CD,
                       ShipmentParty.CONTACT_NM, ShipmentParty.CONTACT_PHONE_NBR],
              when=lambda row: row.iid_shipment.status == "Submitted")          # a plain condition, checked while True

Rule.required(on=ShipmentParty,
              columns=[ShipmentParty.STATE_CD, ShipmentParty.POSTAL_CD],
              when=lambda row: row.COUNTRY_CD in ("US", "CA"))

Rule.required(on=ShipmentParty, any_of=[ShipmentParty.FAX_NBR, ShipmentParty.EMAIL_NM],
              when=lambda row: row.is_cfia_importer)                             # at least one of
```

- A **thin subclass of `Rule.constraint`**: its own `when` is a plain condition, checked on every change while
  it is True (a transition would miss a field blanked after Submit). It inherits the logging, the constraint event, and the report's handling of constraints.
- **One failure per rule, naming every missing column:** "ShipmentParty 4711: required: city, contact phone". The
  column's label comes from the model's `info` or `admin.yaml` if present, else the column name.
- `LogicRow.missing(columns)` returns the empty columns' names. The rule uses it; events and custom APIs can too.
- **Empty** means the same as in 1 (`zero_is_empty=` available).

**Why a rule type and not just the helper:** the requirement is declarative ("these fields are required"), and a
reviewer, the traceability report and the ontology should see it as one rule naming its columns, not a lambda.

&nbsp;

## 3. Report every failure at once

**The need.** Validation before Submit reports every problem together: the user fixes the form once, not one error per
attempt. The legacy code collects a list (`ValidationIssue`, `TransmissionBlocked`, lines 38 and 93). LogicBank raises
on the first failed constraint, which is the main reason an AI writes a validation service instead of constraints.

**Say it like:** "show all errors", "list every missing field", "validation report", "the user sees what to fix".

**Proposal:**

```python
Rule.constraint(validate=IidCommodity, as_condition=lambda row: row.EXCHANGE_RATE != 0,
                error_msg="Commodity {row.SEQUENCE_NBR}: currency needs a nonzero exchange rate",
                collect=True)
```

- `collect=True` on a constraint (and the **default for `Rule.required`**): a failure is recorded, not raised.
- The engine raises **once, when the row and commit logic of the flush are complete, and before after-flush events**
  (so no message is published for a transaction that will fail). One `ConstraintException` carries all the failures:
  `str(ce)` joins the messages, one per line; `ce.failures` is the list (class, key, constraint name, message).
- A failure that is not collected still raises at once, as today. **The default stays as it is**; nothing changes for
  existing projects.
- Rules keep running after a collected failure, on values that may be invalid. That is safe, because the transaction
  rolls back, but events with outside effects must be after-flush events (the current guidance already).
- **The API:** the JSON:API error response returns one error object per failure (`errors: [...]`), so the Admin App and
  other clients can show the list. To check: the SAFRS error handler, and how SRA shows several errors.

**Open questions:**

1. Raise point: the end of `before_flush` processing is the natural place. Check it is after commit-phase constraints
   and before `after_flush_row_event` in every path (nested flushes, `insert_parent`).
2. Should a non-collected failure also report the collected ones so far? (Proposal: yes, in the same exception.)
3. A global switch (`LogicBank.activate(..., collect_constraint_failures=True)`) for projects that want it everywhere.

&nbsp;

## Steering the AI (CE)

Each needs, with the implementation:

- A row in `prototypes/base/docs/training/logic_patterns.md` with the phrases above.
- A section in `logic_bank_api.md`, with the trial's shape as the example (a header, its parties, its commodities).
- In the project CE "Why not rules" table: "validation", "required fields" or "the legacy code collects errors" is
  not a reason to write code.
- In `extraction.md` section 4 (pattern signatures): the legacy signatures (a list of fields copied from the existing
  row when the incoming value is blank; an issues list appended to and checked at the end; a "required field" SQL
  script).

## What the trial's code would become

| Today (`lifecycle.py`) | Lines | With these |
|---|---|---|
| `PRESERVE_IF_EMPTY_FIELDS`, `merge_existing_header` | ~40 | one `RuleExtension.keep_old_if_empty` |
| `_add_missing_issue`, `_validate_party`, the required parts of `validate_common` | ~200 | about a dozen `Rule.required`, most with a `when` |
| `ValidationIssue`, `TransmissionBlocked`, the issue list | ~30 | `collect=True` (the default for `Rule.required`) |

The rest of its validation (code checks against the master code table, format checks) becomes ordinary constraints,
collected the same way.

## Tests (LogicBank)

- keep_old_if_empty: blank and whitespace strings, None, zero with and without `zero_is_empty`, insert (no effect), a
  formula that reads the restored value.
- required: unconditional, `when`, `any_of`, the message naming every missing column, a conditional `when` (checked while True).
- collect: two failures on one row, failures on parent and child in one transaction, a non-collected failure after a
  collected one, no after-flush event runs when the transaction fails, the API's error list.

&nbsp;

## Process was amazing

here's my Claude session:

Here's a good example of how I interact with Claude:

now, in the doing the auditing work (think it's visible in nw), I recognized some patterns that I thought would be common, and added generalized helper methods in LB (logic_row), such as if_changed, copy_corresponding (those are not the correct names).

Please confirm you see what I am taking about (briefly)

<it does>

ok, I am wondering if similar -general* - patterns are in lifecycle.py.

eg, line 99 migght be a LogicRow helper if_all_empty(<colnames>).*

... identified 3 helpers we will add to LB - they looked good to me, so....

let's proceed on the LB helpers.

we need a sample to illustrate, but small that users can review, probably under samples/data_modeling

as with basic_demo_states, we need a requirements file (or folder).

Users will probably not look under nw, so add examples of the nw helpers.

&nbsp;

## Decision: direct changes of a state column (Dec 20 2026)

An IID build skipped Rule.state because other processes (B3, delete, clone) still set `IID_FLG` directly. We considered
letting Rule.state accept any direct change that matches a transition, whatever its action. Rejected: checks gated on
the action (basic_demo_states: "manager only" on approve_discount, "at least one Item" on submit) would be bypassed by
setting the state directly.

Kept: a direct change needs a transition row with no action. Added to the CE (logic_bank_api.md 1.0.56, extraction.md
"List outside writers"): other writers are not a reason to skip Rule.state; add a no-action row for each move they make.
