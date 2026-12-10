## Ad-Libs Report
**8 items need your review. 6 FYIs — standard patterns, no action needed.**

### 🔴 Review Required

| # | Item | What was done | Action |
|---|---|---|---|
| 1 | **Conflict: Check Credit 4 vs Approve Discount** | Asked at build time. Resolved by the user: Item gets `discount_percent`; amount = quantity * unit_price less the discount percent. Approve sets `Order.green_discount_percent` (from SysConfig), and `Item.discount_percent` is a formula: the Order's green discount on green Items, else 0. requirements.md updated. | Confirm the derived (not user-entered) discount percent: it keeps a user from setting a discount on an Item directly. |
| 2 | **Cancelled Orders in the balance** | Asked at build time. Resolved by the user: balance excludes Cancelled Orders. requirements.md clause 2 updated. | None. |
| 3 | **"green Products"** is not defined by the data | Added `Product.green` TEXT yes/no; set 'yes' only for the Product named "Green". `Item.green` is copied from it. | Say which products are green. |
| 4 | **Buttons are an `action` column** | Each button is `PATCH Order {action: "<button>"}`; an early event moves the state and clears `action`. An action that does not apply is rejected (`Order.action_allowed`). The Admin App has no buttons yet: `action` is a text field. | Decide whether to add buttons to the Admin App (or a React app). |
| 5 | **Direct state changes** | A client may also set `fulfillment_status` / `payment_status` directly: the same checks apply (allowed moves, submit route, manager, paid). A direct Discount Review → Submitted is a Reject (no discount). | Confirm, or make the states read-only except by action. |
| 6 | **"Once Submitted" lock includes Discount Review** | An Order is locked as soon as it leaves Started (Discount Review, Submitted, Shipped, Cancelled): notes, customer, items, quantities. Unlocking an Order (back to Started) is not possible. | Confirm Discount Review is locked. |
| 7 | **Cancel after Invoice / Pay** | Cancel is allowed from Submitted whatever the payment state, as stated. A Paid, Cancelled Order has no refund state. | Say if Cancel should require Unpaid, or add a refund. |
| 8 | **No-user approval** | A manager check with no signed-in user (seed script, message, security off) fails: the discount cannot be approved or rejected. `approved_by` is the Keycloak user name. | Confirm. |

### 🟡 FYI

| # | Item |
|---|---|
| 1 | Process directory `logic/logic_discovery/order_to_cash/`: `place_order/check_credit.py`, `order_fulfillment.py`, `order_payment.py`, `app_integration.py`. |
| 2 | The 10 units and 10% are SysConfig columns (`discount_review_quantity`, `green_discount_percent`), read with `SysConfig.current()`; no `sys_config_id` FK. basic_demo had no sys_config table; it was created. |
| 3 | Existing Orders: shipped ones set to Shipped / Paid, the others Started / Unpaid; `item_count`, `green_quantity`, `Item.green` backfilled by SQL (schema_changes.sql). |
| 4 | **LogicBank bug (1.34.11):** a TEXT column's database default is applied with its quotes (`'Started'` becomes the 5-character text with quotes; `logic_row.py` line 1050 assumes string defaults are unquoted). Worked around: the insert events set Started / Unpaid unconditionally. `Product.green` and `SysConfig.name` defaults are still affected on API inserts (a new Product gets green = `'no'` with quotes, which reads as not green). |
| 5 | "less than the credit limit" is `<=` (boundary convention). |
| 6 | Kafka publish uses `when_condition` (once, on entering Shipped); verified on the live broker (topic order_shipping). |

---

## Walkthrough

1. **Basic data model** — basic_demo: Customer, Order, Item, Product, Supplier, ProductSupplier.
2. **Derived/predicted schema additions** — Order: fulfillment_status, payment_status, action, submitted_on, approved_by, approved_on, green_discount_percent, item_count, green_quantity; Item: green, discount_percent; Product: green; new sys_config (discount_review_quantity, green_discount_percent). No Allocate, no Request Pattern.
3. **Create db** — DDL in [schema_changes.sql](schema_changes.sql) + rebuild-from-database (7 tables).
4. **Run impl-req** — 30 rules: sum ×4, count, formula ×2, copy ×2, constraint ×13 (6 with calling=, 3 transition), early events ×6, after-flush Kafka event.
5. **Test data / testing** — no new seed data. Verified through the API with Keycloak users s1 (sales) and sam (manager): 30 checks (each move, each rejection, discount, balance, lock, Kafka). Behave tests not created (say "create tests").

<details markdown>
<summary>Full diagnostic detail (DDL change list, rule plan, rejected alternatives, replay log)</summary>

### 🟢 Diagnostic Appendix

#### Pre-Coding Analysis

**Phase 1 — Schema Impact Assessment**
Files read: `samples/prompts/basic_demo_states.prompt`, `database/models.py` (and the sqlite schema)

| Step | Signal |
|---|---|
| Check Credit | Rule.sum ×2, formula, copy, constraint; discount conflict (asked) |
| Order Fulfillment | two state columns; action column; Rule.count (item_count), Rule.sum (green_quantity); SysConfig constants; role check |
| Order Payment | payment state column |
| App Integration | after-flush Kafka event |

DDL change list: see [schema_changes.sql](schema_changes.sql) (one statement per change, with its reason).

**Phase 2 — CE / Pattern Assessment**
Files read: `logic_bank_api.md` ("Work in Progress, then Actions"), `implement_requirements.md`, `security.md` (roles inside rules)

| Step | Rule Plan |
|---|---|
| Check Credit | sum, sum, formula (with discount), copy, constraint |
| Fulfillment | early events: set_started, apply_fulfillment_action, record_submitted, set_date_shipped; constraints: action_allowed, fulfillment_move_allowed, submit_route, submit_needs_item (transition), discount_decision_by_manager, ship_requires_paid (transition), order_locked, item_locked; copy Item.green; formula Item.discount_percent |
| Payment | early events: set_unpaid, apply_payment_action; constraints: payment_move_allowed, invoice_requires_submitted (transition) |
| App Integration | after_flush_row_event shipping_publish |

Anti-patterns confirmed clear:
- [x] No parent flag where Rule.count on child table is correct (item_count, green_quantity are child aggregates)
- [x] No `as_expression=lambda row: my_func(row)`
- [x] No `session.query()` inside formula or row_event (SysConfig.current only)
- [x] Lock on the child is gated on the child's own change (not re-rejected when the Order's state changes)

**Rejected alternatives:** a status set directly by the button (Submit's target depends on green units, and Approve vs Reject both go Discount Review → Submitted, so the button must be recorded: the `action` column); an Item lock that reads the parent state as a level constraint (would reject the submitting transaction).

**Error correction loop:** (1) new Orders rejected by payment_move_allowed: LogicBank applied the quoted default (FYI 4); fixed in the insert events. (2) Approve failed binding `approved_by`: Keycloak users carry the name in `.name`, not `.id`; fixed in `_current_user_name`.

---

#### Execution Metrics

| Metric | Value |
|---|---|
| Started | 2026-12-09 11:39 |
| Ended | 2026-12-09 11:46 (logic verified; docs after) |
| Active Time | 7 min |
| User Wait | 1 min (questions and turn ends; wall time 8 min) |
| Model | claude-opus-5-5 |
| AI Responses | 46 |
| Output Tokens | 42,730 |
| Input Tokens | 195,692 new + 7,467,662 from cache |
| Strategy Used | State columns + action column; transitions validated by constraints, side effects by early events |
| CE Files Loaded | .github/copilot-instructions.md (sections), docs/training/logic_bank_api.md, implement_requirements.md (sections), security.md (sections) |
| Schema Read First | Yes |
| Sample Data Read | n/a (no message formats) |
| Subagent Used | No — single pass |
| Self-Verification | Yes — server started, 30 API checks, logic log and Kafka topic read |

</details>
