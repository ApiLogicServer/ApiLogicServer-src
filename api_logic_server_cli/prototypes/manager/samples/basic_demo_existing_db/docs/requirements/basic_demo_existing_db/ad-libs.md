## Ad-Libs Report
**2 items need your review. 9 FYIs — standard patterns, no action needed.**

---

## Walkthrough

Built by Claude Code (Claude Opus 5.5), from the Manager's From Requirements route, on `samples/dbs/basic_demo.sqlite`.

1. **Data model** — the database had every table and column the requirements name, including `Order.notes` ("Include a notes field for orders" needed no change). Added `sys_outbox` for the Kafka deferred send. No SysConfig constants, no lookups, no Request Pattern.
2. **Add the derived columns** — none needed: the database had them (`Customer.balance`, `Order.amount_total`, `Item.amount`, `Item.unit_price`). One DDL (sys_outbox) + rebuild-from-database — 7 tables.
3. **Write the rules** — 2 sums, 1 formula, 1 copy, 1 constraint (`place_order/check_credit.py`); 1 after_flush_row_event publish (`app_integration.py`).
4. **Load sample data** — your database's data (5 customers, 5 orders, 5 items, 6 products); its stored totals already matched the rules.
5. **Smoke-test the rules** — server started, 5 API checks passed (quantity change rolls up to balance; credit limit rejects; new Item copies price; shipping drops balance and writes the outbox message; a later notes edit does not re-publish). No Behave tests (on request).

<details markdown>
<summary>Full diagnostic detail (DDL change list, rule plan, rejected alternatives, replay log)</summary>

### 🟢 Diagnostic Appendix

#### Pre-Coding Analysis
*(written before any code — both phases completed in order)*

**Phase 1 — Schema Impact Assessment**
Files read: `requirements.md` (all steps), `message_formats/*` (none exist), `database/models.py`

| Step | Signal |
|---|---|
| Notes field for orders | no schema change (`Order.notes` exists) |
| Step 1 — Check Credit | Rule.sum needed (balance, amount_total) — columns exist; Rule.formula, Rule.copy — columns exist |
| Step 2 — App Integration | Kafka publish — deferred send needs `sys_outbox` |

DDL change list *(one row per change — covers ALL steps, run once before any coding)*:

| Table | Change | Reason |
|---|---|---|
| sys_outbox | CREATE TABLE sys_outbox (DDL from integration/kafka/outbox.py) | Step 2 — Kafka deferred send |

Patterns recognized *(from `logic_patterns.md`; only patterns the requirement did NOT name)*:

| Step | Phrase that matched | Pattern → construct | |
|---|---|---|---|
| Step 1 — Check Credit | "The Item unit_price is copied from the Product unit_price" | Snapshot vs. live → Rule.copy (snapshot) | 🟡 clear |
| Step 1 — Check Credit | "balance is the sum of the unshipped Order amount_total" | Running balance → Rule.sum with where | 🟡 clear |
| Step 2 — App Integration | "Publish the Order to Kafka topic" | Integration → after_flush_row_event, deferred send | 🟡 clear |

Why not rules *(one row per requirement built with no Rule.*: only services, functions or events)*:

None.

**Phase 2 — CE / Pattern Assessment**
Files read: `logic_bank_api.md` (RULE NAMES, Directory Structure sections), `implement_requirements_reference.md` (Part 2, Kafka publish), project CE STEP 2.6

| Step | Rule Plan |
|---|---|
| Step 1 — Check Credit | Rule.constraint(Customer, name=credit_limit_check) + Rule.sum(Customer.balance) + Rule.sum(Order.amount_total) + Rule.formula(Item.amount) + Rule.copy(Item.unit_price) |
| Step 2 — App Integration | Rule.after_flush_row_event(Order, send_row_to_kafka, when_condition date_shipped is not None, deferred, name=shipping_publish) |

Anti-patterns confirmed clear:
- [x] No parent flag where Rule.count on child table is correct
- [x] No `as_expression=lambda row: my_func(row)` — using `calling=my_func`
- [x] No `session.query()` inside formula or row_event
- [x] EAI: not applicable (publish only, no consume)

**Implementation Plan** *(ordered steps written before any file was changed)*:

| Step | What was planned |
|---|---|
| 1 | Run DDL (sys_outbox) + rebuild-from-database |
| 2 | Write logic/logic_discovery/place_order/check_credit.py — 5 rules |
| 3 | Write logic/logic_discovery/app_integration.py — 1 publish event |
| 4 | Start server, one API check per requirement |

---

#### Execution Metrics

| Metric | Value |
|---|---|
| Started | 2027-01-01 15:57 |
| Ended | 2027-01-01 16:01 (wall time from `date`) |
| Active Time | not available (ai_usage.py reported 1 min for a window it closed at 15:59) |
| User Wait | 0 min |
| Model | Claude Opus 5.5 (Claude Code) |
| AI Responses | not available |
| Output Tokens | not available (ai_usage.py: no usage entries in the session file for this window) |
| Input Tokens | not available |
| Strategy Used | Existing database; rules only, no derived-column DDL; one sys_outbox table for deferred Kafka send |
| CE Files Loaded | implement_requirements.md, logic_patterns.md (table), logic_bank_api.md (parts), implement_requirements_reference.md (Kafka part) |
| Schema Read First | Yes — models.py read before any logic |
| Sample Data Read | No message_formats (none given) |
| Subagent Used | No — single pass |
| Self-Verification | Yes — server started, 5 API checks, logs checked |
| Lightweight Checks Used | Yes — curl + sqlite3 + logs |
| Gate Test Run Count | 0 (no Behave tests created) |
| Gate Test Purpose | n/a |
| Error Correction Loops | None |
| Long-Run Diagnostics | None |

**Error Correction Loops**: None — implementation passed on first run.

---

### 🔴 Review Required
| Location | Issue | Action |
|---|---|---|
| `logic/logic_discovery/place_order/check_credit.py:14` | A Customer with no credit limit (null) passes the check: the spec does not say what a missing limit means, and without the guard the comparison fails with an error. | Confirm "no limit = unlimited", or make credit_limit required. |
| `logic/logic_discovery/place_order/check_credit.py:16-17` | Domain-floor constraints not added: `quantity > 0`, `unit_price > 0` (the spec does not state them). | Say so if you want them. |

---

### 🟡 FYI
- `logic/logic_discovery/place_order/check_credit.py:15` — "unshipped" read as `date_shipped is None`, the only shipping column.
- `logic/logic_discovery/place_order/check_credit.py:14` — "less than" kept strict (`<`), as written.
- `logic/logic_discovery/app_integration.py:11` — sent after the commit, retried if Kafka is down; the receiver may get a message twice (sys_outbox, deferred send). The whole Order row is sent (no message format given).
- `logic/logic_discovery/app_integration.py:11` — `when_condition`: publishes once, when date_shipped becomes set; later edits of a shipped order do not re-publish (checked: notes edit wrote no second message).
- `logic/logic_discovery/app_integration.py` — placed flat (not under place_order/): the prompt gives "Use case: App Integration" as its own use case, with no context phrase.
- `database/models.py` — `Order.notes` already existed; "Include a notes field for orders" required no change.

</details>
