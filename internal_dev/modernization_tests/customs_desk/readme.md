# customs_desk: a small modernization test

## What this is

A small legacy system, and the GenAI-Logic system built from it. It is about a tenth the size of a real Java EE
customs system, and keeps the same structure, so that a build takes about 13 minutes instead of an hour.

The legacy system is **BrokerWorks**: a made-up customs declaration desk in Java EE: 34 files, about 780 lines. It contains no code from any real system. It holds what made the real run hard:

- **No foreign keys in the database:** the relationships exist only in the JPA `@ManyToOne` mappings.
- **Each button is a list of ordered steps** in a rule-set XML file, carried out by about 15 Java action classes.
- **The required fields** are SQL scripts per agency, plus a validator that collects every problem.
- **The status changes** are a transition map in Java: Save, Submit, the authority's responses, Timeout and Cancel.

## How it was made

1. **`legacy/`:** the legacy system, written by AI in the style of the real one.
2. **`package/`:** the requirements extracted from it, written by hand to the rules of
   `system/modernization/extraction.md`, so the build can be tested from a known-correct start.
3. **`customs_desk/`:** the system built from that package by a fresh AI session that saw nothing else (no answer key,
   no earlier builds), following `run_build_only.txt`. It took 13 minutes.
4. **Results:** all 50 test scenarios pass; 26 rules, 5 events and no service code: **84% declarative**.

## What is worth reviewing

Start with the logic: 8 short files in `customs_desk/logic/logic_discovery/declaration_lifecycle/`. Compare them with
the legacy action classes and the rule-set XML they replace.

| Look at | What it shows |
|---|---|
| `declaration_status.py` | The status changes as a transition table (data, not code), applied by one `Rule.state` |
| `submit.py` | Submit's checks: required fields and the other checks, all reported together in one message |
| `save_the_form.py` | Save: a blank field keeps its old value; a submitted declaration is locked |
| `authority_response.py` | A response that does not apply now (early, late or twice) is kept and recorded, not rejected |
| `customs_desk/docs/requirements/declaration_lifecycle/ad-libs.md` | Every judgment call the AI made beyond the requirements |
| `customs_desk/docs/requirements/Modernization Report.md` | What was read (all 34 legacy files), what was built, and the test results |

**The question to ask:** would this hold up on your system? This test only contains the patterns we built into it.
A real system will have others, so an occasional run on the real code is still the real test.

## Other folders

- `customs_desk_20261215-2041/`: an earlier build, edited by hand while the rules were being reviewed. Kept to compare with; **review `customs_desk/` instead.** Our assessment of that build, what it got right and
  what it got wrong, and a comparison of code size, is in [run_assessment.md](run_assessment.md).
- `customs_desk_modernization*`: the package as copied into those builds (the same as `package/`).

## To run it again

In a GenAI-Logic Manager, paste `run_build_only.txt` (the build from the package, about 10 minutes) or `run_full.txt`
(the extraction from `legacy/` as well; not yet run end to end) into the AI chat.

`answer_key.md` and `score.py` grade the result. Do not let the AI read them before or during a run.

## Appendix: notes for an AI assistant reviewing or running this

- **Versions.** The build uses `Rule.state_allows` and `copy_row(initialize_target=...)`, both new in LogicBank 1.36.1.
  It needs GenAI-Logic 17.06.01 or later and LogicBank 1.36.1 or later. An existing venv may still have LogicBank
  1.36.0: check with `pip show LogicBank`, and upgrade it if needed, or the server fails at startup.
- **The Modernization Report was edited after the run.** The run's report said "Legacy code read: 0 files", because
  the hand-written `code_inventory.md` had no per-file table. We added that table (34 rows, one per legacy file) to the
  package and to the project's copy, then regenerated the report. This is not in any release: the released
  `extraction.md` does not yet spell out that table, so a new extraction may again report 0 files.
- **The report's legacy line counts depend on where `legacy/` is.** The "Citation base" in `code_inventory.md` is a path
  from our Manager's root. Regenerated on another machine, the report may count fewer legacy lines, or none. That is a
  path problem, not a build failure.
- **The sample data is not as shipped:** declaration `A...0003` is RELS, not SUBM. A live sample message released it
  during the run.
- **Kafka:** the build ran against a live broker (`KAFKA_SERVER` in `customs_desk/config/default.env`). Without one,
  clear that setting; the tests with no broker were not checked.
- **`customs_desk_20261215-2041/` was edited by hand** during the review, so it does not show what the AI produced.
  Judge the AI by `customs_desk/` only.
- **`answer_key.md` and `score.py`** are fine to read for a review. Before running a test, do not: they hold the
  expected results.
