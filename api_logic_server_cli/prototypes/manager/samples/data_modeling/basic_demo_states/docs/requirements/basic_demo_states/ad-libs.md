## Ad-Libs Report
**7 items need your review (1 resolved Dec 10). 9 FYIs — standard patterns, no action needed.**

---

## Walkthrough

1. **Basic data model** — the existing basic_demo tables (Customer, Order, Item, Product, Supplier, ProductSupplier), from `samples/dbs/basic_demo.sqlite`.
2. **Derived/predicted schema additions** — two state columns on Order, each with a state table and a transition table (Rule.state); `sys_config` for the two constants (10 units, 10%); `Product.is_green`; derived columns `Order.item_count`, `Order.green_quantity`, `Item.is_green`, `Item.discount_percent`; record columns `submitted_on`, `discount_approved`, `approved_by`, `approved_on`. No Allocate, no Request Pattern.
3. **Create db** — DDL + `rebuild-from-database`: 11 tables (5 new). Existing rows backfilled (states, counts, flags).
4. **Run impl-req** — 2 Rule.state, 3 sum, 1 count, 2 formula, 2 copy, 7 constraints, 3 early events, 1 after-flush (Kafka) event; 7 action endpoints; 7 Admin App buttons; Keycloak security.
5. **Test data / testing** — sample data kept. 29 API scenarios run live (every state move, every rejection, the discount, the lock, credit limit): all passed; test rows removed. Behave tests added after the build: 32 scenarios, all passing (Dec 10).

<details markdown>
<summary>Full diagnostic detail (DDL change list, rule plan, rejected alternatives, replay log)</summary>

### 🟢 Diagnostic Appendix

#### Pre-Coding Analysis

**Phase 1 — Schema Impact Assessment**
Files read: `samples/prompts/basic_demo_states.prompt` (all steps), `database/models.py`. No message_formats.

| Step | Signal |
|---|---|
| Check Credit | Rule.sum ×2, formula, copy, constraint: columns present; Item.amount extended by the discount (🔴 below) |
| Order Fulfillment | States moved by actions → Rule.state + state/transition tables; Rule.sum (green units), Rule.count (at least one Item); record columns |
| Order Payment | Rule.state + state/transition tables |
| App Integration | after_flush_row_event to Kafka; no schema change |
| Security ("add security") | Docker running, Keycloak up → Keycloak provider |

DDL change list:

| Table | Change | Reason |
|---|---|---|
| sys_config | CREATE TABLE (1 row: discount_review_quantity 10, green_discount_percent 10) | Fulfillment 2, 3 — constants |
| fulfillment_state, fulfillment_transition | CREATE TABLE + 9 transition rows | Fulfillment 1-6 — Rule.state |
| payment_state, payment_transition | CREATE TABLE + 3 transition rows | Payment 1-3 — Rule.state |
| product | ADD COLUMN is_green BOOLEAN | Fulfillment 2, 3 — "green Products" |
| item | ADD COLUMN is_green BOOLEAN | Rule.copy, feeds the green sum's where= |
| item | ADD COLUMN discount_percent NUMERIC(7,4) | Rule.formula, input to Item.amount |
| order | ADD COLUMN fulfillment_status, payment_status TEXT | Rule.state columns |
| order | ADD COLUMN item_count INTEGER | Rule.count — "at least one Item" |
| order | ADD COLUMN green_quantity INTEGER | Rule.sum — "more than 10 units of green Products" |
| order | ADD COLUMN submitted_on, approved_on DATETIME; approved_by TEXT; discount_approved BOOLEAN | Fulfillment 2, 3 — record when / who |

**Phase 2 — CE / Pattern Assessment**
Files read: `logic_bank_api.md` (incl. "Work in Progress, then Actions"), `implement_requirements.md`, `security.md`.

| Step | Rule Plan |
|---|---|
| Check Credit | constraint + 2 sum + formula + copy |
| Order Fulfillment | Rule.state (routing condition "green") + copy/sum/count + transition constraints and early events gated on the action or the entered state + lock constraints on Order and Item |
| Order Payment | Rule.state + transition constraint |
| App Integration | after_flush_row_event, when_condition = entered Shipped |

Anti-patterns confirmed clear:
- [x] No parent flag where Rule.count on child table is correct (green units and item count are child aggregates)
- [x] No `as_expression=lambda row: my_func(row)`
- [x] No `session.query()` inside formula or row_event (only `SysConfig.current()`)
- [x] No dicts of allowed moves or per-button events: the moves are transition rows
- [x] EAI: n/a

**Implementation Plan**:

| Step | What was planned |
|---|---|
| 1 | Create project from basic_demo.sqlite |
| 2 | DDL + backfill + rebuild-from-database |
| 3 | Logic files under `logic/logic_discovery/order_to_cash/` |
| 4 | Action endpoints (`customize_models.py`) and buttons (`admin.yaml`) |
| 5 | add-auth (Keycloak), start server, run scenarios as manager (sam) and sales (s1) |

---

#### Execution Metrics

| Metric | Value |
|---|---|
| Started | 2026-12-10 11:39 |
| Ended | 2026-12-10 11:46 |
| Active Time | 5 min (ai_usage.py, at 11:44; the write-up after it is not counted) |
| User Wait | 0 min (questions and turn ends; wall time 5 min) |
| Model | claude-opus-5-5 |
| AI Responses | 29 |
| Output Tokens | 28,581 |
| Input Tokens | 191,222 new + 8,382,646 from cache |
| Strategy Used | Rule.state per state column, transitions as data; actions as transient attributes set by POST endpoints; discount as an Order input (discount_approved) that Item.discount_percent derives from |
| CE Files Loaded | logic_bank_api.md, implement_requirements.md, security.md (parts) |
| Schema Read First | Yes |
| Sample Data Read | n/a (no message formats) |
| Subagent Used | No — single pass |
| Self-Verification | Yes — server started with Keycloak, 29 API scenarios, logs checked |
| Lightweight Checks Used | Yes — API scenario script + logs/als.log |
| Gate Test Run Count | 2 clean runs (1 more failed only from left-over test rows) |
| Gate Test Purpose | Final verification |
| Error Correction Loops | 1 |
| Long-Run Diagnostics | None |

```
Loop 1:
  Symptom:   approved_by recorded "DotMapX()" instead of the user name
  Diagnosis: read security/authentication_provider/keycloak/auth_provider.py — the Keycloak user's name is .name, not .id
  Fix:       _current_user_name() uses .name when present, else .id (SQL provider)
  Time:      ~1 min
  Root cause type: missing read (security provider user object)
```

---

### 🔴 Review Required
| Location | Issue | Action |
|---|---|---|
| `logic/logic_discovery/order_to_cash/place_order/check_credit.py:33` | **The deliberate conflict.** Check Credit 4 says amount = quantity * unit_price; Approve Discount says green Items get 10% off. Resolved by EXTENDING clause 4, not replacing it: amount = quantity * unit_price * (100 - discount_percent) / 100, where discount_percent (0 by default) is set by the approval (`order_fulfillment.py:89`). With no approved discount, clause 4 holds exactly. | Confirm, and if so reword Check Credit 4 to name the discount percent. |
| `logic/logic_discovery/order_to_cash/order_fulfillment.py:64-72` | The approval does not write Item amounts. It sets `Order.discount_approved`; `Item.discount_percent` is a formula (green Item of an approved Order → SysConfig green_discount_percent, else 0), so amounts, totals and balance re-derive. A green Item added to an approved Order would also get it, but the lock blocks that. | Confirm the discount is a rule, not a one-time write. |
| `logic/logic_discovery/order_to_cash/place_order/check_credit.py:30` | "unshipped" kept as `date_shipped is None` (as written). A **Cancelled** Order is unshipped, so it still counts in the balance. | ✅ **Resolved Dec 10:** yes. The prompt now says "unshipped, not Cancelled", and the rule uses this `where=`. |
| `logic/logic_discovery/order_to_cash/order_fulfillment.py:96-97` | "Once Submitted" read as: anything but Started is locked (Discount Review, Submitted, Shipped and Cancelled). Locked Order columns: notes, customer, Items (via item_count), date_shipped, the approval columns; Item: quantity, product. An action in progress passes. | Confirm Discount Review and Cancelled Orders are locked. |
| `database/db.sqlite` (product) | "green Products": no such data existed. Added `Product.is_green`; set only for the product named "Green" (id 5). No existing Item uses it. | Mark the real green products. |
| `database/db.sqlite` (order) | Existing Orders backfilled: shipped (1, 4) → Shipped / Paid; unshipped (2, 3, 5) → Started / Unpaid. | Confirm (unshipped ones could instead be Submitted). |
| `logic/logic_discovery/order_to_cash/order_payment.py:20` | "Submitted (fulfillment) first" read as fulfillment_status == 'Submitted' exactly (not Discount Review). | Confirm. |
| `logic/logic_discovery/order_to_cash/order_fulfillment.py:87` | Approve and Reject require the manager role (Keycloak realm role `manager`: users sam, u2). Not added: who may Submit, Invoice, Pay, Ship or Cancel (spec is silent; any user with update access may). Also not added (domain floor): quantity > 0. | Say if other actions need roles, or quantity > 0. |

---

### 🟡 FYI
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:76` — Rule.state for fulfillment; moves are the 9 rows of `fulfillment_transition`; submit is routed by condition "green" (green_quantity > SysConfig.discount_review_quantity, i.e. more than 10, so exactly 10 goes to Submitted).
- `logic/logic_discovery/order_to_cash/order_payment.py:18` — Rule.state for payment; 3 rows of `payment_transition`.
- `database/db.sqlite` (sys_config) — 10 units and 10% are SysConfig columns, read with `SysConfig.current()`; no sys_config FK.
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:80-82` — Item.is_green copied from Product (snapshot); green_quantity and item_count are a sum and a count.
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:92-93` — Ship: "must be Paid" is a transition constraint on entering Shipped; date_shipped set to today on entering Shipped.
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:32-43` — approved_by is the signed-in user's name (Keycloak preferred_username); 'public' with security off.
- `logic/logic_discovery/order_to_cash/app_integration.py:16` — Kafka publish once, on entering Shipped (when_condition); whole Order row (no message format given). KAFKA_SERVER is not set, so it is logged, not sent; a broker is running locally if you want it live.
- `database/customize_models.py` — 7 action endpoints, `POST /api/Order/<id>/<action>`; `ui/admin/admin.yaml` — 7 buttons with show_when by state (Ship also needs Paid; Invoice also needs Submitted).
- `ui/admin/admin.yaml` — rebuild-from-database replaced the (unmodified) admin.yaml directly; the original is `admin.yaml.bak`.

</details>
