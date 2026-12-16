# Modernization Report

**Project:** customs_desk &nbsp;|&nbsp; **Generated:** December 15, 2026 17:40 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.41


This project was built from a modernization package: requirements extracted from legacy code, then built as rules. This report shows what was read, what was built, and the share of it that is declarative rules. The counts come from the package files copied into `docs/requirements/<process>/` and from the project itself.


&nbsp;
&nbsp;

## Declaration Lifecycle

| Item | Value |
|---|---|
| Dates | extracted 2026-12-15; project created December 15, 2026 17:21:41 |
| Versions | extracted with genai-logic 17.05.66 (pip show ApiLogicServer); extraction.md 1.8; hand-written reference; project: project CE 3.93; logic_bank_api.md 1.0.50; installed when this report ran: genai-logic 17.5.66; LogicBank 1.36.0 |
| Legacy code read | 0 files, 0 lines (100% of the system, as the extraction states) (from `code_inventory.md`) |
| Requirements | 21 |
| Decisions (ad-libs) | 4 🔴 to review, 9 🟡 FYI |
| Built | 28 declarative rules, 0 Python functions, 6 events: **82% declarative**; logic code lines: 56 in rule declarations, 72 in functions, events and services |
| Package check | ✅ the files and tables extraction.md names |
| Extraction log | extraction.md: 1.8 (Dec 14 2026); genai-logic: 17.05.66; assistant and model: hand-written reference (Claude Opus 5.5); STEP 4b: done - 6 relationships (0 declared in the legacy schema, 6 to add as foreign keys, 0 customize_models.py); 6 derived values (6 stored in the legacy, 0 need a column); no step skipped |
| Build log | \| 4 \| Apply schema_changes.sql, rebuild-from-database \| 01:21:46 \| 01:21:46 \| sys_config (timeout_hours, value_tolerance_pct, default_user_id); models rebuilt \|; \| 9 \| Run the tests \| 01:38:49 \| 01:40:09 \| 45 of 45 passed (live Kafka); 2 earlier runs: step-matcher error, then 3 publish checks with the wrong log key format (test fixes). Model aliases replaced by full names, server restarted, tests re-run \| |
| Why not rules | 6 requirements built without rules, each with its reason (ad-libs.md) |
| Code written (not scaffold) | 927 code lines in 24 files: rule files 158, API 37, integration 83, models 37, tests 612 |
| Tests | 44 scenarios: 44 passed, 0 failed |
| Time and tokens | extraction: not recorded<br>build: Started: 2026-12-15 17:21 (local; 01:21:47 UTC); Active Time: 9 min (ai_usage.py); Model: claude-opus-5-5; Output Tokens: not available; Input Tokens: not available; `database/models.py` (CUST_DECL.STATUS_CD): The state column keeps its legacy foreign key to MASTER_CODE (with STATUS_LIST_NM) and has no second foreign key to sys_decl_status_state; the transitions reference sys_decl_status_state, seeded from MASTER_CODE DECL_STATUS |


&nbsp;
&nbsp;

## What each requirement became

| Requirement | Declarative rules | Python functions | Events | Files |
|---|---|---|---|---|
| §2 Save the Form | 5 | 0 | 0 | `logic/logic_discovery/declaration_lifecycle/save_the_form.py` |
| §3 Declaration Totals | 3 | 0 | 0 | `logic/logic_discovery/declaration_lifecycle/declaration_totals.py` |
| §4 Declaration Status | 2 | 0 | 2 | `logic/logic_discovery/declaration_lifecycle/declaration_status.py`, `logic/logic_discovery/system/all_classes_stamping.py` |
| §5 Submit | 17 | 0 | 1 | `logic/logic_discovery/declaration_lifecycle/submit.py`, `integration/kafka/kafka_publish_discovery/declaration_declare.py` |
| §6 Authority Response | 1 | 0 | 3 | `logic/logic_discovery/declaration_lifecycle/authority_response.py`, `integration/kafka/kafka_subscribe_discovery/authority_response.py`, `integration/AuthorityResponseMapper.py`, `api/api_discovery/authority_response_kafka_consume_debug.py`, `logic/logic_discovery/system/all_classes_stamping.py` |
| §7 Cancel | 0 | 0 | 1 | `logic/logic_discovery/declaration_lifecycle/cancel.py`, `integration/kafka/kafka_publish_discovery/declaration_cancel.py` |
| §8 Copy and Timeout | 0 | 0 | 1 | `logic/logic_discovery/declaration_lifecycle/copy_and_timeout.py`, `api/api_discovery/declaration_timeout_scan.py` |

_Declarative rules (sum, count, formula, copy, constraint, Allocate) are enforced by the engine on every path. Python functions and events are code: review them as code. Code written counts the project's own files (rules, services, APIs, integration, tests), not the generated scaffold. Code lines leave out blank lines, comments and docstrings, on both sides; the legacy total from the inventory counts every line._

_Lines compare code, not capability. The generated parts (API, Admin App, optimistic locking, OpenAPI, MCP) cost no lines here, and usually do more than the legacy code they replace: a hand-written API often omits sorting, filter operators, related rows or locking. So a line count understates the difference._

See [Requirements Traceability Report (RTR)](Requirements%20Traceability%20Report.md) for each requirement's rules, tests and logic logs.
