## Ad-Libs Report
**4 items need your review. 9 FYIs — standard patterns, no action needed.**

The five 🔴 decisions in the extraction were asked at build time and answered (null credit limit = no limit; publish on
null → date only; positive quantity and CreatedOn default on every path; /consume_debug open in dev, off in prod;
count_suppliers is a count). They are written into `requirements.md`; the text as received is `requirements_as_given.md`.

---

## Walkthrough

1. **Basic data model** — the legacy schema, unchanged: customer, product, supplier, product_supplier, order, item (dev database built by `build_dev_db.py`), plus `sys_config` (schema_changes.sql).
2. **Derived/predicted schema additions** — no constants (no SysConfig columns); no new FKs; no allocation; no Request Pattern. EAI consume detected → blob table `order_b2b_message`.
3. **Create db** — schema_changes.sql + blob table DDL, rebuild-from-database twice — 8 tables.
4. **Run impl-req** — 11 rules: 1 copy, 1 formula, 3 sum, 1 count, 2 constraints, 3 events (CreatedOn default, shipping publish, B2B bridge); cascade delete in customize_models.py; Keycloak grants for sales.
5. **Test data / testing** — legacy sample data loaded by build_dev_db.py (derived values already consistent); 36 Behave scenarios in 6 Features, all passed, Kafka scenarios live.

<details markdown>
<summary>Full diagnostic detail (DDL change list, rule plan, rejected alternatives, replay log)</summary>

### 🟢 Diagnostic Appendix

#### Pre-Coding Analysis
*(written before any code — both phases completed in order)*

**Phase 1 — Schema Impact Assessment**
Files read: `requirements.md` (all steps), `message_formats/*` (all files), `database/models.py`

| Step | Signal |
|---|---|
| §1 Data | No schema change: legacy tables kept as is (customer.balance, order.amount_total, item.amount, item.unit_price already exist) |
| §2 Item Pricing (R1–R2) | Rule.copy + Rule.formula; columns present |
| §3 Order Total (R3–R5) | Rule.sum; cascade delete (relationship, customize_models.py); parent-exists check |
| §4 Check Credit (R6–R7) | Rule.sum with where + Rule.constraint; columns present |
| §5 Shipping Message (R8) | after_flush_row_event publish (transition), publish mapper; no schema change |
| §6 B2B Order Intake (R9–R12) | EAI consume detected → blob table `order_b2b_message`; Rule.constraint on Item.quantity; early_row_event CreatedOn default |
| §7 Security (R13–R14) | Keycloak (already added); Grant on Customer for role sales |
| §8 Out of scope: count_suppliers | Decision: Rule.count over product_supplier; column present |

DDL change list *(one row per change — covers ALL steps, run once before any coding)*:

| Table | Change | Reason |
|---|---|---|
| order_b2b_message | CREATE TABLE (id, received_at, payload, is_processed, error_text) | §6 — EAI blob table (2-message design) |

**Phase 2 — CE / Pattern Assessment**
Files read: `eai_subscribe.md`, `logic_bank_api.md`, `logic_bank_patterns.md` (outline), `security.md`

| Step | Rule Plan |
|---|---|
| §2 Item Pricing | Rule.copy(Item.unit_price) + Rule.formula(Item.amount) |
| §3 Order Total | Rule.sum(Order.amount_total); Order.ItemList cascade delete |
| §4 Check Credit | Rule.sum(Customer.balance, where date_shipped is None) + Rule.constraint credit_limit_check (null limit = no limit) |
| §5 Shipping Message | Rule.after_flush_row_event shipping_publish, when_condition date_shipped is not None (transition) |
| §6 B2B Order Intake | 2-message EAI — 9 artifacts; Rule.constraint quantity_positive; Rule.early_row_event created_on_default |
| §7 Security | DefaultRolePermission + 2 OR'd Grants for sales |
| count_suppliers | Rule.count(Product.count_suppliers) |

Anti-patterns confirmed clear:
- [x] No parent flag where Rule.count on child table is correct
- [x] No `as_expression=lambda row: my_func(row)` — using `calling=my_func`
- [x] No `session.query()` inside formula or row_event (lookups only in the B2B mapper)
- [x] EAI: 2-message design confirmed

**Implementation Plan** *(ordered steps written before any file was changed)*:

| Step | What was planned |
|---|---|
| 1 | DDL + rebuild-from-database — order_b2b_message |
| 2 | Logic files under logic/logic_discovery/order_entry/ |
| 3 | B2B mapper, subscribe handlers, bridge, debug endpoint, POST /OrderB2B, reset script, publisher |
| 4 | Shipping publish mapper + /kafka_log |
| 5 | Security declarations; cascade delete in customize_models.py |

**EAI artifact completeness check** (eai_subscribe.md): 1 blob table `database/models.py` (OrderB2bMessage) ✅; 2 handlers
`integration/kafka/kafka_subscribe_discovery/order_b2b.py` ✅; 3 bridge `logic/logic_discovery/order_entry/b2b_order_intake.py` ✅;
4 mapper `integration/OrderB2BMapper.py` ✅; 5 sample `docs/requirements/order_entry/message_formats/order_b2b.json` ✅;
6 debug + reset `api/api_discovery/order_b2b_kafka_consume_debug.py` (curl docstring, real path and port) ✅;
7 admin entry `ui/admin/admin.yaml` (OrderB2bMessage) ✅; 8 reset script `integration/kafka/order_b2b_reset.sh` ✅;
9 test publisher `test/send_order_b2b.py` ✅.

**Before-you're-done scan:** logic files and their per-use-case requirements.md:
`order_entry/place_order/item_pricing.py` → `docs/requirements/item_pricing/requirements.md`;
`order_entry/place_order/order_total.py` → `docs/requirements/order_total/requirements.md`;
`order_entry/check_credit.py` → `docs/requirements/check_credit/requirements.md`;
`order_entry/ship_order/shipping_message.py` → `docs/requirements/shipping_message/requirements.md`;
`order_entry/b2b_order_intake.py` → `docs/requirements/b2b_order_intake/requirements.md`. Subtype scan: no subtypes.
No `sys_config_id` FK on a domain table (none needed: no constants).

**STEP 8 behavioral verification** (separate pass, against the running server, before the tests): every clause probed
with live requests: B2B 201 / 422 / 400 / 401, credit rejection message, shipping publish once on null → date and not on
re-date, missing customer / product, zero quantity, CreatedOn default, cascade delete, sales grant (s1 sees Alice, Bob,
Charlie, Silent; not Diana). One gap found and fixed: see Error Correction Loops. No absence-of-event clauses.

---

#### Execution Metrics

| Metric | Value |
|---|---|
| Started | 2026-12-01 17:41 |
| Ended | 2026-12-01 17:50 |
| Active Time | 9 min |
| User Wait | 0 min (questions and turn ends; wall time 9 min) |
| Phase Times | the decisions were asked before STEP 1 (create script started 17:38); assessment 17:41–17:42, DDL + rebuild 17:42, logic and integration 17:42–17:45, verification 17:45–17:47 |
| Model | claude-opus-5-5 |
| AI Responses | 53 |
| Output Tokens | 61,002 |
| Input Tokens | 178,810 new + 13,704,083 from cache |
| Strategy Used | Legacy schema kept; listeners replaced by 11 rules; EAI 2-message consume reused by REST, Kafka and debug paths through one mapper; publish mapper by example |
| CE Files Loaded | implement_requirements.md, logic_bank_api.md, eai_subscribe.md, security.md, logic_bank_patterns.md (outline), testing.md (parts) |
| Schema Read First | Yes — models.py read before any logic or mapper |
| Sample Data Read | Yes — message_formats/* read before mapper |
| Subagent Used | No — single pass |
| Self-Verification | Yes — server started, every path probed with curl, live Kafka round trip, logs checked |
| Lightweight Checks Used | Yes — curl + sqlite3 reads + logs |
| Gate Test Run Count | 1 (a first attempt did not start: step-pattern anchors, below) |
| Gate Test Purpose | Final verification |
| Error Correction Loops | 3 |
| Long-Run Diagnostics | None |

**Error Correction Loops**:

```
Loop 1:
  Symptom:   R5 constraints (customer / product must exist) never fired
  Diagnosis: live probe: LogicBank's built-in parent check rejects first ("Missing Parent: customer")
  Fix:       removed the two redundant constraints; R5 is LogicBank's built-in check
  Time:      ~1 min
  Root cause type: CE gap (the built-in parent check is not in logic_bank_api.md)

Loop 2:
  Symptom:   a text replace in order_shipping.py also hit row_to_dict
  Diagnosis: diff on save
  Fix:       restored row_to_dict
  Time:      <1 min
  Root cause type: model error (edit too broad)

Loop 3:
  Symptom:   behave would not load the steps: "Regular expression should not use begin/end-markers"
  Diagnosis: behave's re matcher anchors patterns itself
  Fix:       removed the $ anchors
  Time:      <1 min
  Root cause type: model error
```

---

### 🔴 Review Required
| Location | Issue | Action |
|---|---|---|
| `logic/logic_discovery/order_entry/place_order/order_total.py:26` | R5 message differs: LogicBank answers `Missing Parent: customer` (and `product`), not the legacy `customer <id> not found` / `product <id> not found` | Confirm the message text is not part of any client contract |
| `logic/logic_discovery/order_entry/check_credit.py:22` | R7 message shows Decimal values (`balance 5075.0000000000 exceeds credit limit 1000.0000000000`); the legacy printed floats | Format the numbers in the message if clients read it |
| `security/declare_security.py` | R14 role source: the sales role comes from the token only (Keycloak user `s1`). The legacy's `SALES_USERS` fallback (default `u1`) is not reproduced: this realm has a sales user, and `u1` (role tenant) now sees all customers. R13: every role, as in the legacy, has full CRUD on every table | Confirm, or give `u1` the sales role in the realm (cutover.md already suggests real roles) |
| `api/api_discovery/order_b2b_service.py:50` | R9 POST path kept as the legacy `POST /OrderB2B` with the plain JSON body (a Flask route, token checked in the handler), not the framework's JSON:API `POST /api/OrderB2B/OrderB2B`; rule rejections answer 400 with `{"error": ...}` | Confirm partners keep the legacy contract |

---

### 🟡 FYI
- `logic/logic_discovery/order_entry/ship_order/shipping_message.py:30` — R8 publishes from an after-flush event (inside the transaction, after all rules and constraints passed), not after commit: a rejected transaction never flushes, so it publishes nothing.
- `integration/kafka/kafka_publish_discovery/order_shipping.py:51` — `GET /kafka_log` lists every message published since server start, each with its mode (live or simulated); the legacy listed simulated ones only. In memory, like the legacy.
- `integration/OrderB2BMapper.py:30` — customers and products found by name, first match by id (legacy behavior; names are not unique).
- `integration/kafka/kafka_subscribe_discovery/order_b2b.py` — R11: 2-message design; a rejected message is logged `message on order_b2b rejected: <error>` and kept on its blob with `error_text` (the legacy only logged it). Consumer group `demo_eai_modernized-group1` (config/default.env), not the legacy `demo_eai_native`: stop the legacy consumer at cutover (cutover.md).
- `config/default.env:48-49` — `KAFKA_SERVER` and `KAFKA_CONSUMER_GROUP` left set by "verify message subscriptions" (a broker was running).
- `api/api_discovery/order_b2b_kafka_consume_debug.py` — R12: the framework's debug endpoint (also a live mode and a reset); it reads `?file=` without restricting it to the project directory as the legacy did. Development only (decision).
- `api/api_discovery/order_b2b_service.py` — R13: `/health` added (open); `/kafka_log` and `/consume_debug/*` open, everything else needs a token.
- `database/customize_models.py` — R4: `Order.ItemList` cascade `all, delete-orphan`.
- `logic/logic_discovery/order_entry/place_order/item_pricing.py:29` — R2 amount computed as Decimal (`D(quantity) * D(unit_price)`), no rounding, as specified.

</details>
