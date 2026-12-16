# Modernization Report

**Project:** demo_eai_modernized &nbsp;|&nbsp; **Generated:** December 16, 2026 09:28 &nbsp;|&nbsp; **Generator:** requirements_traceability_report.py 2.42


This project was built from a modernization package: requirements extracted from legacy code, then built as rules. This report shows what was read, what was built, and the share of it that is declarative rules. The counts come from the package files copied into `docs/requirements/<process>/` and from the project itself.


&nbsp;
&nbsp;

## Order Entry

| Item | Value |
|---|---|
| Dates | extracted 2026-12-01; project created December 01, 2026 17:38:37 |
| Versions | extraction: not recorded; project: project CE 3.77; logic_bank_api.md 1.0.32; installed when this report ran: genai-logic 17.6.2; LogicBank 1.36.1 |
| Legacy code read | 9 files, 560 lines, 442 of them code: 269 logic and other, 173 data model (entities, DDL) (100% of the system, as the extraction states) (from `code_inventory.md`) |
| Requirements | 14; legacy patterns named: 10 |
| Decisions (ad-libs) | 0 🔴 to review, 0 🟡 FYI |
| Built | 7 declarative rules, 0 Python functions, 3 events: **70% declarative**; logic code lines: 13 in rule declarations, 23 in functions, events and services |
| Package check | ⚠ missing `extraction_log.md`; requirements.md has no relationships table (extraction.md STEP 4b); no "Extracted with:" line: the package may not have been made by extraction.md |
| Extraction log | ⚠ none (extraction_log.md): which extraction.md ran, and which steps, is not recorded |
| Build log | none (build_log.md): build times and model not recorded |
| Why not rules | ⚠ no "Why not rules" table in ad-libs.md: the requirements built as code do not say why |
| Code written (not scaffold) | 755 code lines in 20 files: rule files 52, API 56, integration 124, models 2, security 22, tests 499<br>without tests and test data: 256; without the models as well: 254 (compare with the legacy's logic and other code) |
| Tests | 36 scenarios: 36 passed, 0 failed |
| Time and tokens | extraction: Started: 2026-12-01 16:18; Active Time: 3 min; Tokens: 18,823 output; 40,341 new input + 767,028 from cache (claude-opus-5-5, 9 responses)<br>build: Started: 2026-12-01 17:41; Active Time: 9 min; Model: claude-opus-5-5; Output Tokens: 61,002; Input Tokens: 178,810 new + 13,704,083 from cache |


&nbsp;
&nbsp;

## What each requirement became

| Requirement | Declarative rules | Python functions | Events | Files |
|---|---|---|---|---|
| §2 Place Order: Item Pricing | 2 | 0 | 0 | `logic/logic_discovery/order_entry/place_order/item_pricing.py` |
| §3 Place Order: Order Total | 2 | 0 | 0 | `logic/logic_discovery/order_entry/place_order/order_total.py` |
| §5 Ship Order: Shipping Message | 0 | 0 | 1 | `logic/logic_discovery/order_entry/ship_order/shipping_message.py`, `integration/kafka/kafka_publish_discovery/order_shipping.py`, `api/api_discovery/order_b2b_service.py` |
| §4 Check Credit | 2 | 0 | 0 | `logic/logic_discovery/order_entry/check_credit.py` |
| §6 B2B Order Intake | 1 | 0 | 2 | `logic/logic_discovery/order_entry/b2b_order_intake.py`, `integration/kafka/kafka_subscribe_discovery/order_b2b.py`, `integration/OrderB2BMapper.py`, `api/api_discovery/order_b2b_kafka_consume_debug.py`, `api/api_discovery/order_b2b_service.py` |
| §7 System: Security | 0 | 0 | 0 | `api/api_discovery/order_b2b_service.py`, `security/declare_security.py` |

_Declarative rules (sum, count, formula, copy, constraint, Allocate) are enforced by the engine on every path. Python functions and events are code: review them as code. Code written counts the project's own files (rules, services, APIs, integration, tests), not the generated scaffold. Code lines leave out blank lines, comments and docstrings, on both sides; the legacy total from the inventory counts every line. To compare like with like, set the legacy's logic and other code against code written without tests and models: the data model is generated here, and the inventory lists the code the extraction read, not its tests._

_Lines compare code, not capability. The generated parts (API, Admin App, optimistic locking, OpenAPI, MCP) cost no lines here, and usually do more than the legacy code they replace: a hand-written API often omits sorting, filter operators, related rows or locking. So a line count understates the difference._

See [Requirements Traceability Report (RTR)](Requirements%20Traceability%20Report.md) for each requirement's rules, tests and logic logs.
