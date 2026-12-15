## Ad-Libs Report
**7 items need your review. 9 FYIs — standard patterns, no action needed.**

Built by Claude Code (claude-opus-5-5), from `samples/prompts/basic_demo_states.prompt` (copied verbatim to
[project_creation_prompt.md](project_creation_prompt.md)).

---

## Walkthrough

1. **Basic data model** — existing basic_demo database: Customer, Order, Item, Product (plus Supplier, ProductSupplier, unused here).
2. **Derived/predicted schema additions** — constants → `sys_config` (discount_review_quantity 10, green_discount_percent 10); two state columns, each with a `sys_<col>_state` / `sys_<col>_transition` table (States pattern); `Product.green`; derived columns on Order and Item; no Allocate, no Request Pattern.
3. **Create db** — `database/ddl/states_schema_changes.sql` (Order recreated for the state foreign keys) + `rebuild-from-database`: 11 tables.
4. **Run impl-req** — 26 rules: 2 `Rule.state`, 3 sum, 1 count, 2 copy, 7 formula (5 set on an action), 10 constraints, 1 Kafka publish event; Keycloak security (manager role); 7 action buttons (API methods + Admin App).
5. **Test data / testing** — existing rows migrated by the DDL (shipped orders → Shipped/Paid, others → Started/Unpaid). Verified with 25 API checks (all passed; database restored afterwards). Behave tests not created (say "create tests").

<details markdown>
<summary>Full diagnostic detail (DDL change list, rule plan, rejected alternatives, replay log)</summary>

### 🟢 Diagnostic Appendix

#### Pre-Coding Analysis
*(written before any code — both phases completed in order)*

**Phase 1 — Schema Impact Assessment**
Files read: the prompt (all requirements), `database/models.py` / live schema. No message_formats.

| Step | Signal |
|---|---|
| Check Credit | Rule.sum (existing columns); balance where-clause needs `fulfillment_status` |
| Order Fulfillment | States → Rule.state; Rule.count (item_count), Rule.sum (green_quantity); constants → sys_config; columns set by actions |
| Order Payment | States → Rule.state (second state column) |
| Notify Shipping | Kafka publish (after_flush_row_event), no schema change |

DDL change list:

| Table | Change | Reason |
|---|---|---|
| sys_config | CREATE TABLE (+1 row) | Constants: discount_review_quantity, green_discount_percent |
| sys_fulfillment_state / sys_fulfillment_transition | CREATE TABLE (+5 / 9 rows) | Order Fulfillment — Rule.state |
| sys_payment_state / sys_payment_transition | CREATE TABLE (+3 / 3 rows) | Order Payment — Rule.state |
| product | ADD COLUMN green BOOLEAN | Fulfillment 2 — "green Products" |
| order | ADD fulfillment_status, payment_status (FKs; table recreated) | Rule.state columns |
| order | ADD item_count | Fulfillment 2 — Rule.count |
| order | ADD green_quantity | Fulfillment 2 — Rule.sum |
| order | ADD date_submitted, approved_by, date_approved, discount_percent | Fulfillment 2, 3 — Rule.formula set on the action |
| item | ADD green, discount_percent | Rule.copy / Rule.formula |

Patterns recognized *(only patterns the requirement did NOT name)*:

| Step | Phrase that matched | Pattern → construct | |
|---|---|---|---|
| Order Fulfillment | "transitions through fulfillment states, by actions (buttons on the Order form)" | States → Rule.state + sys_fulfillment_state / sys_fulfillment_transition | 🟡 clear |
| Order Payment | "transitions through payment states, by actions" | States → Rule.state + sys_payment_state / sys_payment_transition | 🟡 clear |
| Fulfillment 7 | "Once Submitted, the Order and its Items cannot be changed, except by these actions" | Lock → one constraint per table (`are_attributes_changed`) | 🟡 clear |
| Fulfillment 2 | "more than 10 units of green Products"; "a 10% discount" | Constants → sys_config columns, read with `SysConfig.current()` | 🟡 clear |
| Fulfillment 2 | "The Order must have at least one Item" | Existence check → Rule.count + constraint gated on Submit | 🟡 clear |
| Check Credit 5 | "copied from the Product unit_price" | Snapshot → Rule.copy | 🟡 clear |
| Notify Shipping | "Publish the Order to Kafka topic 'order_shipping' when it is Shipped" | Integration → after_flush_row_event, when_condition | 🟡 clear |

Why not rules: None — every requirement is implemented with rules (the buttons are API methods that only set the action attribute).

**Phase 2 — CE / Pattern Assessment**
Files read: `logic_bank_api.md`, `logic_patterns.md`, `implement_requirements.md`, `security.md` (no EAI).

| Step | Rule Plan |
|---|---|
| Check Credit | constraint + 2 sum + formula + copy |
| Order Fulfillment | Rule.state (green condition) + sum + copy + count; constraints for Submit, manager, Paid, guards, locks; formulas set on actions |
| Order Payment | Rule.state + constraint (Submitted before Invoice) |
| Notify Shipping | after_flush_row_event, send_row_to_kafka, when_condition |

Anti-patterns confirmed clear:
- [x] No parent flag where Rule.count on child table is correct (green_quantity, item_count are child sums/counts)
- [x] No `as_expression=lambda row: my_func(row)`
- [x] No `session.query()` inside formula or row_event
- [x] EAI: n/a (publish only, whole row)

**Implementation Plan**:

| Step | What was planned |
|---|---|
| 1 | DDL + rebuild-from-database (states, sys_config, Order/Item/Product columns) |
| 2 | `genai-logic add-auth --provider-type=keycloak` (Keycloak already running) |
| 3 | Logic: order_to_cash/place_order/check_credit.py, order_fulfillment.py, order_payment.py, notify_shipping.py |
| 4 | customize_models.py: action attributes + one API method per action; admin.yaml buttons |
| 5 | Start server, verify every clause through the API, restore the database |

---

#### Execution Metrics

| Metric | Value |
|---|---|
| Started | 2026-12-14 20:36 |
| Ended | 2026-12-14 20:40 (ai_usage.py at the hand-off) |
| Active Time | 3 min |
| User Wait | 0 min (questions and turn ends; wall time 3 min) |
| Model | claude-opus-5-5 |
| AI Responses | 23 |
| Output Tokens | 24,193 |
| Input Tokens | 156,397 new + 4,573,085 from cache |
| Strategy Used | States as data (Rule.state + transition tables); action effects as formulas with when_condition; guards and locks as constraints |
| CE Files Loaded | .github/copilot-instructions.md (sections), docs/training/logic_bank_api.md, logic_patterns.md, implement_requirements.md, security.md |
| Schema Read First | Yes |
| Sample Data Read | n/a (no message_formats) |
| Subagent Used | No — single pass |
| Self-Verification | Yes — server started, 25 API checks, logs/als.log checked |
| Lightweight Checks Used | Yes — curl/requests + logs/als.log |
| Gate Test Run Count | 1 |
| Gate Test Purpose | Final verification |
| Error Correction Loops | None — implementation passed on first run |
| Long-Run Diagnostics | None |

---

### 🔴 Review Required
| Location | Issue | Action |
|---|---|---|
| `logic/logic_discovery/order_to_cash/place_order/check_credit.py:40` | **Conflict:** Check Credit 4 says Item amount = quantity * unit_price; Approve Discount says green Items get 10% off. Resolved by extending clause 4: amount = quantity * unit_price, less the Item's `discount_percent` (0 unless a discount is approved). Non-discounted Items behave exactly as clause 4 states. | Confirm, and if so reword Check Credit 4 ("... less the Item's discount percent") |
| `database/ddl/states_schema_changes.sql` (product.green) | "green Products" is undefined: added `Product.green` and marked only the Product named "Green" | Set `green` for the right Products |
| `logic/logic_discovery/order_to_cash/place_order/check_credit.py:37` | "unshipped" read as `date_shipped is None` (Ship sets it) | Confirm |
| `logic/logic_discovery/order_to_cash/order_fulfillment.py:72-75` | Lock applies in every state after Started (Discount Review, Submitted, Shipped, Cancelled), not only Submitted; locked columns: Order notes, customer_id, CreatedOn, Items (add/delete/quantity/product) | Confirm the states and columns |
| `logic/logic_discovery/order_to_cash/order_fulfillment.py:52-53` | Manager check uses the Keycloak realm role `manager` (users sam, u2); a request with no user (script, Kafka) is rejected; `sa`/admin are not managers | Confirm |
| `logic/logic_discovery/order_to_cash/order_payment.py:28` | "It must be Submitted (fulfillment) first" read as fulfillment_status == 'Submitted' now (Shipped orders are already Paid, Discount Review is not yet Submitted) | Confirm |
| `logic/logic_discovery/order_to_cash/order_fulfillment.py:49,55-56` | Not added (spec does not state them): guards on direct PATCH of date_submitted, approved_by, date_approved (only discount_percent and date_shipped, which carry money/policy, are guarded); `quantity > 0` on Item | Say if you want them |

---

### 🟡 FYI
- `database/ddl/states_schema_changes.sql` — existing orders migrated: date_shipped set → Shipped/Paid; otherwise Started/Unpaid.
- `logic/logic_discovery/order_to_cash/place_order/check_credit.py:36` — "less than the credit limit" implemented as `<=` (standing convention).
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:40` — green route: `green_quantity > SysConfig.discount_review_quantity` (10).
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:57` — discount percent from `SysConfig.green_discount_percent` (10).
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:58-62` — guards: discount_percent changes only on Approve; Item discount must follow its Order.
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:68` — guard: date_shipped changes only on Ship.
- `logic/logic_discovery/order_to_cash/notify_shipping.py:17` — publishes once on entering Shipped (when_condition); whole row, no mapper. KAFKA_SERVER is not configured, so the publish is logged as "Kafka not enabled".
- `database/customize_models.py` — `fulfillment_action` / `payment_action` exposed for PATCH, and one POST method per action (submit, approve_discount, reject_discount, ship, cancel, invoice, pay).
- `ui/admin/admin.yaml` — 7 Order action buttons with show_when; transition tables' state columns labeled "from state" / "to state".

</details>
