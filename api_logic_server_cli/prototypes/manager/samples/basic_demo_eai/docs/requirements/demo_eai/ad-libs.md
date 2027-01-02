## Ad-Libs Report
**6 items need your review. 9 FYIs — standard patterns, no action needed.**

---

## Walkthrough

Built by Claude Code, model claude-opus-5-5, in the level 1 diagnostic run of 2026-12-20.

1. **Basic data model** — basic_demo: Customer, Order, Item, Product (from samples/dbs/basic_demo.sqlite).
2. **Derived/predicted schema additions** — no constants for SysConfig (the project has no sys_config table; see 🔴 on the 3000 threshold); 2 EAI tables (order_b2b_message blob, order_b2b_request log); daily_flow bucket table keyed by day, with CreatedOnDay FKs on order and both EAI tables; no Allocate, no Request Pattern.
3. **Create db** — one DDL pass + rebuild-from-database: 3 new tables, 1 new column; 7 tables in all.
4. **Run impl-req** — 5 check-credit rules (copy, formula, 2 sums, constraint); 12 dashboard rules (counts, a sum, formulas, insert_parent); 2 after-flush events (order_b2b bridge, shipping publish); a B2B API service, a Kafka subscribe pipeline, a publish mapper, a row-level security grant, a dashboard service.
5. **Test data / testing** — backfill of the existing orders' day keys through the rules (2 day buckets); smoke-tested by API: B2B order, credit rejection, simulated message, shipping publish, sales grant. Behave tests are a later script step.

<details markdown>
<summary>Full diagnostic detail (DDL change list, rule plan, rejected alternatives, replay log)</summary>

### 🟢 Diagnostic Appendix

#### Pre-Coding Analysis
*(written before any code — both phases completed in order)*

**Phase 1 — Schema Impact Assessment**
Files read: `requirements.md` (all steps), `message_formats/*` (all files), `database/models.py`

| Step | Signal |
|---|---|
| Step 1 — Check Credit | Rule.sum / Rule.copy / Rule.formula / Rule.constraint; all columns already present (Customer.balance, Order.amount_total, Item.amount, Item.unit_price) |
| Step 2 — B2B API (OrderB2B) | Custom API + RowDictMapper; "record each request, with its outcome" → request log table `order_b2b_request` |
| Step 3 — Kafka Subscribe (order_b2b) | EAI detected → blob table `order_b2b_message` (2-message design) |
| Step 4 — Kafka Publish (order_shipping) | after_flush_row_event + by-example publish mapper; no schema change |
| Step 5 — Security | Grant on Customer for role `sales`; no schema change |
| Step 6 — Order Flow Dashboard | Per-day totals → `daily_flow` (PK `day`), `CreatedOn` + `CreatedOnDay` on Order, message and request tables, stamping on; Rule.count / Rule.sum with insert_parent |

DDL change list *(one row per change — covers ALL steps, run once before any coding)*:

| Table | Change | Reason |
|---|---|---|
| daily_flow | CREATE TABLE (day TEXT PK; order_count, order_amount; message_received/processed/rejected/pending_count; request_received/processed/rejected/pending_count) | Step 6 — Rule.count / Rule.sum (insert_parent) + Rule.formula (pending) |
| order | ADD COLUMN CreatedOnDay TEXT REFERENCES daily_flow(day) | Step 6 — day key (stamped from CreatedOn) |
| order_b2b_message | CREATE TABLE (id, CreatedOn DATETIME, CreatedOnDay TEXT FK daily_flow, payload TEXT NOT NULL, is_processed BOOLEAN default 0, error_text TEXT) | Step 3 — EAI blob table; Step 6 — counted per day |
| order_b2b_request | CREATE TABLE (id, CreatedOn DATETIME, CreatedOnDay TEXT FK daily_flow, payload TEXT, is_processed BOOLEAN default 0, error_text TEXT) | Step 2 — request log; Step 6 — counted per day |

Patterns recognized *(from `logic_patterns.md`; only patterns the requirement did NOT name)*:

| Step | Phrase that matched | Pattern → construct | |
|---|---|---|---|
| Step 6 — Order Flow Dashboard | "maintain daily totals of orders ... and of order_b2b messages and B2B requests" | Buckets → `insert_parent=True` on the daily_flow counts and sums | 🟡 clear |
| Step 6 — Order Flow Dashboard | "date each Order, message and request when it arrives" | Stamping → `all_classes_stamping.py` (CreatedOn, CreatedOnDay), not per-table events | 🟡 clear |
| Step 6 — Order Flow Dashboard | "showing a day with no activity as zero" | Absence of an event → no rule creates a quiet day's row; the dashboard query fills the 30-day window with zeros | 🟡 clear |
| Step 1 — Check Credit | "copy the price from the product" | Snapshot vs. live → `Rule.copy` (snapshot) | 🟡 clear (the requirement says "copy") |
| Step 4 — Kafka Publish | "When date_shipped is set ... publish" | Integration → `after_flush_row_event` with `when_condition` | 🟡 clear |

Why not rules *(one row per requirement built with no Rule.*)*:

| Requirement | What was built | Rule considered | Why it cannot express it |
|---|---|---|---|
| §2 B2B API | custom API service + RowDictMapper (the rules of §1 and §6 run on what it inserts) | none needed | receiving and mapping a partner message is integration, not a derivation; the order's logic is the §1 rules |
| §3 Kafka Subscribe | consumers, mapper, debug endpoint (row-event bridge is a Rule.after_flush_row_event) | none needed | consuming a message is integration; the rules run on the rows it inserts |
| §5 Security | Grant (row filter) | none | read authorization is security, not logic |

**Phase 2 — CE / Pattern Assessment**
Files read: `eai_subscribe.md`, `logic_bank_api.md`, `logic_bank_patterns.md` (headings and anti-patterns), `queries_dashboards.md`, `logic_patterns.md`

| Step | Rule Plan |
|---|---|
| Step 1 — Check Credit | Rule.copy(Item.unit_price) + Rule.formula(Item.amount) + Rule.sum(Order.amount_total) + Rule.sum(Customer.balance where date_shipped is None) + Rule.constraint(Customer, name=credit_limit_check) |
| Step 2 — B2B API | OrderB2B service: request row committed first (Tx 1), then mapper insert; on success is_processed, on failure error_text on the governed session |
| Step 3 — Kafka Subscribe | 2-message EAI — 9 artifacts (blob table, handlers, bridge, mapper, sample, debug endpoint, admin entry, reset script, test publisher) |
| Step 4 — Kafka Publish | Rule.after_flush_row_event(Order, send_row_to_kafka, when_condition date_shipped set, mapper order_shipping, name=shipping_publish) |
| Step 5 — Security | Grant(Customer, sales, filter credit_limit >= 3000 or balance > 0) |
| Step 6 — Dashboard | 4 Rule.count + 1 Rule.sum on Order; 3 Rule.count each on message and request tables (received, processed, rejected), insert_parent; 2 Rule.formula (pending); /dashboard + /chart_graphics + home.js |

Anti-patterns confirmed clear:
- [x] No parent flag where Rule.count on child table is correct
- [x] No `as_expression=lambda row: my_func(row)` — using `calling=my_func`
- [x] No `session.query()` inside formula or row_event
- [x] EAI: named dict return from mapper confirmed, 2-message design confirmed

**Implementation Plan** *(ordered steps written before any file was changed)*:

| Step | What was planned |
|---|---|
| 1 | DDL (daily_flow, order.CreatedOnDay, order_b2b_message, order_b2b_request) + rebuild-from-database; turn stamping on |
| 2 | check_credit.py (5 rules) |
| 3 | OrderB2BMapper + order_b2b_service.py (request log) |
| 4 | order_b2b subscribe pipeline (9 artifacts) |
| 5 | order_shipping publish mapper + shipping_notification.py |
| 6 | declare_security.py: sales grant |
| 7 | order_flow_dashboard.py (daily totals rules), backfill day keys of existing orders, dashboard_services.py, home.js |
| 8 | per-logic-file requirements.md, verification pass, ad-libs, TL;DR |

---

#### Execution Metrics

| Metric | Value |
|---|---|
| Started | 2026-12-20 16:32 |
| Ended | 2026-12-20 16:40 |
| Active Time | 7 min |
| User Wait | 1 min (questions and turn ends; wall time 8 min) |
| Model | claude-opus-5-5 |
| AI Responses | 42 |
| Output Tokens | 35,037 |
| Input Tokens | 397,186 new + 13,026,871 from cache |
| Strategy Used | Rules for every derivation and check (check credit, daily totals); EAI 2-message design for Kafka; mapper-based B2B service; after-flush publish with a mapper |
| CE Files Loaded | implement_requirements.md, logic_bank_api.md, logic_bank_patterns.md, logic_patterns.md, eai_subscribe.md, queries_dashboards.md |
| Schema Read First | Yes — models.py read before any logic or mapper |
| Sample Data Read | Yes — message_formats/* read before the mappers |
| Subagent Used | No — single pass |
| Self-Verification | Yes — server started, every requirement exercised by curl, logs/als.log read |
| Lightweight Checks Used | Yes — curl + logs |
| Gate Test Run Count | 0 — Behave tests come later in the script |
| Gate Test Purpose | — |
| Error Correction Loops | 1 |
| Long-Run Diagnostics | None |

**Error Correction Loops:**

```
Loop 1:
  Symptom:   a B2B order with no Notes was rejected ("dict_to_row() failed"), not credit-checked
  Diagnosis: logs/als.log: "Unable to find either Notes in row_dict"
  Fix:       order_b2b_service.py defaults Notes to None (Notes is optional for partners)
  Time:      ~1 min
  Root cause type: CE gap (RowDictMapper requires every mapped field; the guide does not say so)
```

---

### 🔴 Review Required
| Location | Issue | Action |
|---|---|---|
| `logic/logic_discovery/check_credit.py:31` | "unpaid" is not defined: read as `date_shipped is None` (ship = settled), the basic_demo convention | Confirm, or name the column that means paid |
| `security/declare_security.py:63` | The 3000 threshold is a literal in the grant filter: the project has no sys_config table to hold it | Confirm, or add sys_config and read it there |
| `database/models.py` | Domain-floor constraints `quantity > 0` and `unit_price > 0` on Item were not added: the spec does not state them | Say so if you want them |
| `logic/logic_discovery/order_b2b_consume.py:34` | The bridge publishes on insert of a blob with a payload; in simulated mode the blob is created processed, in one transaction, and the bridge's guard skips the publish | Confirm the simulated path is acceptable (it runs the same parse function) |
| `security/declare_security.py:59` | The requirement states only the sales row filter; sales was made read only (no insert, update or delete) | Say what else sales may do |
| `api/api_discovery/dashboard_services.py:97` | The dashboard is not filtered by security (its iframe sends no login token; see docs/context/queries_dashboards.md): a sales user sees totals over all customers' orders | Totals only, no rows or names; confirm that is acceptable |

---

### 🟡 FYI
- `logic/logic_discovery/system/all_classes_stamping.py:72` — stamping turned on: CreatedOn and CreatedOnDay date each Order, message and request when it arrives (§6 "date each ... when it arrives")
- `database/test_data/backfill_day_keys.py` — the 5 existing orders got CreatedOnDay from CreatedOn, through the rules, so the daily totals include them
- `logic/logic_discovery/order_flow_dashboard.py:21-32` — `insert_parent=True`: the first order, message or request of a day creates its daily_flow row (bucket pattern)
- `logic/logic_discovery/order_flow_dashboard.py:27,32` — "not yet done" = received − processed − rejected
- `logic/logic_discovery/shipping_notification.py:20` — `when_condition`: publishes once, when date_shipped becomes set (not on every later edit)
- `integration/kafka/kafka_publish_discovery/order_shipping.py` — field exceptions map order_shipping.json names to the model (order_id→id, total→amount_total, ...)
- `api/api_discovery/order_b2b_service.py:64` — Notes defaults to None when a partner omits it
- `api/api_discovery/order_b2b_service.py` — each request is recorded first (Tx 1), so a rejected request is kept with its error_text
- `api/api_discovery/dashboard_services.py` — a 30-day window, zero-filled; charts render on every request (current data each time)

</details>
