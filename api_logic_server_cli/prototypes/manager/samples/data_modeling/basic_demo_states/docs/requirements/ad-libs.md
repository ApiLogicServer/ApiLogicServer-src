## Ad-Libs Report
**8 items need your review (1 resolved Dec 11). 9 FYIs — standard patterns, no action needed.**

---

## Walkthrough

1. **Basic data model** — basic_demo as given (Customer, Order, Item, Product, Supplier, ProductSupplier); states recognized in Order Fulfillment and Order Payment.
2. **Derived/predicted schema additions** — SysConfig (review quantity 10, discount 10%); state and transition tables for both state columns (`sys_fulfillment_*`, `sys_payment_*`); Order state, stamp, discount and aggregate columns; `green` on Product and Item; no Allocate, no Request Pattern.
3. **Create db** — DDL + rebuild-from-database: 11 tables (5 new); existing Orders given states from their data, new derived columns backfilled.
4. **Run impl-req** — 2 Rule.state, 3 sum, 1 count, 2 formula, 2 copy, 7 constraint (4 transition, 2 lock, credit), 3 early events, 1 Kafka publish; action attributes + 7 action methods (customize_models.py); 7 Admin App buttons.
5. **Test data / testing** — basic_demo data kept; server started with Keycloak security, 26 API checks of every action and rejection passed (as `sam`, manager, and `admin`, not a manager), test orders then removed. No Behave tests yet (say "create tests").

---

### 🔴 Review Required
| Location | Issue | Action |
|---|---|---|
| `logic/logic_discovery/order_to_cash/place_order/check_credit.py:43` | **Conflict between two explicit clauses**: Check Credit 4 says the amount is quantity * unit_price; Approve Discount says green Items get 10% off. Resolved by extending clause 4: the amount is less the Item's `discount_percent` (0 unless approved), which the approve action sets through `Order.discount_percent` (`order_fulfillment.py:64`). Unchanged for every Item without a discount. Alternative rejected: an event writing `Item.amount` (overrides a derived column). | Confirm, and reword Check Credit 4 if you agree ("less the Item's discount percent") |
| `database/models.py` (Product.green) | "green Products" is not defined in the data: added a yes/no `green` column to Product (copied to Item), and set it only for the product named **Green**. Alternative rejected: a product category lookup table. | Confirm the column, and which products are green |
| `logic/logic_discovery/order_to_cash/order_fulfillment.py:72-77` | "Once Submitted" read as "once the submit action has run": a **Discount Review** Order is locked too. Locked Order columns: notes, customer_id, CreatedOn, and its Items (via item_count); Item columns: quantity, product_id, order_id. | Confirm Discount Review is locked, and the column lists |
| `logic/logic_discovery/order_to_cash/order_fulfillment.py:72` | Deleting a submitted Order is not covered by the lock (constraints run on insert and update). Deleting its Items is (item_count changes). | Say if Order delete must be blocked (a security grant or a delete event) |
| `database/models.py` (Order.discount_percent) | `Order.discount_percent` is an input set by the approve action; nothing stops a user from PATCHing it on a Started Order (giving a discount without approval). | Resolved Dec 11: constraint `Order.discount_by_approval` (it changes only on Approve Discount), plus `Item.item_discount_follows_order` (a PATCH of an Item's discount_percent was also accepted, because a formula whose inputs did not change is not re-derived). Both tested. |
| `logic/logic_discovery/order_to_cash/order_payment.py:25` | Cancel is allowed from Submitted even when the Order is Invoiced or Paid (the requirements do not say). | Say if Cancel needs a payment condition, or a refund state |
| `database/db.sqlite` (existing orders) | Existing Orders were given states from their data: shipped (date_shipped set) → Shipped / Paid; the rest → Started / Unpaid. | Confirm |
| `logic/logic_discovery/order_to_cash/place_order/check_credit.py:43` | Domain-floor constraints not added: the spec does not state them (Item quantity > 0, unit_price > 0). | Say if you want them |

---

### 🟡 FYI
- `logic/logic_discovery/order_to_cash/place_order/check_credit.py:37` — "less than the credit limit" implemented as `<=` (boundary convention).
- `logic/logic_discovery/order_to_cash/place_order/check_credit.py:39` — "unshipped" read as `date_shipped is None` (Ship always sets it).
- `logic/logic_discovery/order_to_cash/place_order/check_credit.py:43` — Item amount rounded to cents (half up) now that a percent discount can produce fractions of a cent.
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:49` — Constants: "more than 10 units" and "a 10% discount" are `sys_config.discount_review_quantity` and `green_discount_percent`, read with `SysConfig.current()`; "more than" is strict `>`.
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:55-56` — Existence check: "at least one Item" is `Order.item_count` (Rule.count) and a transition constraint on submit.
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:61` — "manager" is the security role `manager` (Keycloak users `sam`, `u2`); approved_by is `Security.current_user_name()`.
- `logic/logic_discovery/order_to_cash/order_payment.py:25` — "Submitted (fulfillment) first" read as `fulfillment_status == 'Submitted'` at the moment of Invoice.
- `logic/logic_discovery/order_to_cash/app_integration.py:20` — publish once, on entering Shipped (`when_condition`); no message format given, so the whole Order row is sent. `KAFKA_SERVER` is not set in `config/default.env`, so messages are simulated (logged) until it is.
- `ui/admin/admin.yaml` — rebuild-from-database rewrote admin.yaml directly (previous copy in `admin.yaml.bak`, no admin-merge.yaml); 7 action buttons added under Order, shown by state. `Product.count_suppliers` has no rule (no requirement names it).

<details markdown>
<summary>Full diagnostic detail (DDL change list, rule plan, rejected alternatives, replay log)</summary>

### 🟢 Diagnostic Appendix

#### Pre-Coding Analysis
*(written before any code — both phases completed in order)*

**Phase 1 — Schema Impact Assessment**
Files read: `samples/prompts/basic_demo_states.prompt` (all steps), no `message_formats/*`, `database/models.py`

| Step | Signal |
|---|---|
| Check Credit | Rule.sum ×2, Rule.formula, Rule.copy, Rule.constraint; clause 2 adds "not Cancelled" (needs the fulfillment state) |
| Order Fulfillment | States (named): Rule.state on Order.fulfillment_status; Rule.count (item_count), Rule.sum (green_quantity); SysConfig constants; Lock |
| Order Payment | States (named): Rule.state on Order.payment_status |
| App Integration | after_flush_row_event to Kafka, no message format given (whole row) |

DDL change list *(one row per change — covers ALL steps, run once before any coding)*:

| Table | Change | Reason |
|---|---|---|
| sys_config | CREATE TABLE (one row): discount_review_quantity INTEGER 10, green_discount_percent NUMERIC 10 | Fulfillment 2, 3 — constants |
| sys_fulfillment_state | CREATE TABLE (name PK) + 6 rows | Fulfillment — Rule.state state table |
| sys_fulfillment_transition | CREATE TABLE + 9 rows | Fulfillment — Rule.state transitions |
| sys_payment_state | CREATE TABLE (name PK) + 3 rows | Payment — Rule.state state table |
| sys_payment_transition | CREATE TABLE + 3 rows | Payment — Rule.state transitions |
| order | ADD fulfillment_status TEXT FK, default Started | Fulfillment 1 — Rule.state column |
| order | ADD payment_status TEXT FK, default Unpaid | Payment 1 — Rule.state column |
| order | ADD date_submitted DATETIME | Fulfillment 2 — set by event on submit |
| order | ADD approved_by TEXT, date_approved DATETIME | Fulfillment 3 — set by event on approve |
| order | ADD discount_percent NUMERIC | Fulfillment 3 — input set by approve |
| order | ADD item_count INTEGER | Fulfillment 2 — Rule.count (at least one Item) |
| order | ADD green_quantity INTEGER | Fulfillment 2 — Rule.sum (routing condition) |
| product | ADD green BOOLEAN | Fulfillment 2 — "green Products" classification |
| item | ADD green BOOLEAN | Fulfillment 2 — Rule.copy (sum where= reads child columns only) |
| item | ADD discount_percent NUMERIC | Fulfillment 3 — Rule.formula, feeds Item.amount |

Patterns recognized *(from `logic_patterns.md`; only patterns the requirement did NOT name)*:

| Step | Phrase that matched | Pattern → construct | |
|---|---|---|---|
| Fulfillment 2, 3 | "more than 10 units", "a 10% discount" | Constants → sys_config columns, read with SysConfig.current() | 🟡 clear |
| Fulfillment 2 | "The Order must have at least one Item" | Existence check → Rule.count + constraint on the submit action | 🟡 clear |
| Fulfillment 7 | "Once Submitted, the Order and its Items cannot be changed" | Lock → one constraint per table | 🟡 clear |
| Fulfillment 2 | "green Products" | Types/Lookup → a `green` boolean on Product, copied to Item | 🔴 judgment call: a product category lookup table rejected (one yes/no axis named) |
| Fulfillment 3 vs Check Credit 4 | "green Items get a 10% discount" vs "Item amount is the quantity * unit_price" | Action sets an input (discount percent); the amount formula reads it | 🔴 judgment call: conflict between two explicit clauses |

**Phase 2 — CE / Pattern Assessment**
Files read: `logic_bank_api.md`, `logic_patterns.md` (no EAI)

| Step | Rule Plan |
|---|---|
| Check Credit | Rule.sum(Customer.balance, where unshipped and not Cancelled), Rule.sum(Order.amount_total), Rule.formula(Item.amount, less discount), Rule.copy(Item.unit_price), Rule.constraint(credit_limit_check) |
| Order Fulfillment | Rule.state(fulfillment_status, condition green); Rule.count(item_count); Rule.copy(Item.green); Rule.sum(green_quantity where green); Rule.formula(Item.discount_percent); transition constraints (items on submit, manager on approve/reject, Paid on ship); early events (submit stamp, approve stamp + discount, ship date); lock constraints on Order and Item |
| Order Payment | Rule.state(payment_status); transition constraint (Submitted before Invoiced) |
| App Integration | Rule.after_flush_row_event(send_row_to_kafka, when_condition Shipped) |

Anti-patterns confirmed clear:
- [x] No parent flag where Rule.count on child table is correct (item_count, green_quantity are child aggregates)
- [x] No `as_expression=lambda row: my_func(row)`
- [x] No `session.query()` inside formula or row_event
- [x] EAI: not applicable (publish only)

**Implementation Plan** *(ordered steps written before any file was changed)*:

| Step | What was planned |
|---|---|
| 1 | DDL (table above) + backfill of new derived columns on existing rows + rebuild-from-database |
| 2 | Logic: order_to_cash/place_order/check_credit.py, order_to_cash/order_fulfillment.py, order_to_cash/order_payment.py, order_to_cash/app_integration.py, each with docs/requirements/<name>/requirements.md |
| 3 | customize_models.py: action attributes (PATCH) and one POST method per action; admin.yaml buttons |
| 4 | Start the server, exercise every transition and rejection through the API as sam (manager) and s1 |

---

#### Execution Metrics

| Metric | Value |
|---|---|
| Started | 2026-12-11 14:57 |
| Ended | 2026-12-11 15:02 |
| Active Time | 5 min |
| User Wait | 0 min (questions and turn ends; wall time 5 min) |
| Model | claude-opus-5-5 |
| AI Responses | 33 |
| Output Tokens | 31,985 |
| Input Tokens | 175,173 new + 5,917,734 from cache |
| Strategy Used | Rule.state per state column, transitions as data; action checks as transition constraints and early events gated on the action or the state; discount as an input the amount formula reads |
| CE Files Loaded | .github/copilot-instructions.md (Executable Requirements, System Creation Services), docs/training/logic_patterns.md, docs/training/implement_requirements.md, docs/training/logic_bank_api.md |
| Schema Read First | Yes — models.py read before any logic |
| Sample Data Read | n/a (no message formats) |
| Subagent Used | No — single pass |
| Self-Verification | Yes — server started, 26 API checks, logs/als.log checked |
| Lightweight Checks Used | Yes — API script + logs/als.log |
| Gate Test Run Count | 1 |
| Gate Test Purpose | Final verification |
| Error Correction Loops | None — implementation passed on first run (one test-script fix: Keycloak user `demo` has no password `p`, used `admin`) |
| Long-Run Diagnostics | None |

</details>
