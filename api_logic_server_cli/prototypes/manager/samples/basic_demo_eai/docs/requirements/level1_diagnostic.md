# Level 1 Diagnostic: demo_eai

## 1. Run

| | |
|---|---|
| Date | December 20, 2026, 16:32:15 to 16:49:58 |
| Manager | 17.06.03 (BLT run of the uncommitted gold: generators moved to each project's `docs/generators/`) |
| LogicBank | 1.36.1 |
| Assistant | Claude Code, claude-opus-5-5 |
| Mode | **FULL**: Docker running (Kafka broker on localhost:9092, Keycloak already up and answering 200, so it was reused) |
| Total wall time | 18 min |

&nbsp;

## 2. Steps

| Script step | Start | End | Duration | Status |
|---|---|---|---|---|
| Create the project | 16:32:26 | 16:32:28 | 2 s | ✅ |
| Add security (Keycloak, reused) | 16:32:32 | 16:32:37 | 5 s | ✅ |
| Implement requirements (6 use cases) | 16:32:42 | 16:41:23 | 8 min 41 s | ⚠ (1 error-correction loop, section 4) |
| Admin App tidy (payload textarea, toone tabs) | 16:41:23 | 16:41:42 | 19 s | ✅ |
| Seed 30 days of order history | 16:42:18 | 16:42:27 | 9 s | ✅ |
| Live Kafka verification (reset topics, send, check) | 16:42:27 | 16:42:57 | 30 s | ✅ blob 55 processed, order 117 created |
| Logic diagrams (`docs/generators/logic_diagram_gv.py --each`) | 16:42:57 | 16:42:57 | <1 s | ✅ 4 SVGs |
| Create tests (test_plan.md, then features) | 16:43:01 | 16:45:59 | 2 min 58 s | ✅ |
| Run the tests | 16:46:24 | 16:48:54 | 2 min 30 s | ⚠ 2 runs: the first had 1 failure, a test bug (section 4) |
| Requirements Traceability Report | 16:49:02 | 16:49:02 | <1 s | ✅ |
| Ontology (added at the user's request) | 16:49:24 | 16:49:24 | <1 s | ✅ |

&nbsp;

## 3. Results

- **Behave:** 7 features, 34 scenarios, 160 steps passed; 0 failed, 0 skipped (33 requirement scenarios, plus the template's About feature). Kafka scenarios ran **live** (`logs/delivery_modes.json`).
- **Traceability Report (2.42):** "all 6 requirements implemented; all tested; all 33 scenarios pass". 18 rules (15 declarative, 3 events); 17 of 18 ran in tests, 1 cannot be checked from the log. Kafka line: "live (localhost:9092): subscribe tested through the broker". Its diagram how-to names the new path: `python docs/generators/logic_diagram_gv.py --each`, run from the project root.
- **ad-libs.md:** 4 🔴 to review, 9 🟡 FYI. The report's Executive Summary says 14 🟡, probably adding the 🟡 rows of the "Patterns recognized" table.
- **test_plan.md:** 1 cell NOT covered (a request's error cleared: no API path does it).
- **Ontology:** 9 classes, 0 subtypes, 15 rules (11 inferred), 1/1 constraints translated to SHACL, 23 lineage edges. Validation skipped (rdflib not installed; not installed, per the CE). Page: `demo_eai/docs/ontology/demo_eai.html`. The old Manager path (`system/ApiLogicServer-Internal-Dev/ontology_gv.py demo_eai`) also worked, and printed the new command.

&nbsp;

## 4. Deviations

1. **Blindness slip (STEP 2).** While looking up the YAML for a textarea field, a grep printed 2 lines of `samples/basic_demo_eai/ui/admin/admin.yaml`. The syntax used came from the CE's `eai_subscribe.md`; nothing else from the sample was read or copied.

Error-correction loops (fixes to code the run itself wrote, not departures from the script):

- **B2B over-limit test returned "dict_to_row() failed"**: RowDictMapper requires every mapped field, and partners may omit Notes. Fixed with `request_dict_data.setdefault("Notes", None)` in `api/api_discovery/order_b2b_service.py`; the 400 then carried the rule's message ("balance (5075...) exceeds credit (1000...)").
- **Backfill script `ModuleNotFoundError: config`**: added the project-root `sys.path` line.
- **Test "The dashboard charts the last 30 days" failed** ("orders: 0 days charted"): the chart labels days `MM-DD`, and the step looked for ISO dates. Fixed the step's pattern; the chart was right. Rerun: all pass.

&nbsp;

## 5. CE files read

1. Manager `.github/copilot-instructions.md` (level 1 sequence)
2. `samples/requirements/demo_eai/create_script.txt` and `docs/requirements/demo_eai/*`
3. Project `.github/copilot-instructions.md`
4. `docs/training/implement_requirements.md`
5. `docs/training/logic_bank_api.md`
6. `docs/training/logic_bank_patterns.md`
7. `docs/training/logic_patterns.md`
8. `docs/training/eai_subscribe.md`
9. `docs/training/queries_dashboards.md`
10. `docs/training/testing.md`

&nbsp;

## 6. Findings (CE and product)

| # | Finding | Status |
|---|---|---|
| 1 | Gold `prototypes/base/docs/generators/` held a `__pycache__` (from testing the move), and `genai-logic create` copied it into the project | Removed from gold (29 folders, all untracked). Worth checking: create copies `__pycache__` from prototypes at all |
| 2 | The report's 2.43 changelog line was added in gold, but `__version__` stayed "2.42" | Fixed in gold (base) |
| 3 | `alp_init`-style seed scripts written by the AI miss the project-root `sys.path` line | CE gap (known; documented in implement_requirements.md Part 5, still missed) |
| 4 | RowDictMapper fails when a mapped field is absent from the message | CE gap: eai_subscribe.md could say to default optional fields |
| 5 | The report counts 14 🟡 where ad-libs.md lists 9 FYIs (likely the Patterns recognized rows counted too) | Check the report's count, in gold |

&nbsp;

## 7. Verdict

**DEGRADED**: all scenarios pass in a FULL run, but 1 deviation (the blindness slip). The error-correction loops are reported, not counted as deviations.
