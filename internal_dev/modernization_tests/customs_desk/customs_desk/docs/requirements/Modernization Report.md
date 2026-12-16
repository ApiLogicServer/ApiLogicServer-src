# Modernization Report

**Project:** customs_desk &nbsp;|&nbsp; **Generated:** December 16, 2026 09:28 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.42


This project was built from a modernization package: requirements extracted from legacy code, then built as rules. This report shows what was read, what was built, and the share of it that is declarative rules. The counts come from the package files copied into `docs/requirements/<process>/` and from the project itself.


&nbsp;
&nbsp;

## Declaration Lifecycle

| Item | Value |
|---|---|
| Dates | extracted 2026-12-15; project created December 15, 2026 20:41:34 |
| Versions | extracted with genai-logic 17.05.66 (pip show ApiLogicServer); extraction.md 1.8; hand-written reference; project: project CE 3.93; logic_bank_api.md 1.0.55; installed when this report ran: genai-logic 17.6.2; LogicBank 1.36.1 |
| Legacy code read | 34 files, 783 lines, 655 of them code: 467 logic and other, 188 data model (entities, DDL) (100% of the system, as the extraction states) (from `code_inventory.md`) |
| Requirements | 21 |
| Decisions (ad-libs) | 4 🔴 to review, 10 🟡 FYI |
| Built | 26 declarative rules, 0 Python functions, 5 events: **84% declarative**; logic code lines: 41 in rule declarations, 68 in functions, events and services |
| Package check | ✅ the files and tables extraction.md names |
| Extraction log | extraction.md: 1.8 (Dec 14 2026); genai-logic: 17.05.66; assistant and model: hand-written reference (Claude Opus 5.5); STEP 4b: done - 6 relationships (0 declared in the legacy schema, 6 to add as foreign keys, 0 customize_models.py); 6 derived values (6 stored in the legacy, 0 need a column); no step skipped |
| Build log | \| Apply schema_changes.sql, rebuild models \| 04:44:15 \| 04:44:30 \| ✅ (with the build's own DDL, database/ddl_declaration_lifecycle_build.sql) \| |
| Why not rules | 3 requirements built without rules, each with its reason (ad-libs.md) |
| Code written (not scaffold) | 913 code lines in 24 files: rule files 142, API 50, integration 75, models 48, tests 598<br>without tests and test data: 315; without the models as well: 267 (compare with the legacy's logic and other code) |
| Tests | 50 scenarios: 50 passed, 0 failed |
| Time and tokens | extraction: not recorded<br>build: Started: 2026-12-15 20:41 (04:41 UTC); Active Time: not reliable: ai_usage.py read 12 min, 1 response, 283 output tokens (it did not see this subagent's session); Model: claude-opus-5-5; Output Tokens: not available; Input Tokens: not available |


&nbsp;
&nbsp;

## What each requirement became

| Requirement | Declarative rules | Python functions | Events | Files |
|---|---|---|---|---|
| §2 Save the Form | 4 | 0 | 0 | `logic/logic_discovery/declaration_lifecycle/save_the_form.py` |
| §3 Declaration Totals | 3 | 0 | 0 | `logic/logic_discovery/declaration_lifecycle/declaration_totals.py` |
| §4 Declaration Status | 5 | 0 | 0 | `logic/logic_discovery/declaration_lifecycle/declaration_status.py` |
| §5 Submit | 12 | 0 | 1 | `logic/logic_discovery/declaration_lifecycle/submit.py`, `integration/kafka/kafka_publish_discovery/declare_out.py` |
| §6 Authority Response | 2 | 0 | 2 | `logic/logic_discovery/declaration_lifecycle/authority_response.py`, `logic/logic_discovery/declaration_lifecycle/authority_response_consume.py`, `integration/kafka/kafka_subscribe_discovery/authority_response_in.py`, `integration/AuthorityResponseMapper.py`, `api/api_discovery/authority_response_in_kafka_consume_debug.py` |
| §7 Cancel | 0 | 0 | 1 | `logic/logic_discovery/declaration_lifecycle/cancel.py`, `integration/kafka/kafka_publish_discovery/cancel_out.py` |
| §8 Copy and Timeout | 0 | 0 | 1 | `logic/logic_discovery/declaration_lifecycle/copy_and_timeout.py`, `api/api_discovery/timeout_scan.py` |

_Declarative rules (sum, count, formula, copy, constraint, Allocate) are enforced by the engine on every path. Python functions and events are code: review them as code. Code written counts the project's own files (rules, services, APIs, integration, tests), not the generated scaffold. Code lines leave out blank lines, comments and docstrings, on both sides; the legacy total from the inventory counts every line. To compare like with like, set the legacy's logic and other code against code written without tests and models: the data model is generated here, and the inventory lists the code the extraction read, not its tests._

_Lines compare code, not capability. The generated parts (API, Admin App, optimistic locking, OpenAPI, MCP) cost no lines here, and usually do more than the legacy code they replace: a hand-written API often omits sorting, filter operators, related rows or locking. So a line count understates the difference._

See [Requirements Traceability Report (RTR)](Requirements%20Traceability%20Report.md) for each requirement's rules, tests and logic logs.
