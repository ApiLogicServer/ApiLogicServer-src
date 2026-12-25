---
title: Reviewing a Modernization Run
version: 1.3 (Dec 24 2026) - Three more signs: a helper that looks up a named value, a check inside a commit event, a loop for the latest child. 1.2 (Dec 24 2026) - Two more signs: a function that builds reasons, and form checks reported one at a time.
  1.1 (Dec 24 2026) - STEP 5 also reads the API services for business decisions (mapping a field is fine there,
  deciding something is not). A first review passed an API as "payload mapping"; it deleted rows, derived a column, and
  was missing one clause of its requirement.
  1.0 (Dec 21 2026) - First version. A build reports on itself (the Modernization Report, ad-libs.md); this
  review checks that report against the code. From a customs modernization run whose three missed rules were all
  listed in ad-libs "Why not rules", each with a plausible reason that did not hold.
usage: On demand only ("review the modernization of <project>"). Run it in a NEW conversation, not the one that built
  the project: the session that wrote the reasons is the worst one to challenge them.
---

# Reviewing a Modernization Run

A modernization run (an extraction package, then its `create_script.txt`) writes its own account of what it did: the
Modernization Report, `ad-libs.md` (🔴 items, "Patterns recognized", "Why not rules"), `extraction_log.md` and
`build_log.md`. **That is a self-report. This review checks it against the code.** Reading ad-libs alone is not enough:
a missed rule usually appears there, with a reason that sounds right.

**Rules for the reviewer:**

- **Change nothing.** No code, no requirements, no CE files. The only file written is the appendix (STEP 8).
- **Cite `file:line` for every finding**, so the reader can click to it.
- **Challenge, don't confirm.** For each piece of code that is not a rule, ask what rule would do it, before accepting
  why not.

## MANDATORY SEQUENCE

Work in this order: cheap and decisive first. `<project>` is the project folder at the Manager root;
`<process>` is each folder under `<project>/docs/requirements/` that has a `requirements.md`.

**STEP 1. Did the process run?** Read `<project>/docs/requirements/Modernization Report.md`. Check: "Package check" ✅,
an "Extracted with:" line in `requirements.md`, `extraction_log.md` with every STEP done, `build_log.md`. If the package
was improvised (no relationships table, other file names), say so and stop: the rest says nothing about the build
guidance. If the report is missing, run `python requirements_traceability_report.py modernization` from
`<project>/test/api_logic_server_behave`.

**STEP 2. The shape of the result.** From the reports: the declarative share; logic code lines in functions, events
and services against rule declarations; foreign keys added (the extraction log's STEP 4b); tests passed; and, in the
Requirements Traceability Report, the rules not seen in any scenario's log and the scenarios with no log.

**STEP 3. No uncalled code.** Every function in `logic/`, `integration/` and `api/` is called, directly or through
`calling=`. Uncalled code is the most serious finding: list it first.

**STEP 4. Challenge every "Why not rules" row** in each `<process>/ad-libs.md`, against its `file:line`:

- Is the reason one that does not count (the table in `docs/training/implement_requirements.md`, "Why not rules")?
  No relationship, no column, "it settles later", "it inserts rows", "only on this action", "the source is a chosen
  child".
- Would a formula, sum, count, copy, constraint or `Rule.state` do it? Name the rule.

Classify each row: **missed** (a rule would do it), **worth a look** (partly, or debatable) or **fine** (an external call,
payload mapping, a format checked before conversion, a value that must follow every check).

**STEP 5. Read the events and functions the table does not list.** Signs of a missed rule:

| In the code | The rule |
|---|---|
| A function that sets many columns of one row it inserts (an activity, a notice, a log) | Posting: formulas on the target table (`logic_bank_patterns.md` PATTERN 3c) |
| A lookup whose result is stored | `Rule.formula` with `calling=` |
| "The row's value, else the parent's, else the configured default" | `Rule.formula` |
| A check that raises `ConstraintException` | `Rule.constraint` |
| A check at the start of a commit event ("no items: refuse") | `Rule.constraint` on a `Rule.count`, with `collect=True`: checked before commit events (LogicBank 1.36.05) |
| A helper that looks up or computes a value the business has a name for, or the same test written in two places | A column with a `Rule.formula`, read by both |
| A loop or sort over children to find the latest | Latest child: the child's event pushes its values (`logic_patterns.md`); not if the choice depends on other data |
| A function that builds a list of reasons, or joins messages | A `Rule.formula` per reason and one that joins them, if the row carries them; else constraints with `collect=True` |
| Several checks on one save, without `collect=True` | `collect=True`: users see every problem at once |
| A value set in a commit event that a rule reads | Stale: `logic_bank_api.md`, "A value set in a commit event" |
| A status chosen from counts or flags | `Rule.formula`, or `Rule.state` if it is moved by actions |
| An action attribute, `flag_modified` or a transition check written by hand | `Rule.state` |
| `except Exception` that only logs | Not a rule: hidden errors. Worth a look |

**Then read the API services** (`api/api_discovery/`) the same way. Mapping a request field to a column is fine there.
A business decision is not, if a rule could make it from the stored data: in the service it runs only for that service's
callers, and it fails quietly. Look for:

- a row created or deleted under a condition on other rows (logic_patterns.md, Conditional row);
- a column set from a comparison, a count or another row;
- a default taken from another row or from configuration;
- a refusal that is not about the request's own format.

Not a finding: what only the request knows, such as marking a row deleted because the form no longer lists it. Check that
what follows from it (a notice, a status) is logic.

Compare each requirement built in the API with its code, clause by clause: list any clause with no code, and any with no
test.

**STEP 6. Sort the 🔴 items** of each `ad-libs.md` into three groups: **ours** (the build guidance or the engine should
have done better), **the user's** (business decisions: write each as a question) and **setup** (stubs, placeholder
rows, URLs).

**STEP 7. Route each finding.** Missed rules and our 🔴 items are gaps in the build guidance until shown otherwise:
name the training file that should have prevented it (`logic_bank_patterns.md`, `logic_bank_api.md`,
`implement_requirements.md`, the project's `.github/copilot-instructions.md`). If the findings are several, recommend
a **build-only rerun** with improved guidance (keep the package; run its `create_script.txt` into a new project) over
editing the project by hand.

**STEP 8. Write the appendix** at the end of each `<process>/ad-libs.md`:

```
## Appendix: review of this build (<date>)

<one line: N missed rules, N worth a look, N fine; uncalled code: none / list>

**Missed: rules would do it**  (table: row, what was built (file:line), why it is a miss, the rule)
**Worth a look**                (bullets, file:line)
**Fine**                        (one line)
**Not in the table, could be rules** (bullets, file:line)
**Questions for the user**      (the user's 🔴 items, as questions)
**Guidance gaps**               (each missed rule: the training file that should have prevented it)
```

Then print exactly one line:
`Modernization review: <N> missed rules, <N> worth a look, uncalled code: <none|N> - appendix: <process>/ad-libs.md`
