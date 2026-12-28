## Ad-Libs Report
**9 items need your review. 12 FYIs — standard patterns, no action needed.**

---

## Walkthrough

Built by Claude Code (claude-opus-5-5), from `samples/requirements/basic_demo_process/create_script.md`.

1. **Basic data model** — basic_demo's Customer, Order, Item, Product (unchanged), with SQL security (add-auth).
2. **Derived/predicted schema additions** — sys_config (threshold 1,000, 2 and 2 days, the three team roles); Order states
   (sys_order_state / sys_order_transition, `order_status` FK, `item_count`); two task tables, each with its state and
   transition tables (approval: sales managers, escalated to the sales director; fulfillment: warehouse); sys_outbox. No
   allocate tables, no Request Pattern tables.
3. **Create db** — one DDL pass (order table recreated for its FK), rebuild-from-database: 16 tables.
4. **Run impl-req** — Rule.state (3), sum (2), count, copy (3), formula (20, most set on an action), required, constraints
   (incl. the 11 task guards on each task table, and admin-only controls), row events (5), after-flush publish
   (deferred, id only), and a DeadlineTimer for the escalation.
5. **Test data / testing** — seeded through the API as sam (queues: approval tasks 1-3, task 3 past its deadline;
   warehouse tasks 1-2; Orders 2, 3, 5, 11 Started), saved as database/db_seeded.sqlite. 61 Behave scenarios, all passing;
   walkthrough checked against the server.

<details markdown>
<summary>Full diagnostic detail (DDL change list, rule plan, rejected alternatives, replay log)</summary>


### 🟢 Diagnostic Appendix

#### Pre-Coding Analysis
*(written before any code — both phases completed in order)*

**Phase 1 — Schema Impact Assessment**
Files read: `docs/requirements/basic_demo_process/requirements_as_given.md` (all steps), no `message_formats/`, `database/models.py`

| Step | Signal |
|---|---|
| Check Credit | Rule.sum (balance, amount_total), formula, copy, constraint; columns exist. balance `where` needs the Order state (not Cancelled) |
| Order Approval | Task pattern (sales manager queue, respond within 2 days) → `sys_task_order_approval` + Rule.state; Deadline pattern → `respond_by` + DeadlineTimer; constants → sys_config |
| Order Fulfillment | States pattern (Started, Submit, Ship, Cancel) → `order_status` + Rule.state; "at least one Item" → `Order.item_count` (Rule.count); warehouse team queue → Task pattern `sys_task_order_fulfillment` |
| App Integration | Kafka publish, deferred → `sys_outbox` table |
| Users | auth db: users joe, ann, pat, wes, kim; roles sales_manager, sales_director, warehouse; sam → sales |
| Sample data | Orders in each queue, one approval past its Respond By (seeded through the rules) |

DDL change list *(one row per change — covers ALL steps, run once before any coding)*:

| Table | Change | Reason |
|---|---|---|
| sys_config | CREATE TABLE (id, approval_threshold 1000, approval_respond_days 2, escalation_respond_days 2, approver_role 'sales_manager', escalation_role 'sales_director', fulfillment_role 'warehouse') + 1 row | Order Approval, Order Fulfillment — constants |
| sys_order_state, sys_order_transition | CREATE TABLE + rows (Started, Awaiting Approval, Ready to Ship, Shipped, Cancelled) | Order Fulfillment / Approval — States |
| order | RECREATE: add `order_status` FK → sys_order_state (default Started), `item_count` INTEGER; backfill (shipped → Shipped, else Started) | States; at least one Item |
| sys_approval_task_state, sys_approval_task_transition | CREATE TABLE + rows (Queued, Claimed, Approved, Rejected, Withdrawn) | Order Approval — Task |
| sys_task_order_approval | CREATE TABLE (order_id FK NOT NULL, task_status FK, assigned_role, claimed_by, claimed_on, respond_by, escalated_on, created_by, created_on, reason, created_amount_total, decided_by, decided_on, decided_amount_total, decision_comment) | Order Approval — Task |
| sys_fulfillment_task_state, sys_fulfillment_task_transition | CREATE TABLE + rows (Queued, Claimed, Shipped, Withdrawn) | Order Fulfillment — warehouse queue |
| sys_task_order_fulfillment | CREATE TABLE (as above, no deadline/escalation) | Order Fulfillment — Task |
| sys_outbox | CREATE TABLE (integration/kafka/outbox.py DDL) | App Integration — deferred send |

Patterns recognized *(from `logic_patterns.md`; only patterns the requirement did NOT name)*:

| Step | Phrase that matched | Pattern → construct | |
|---|---|---|---|
| Order Fulfillment | "A new Order is Started. Submit sends it on ... Ship ... cancelled" | States → Rule.state on `Order.order_status`, sys_order_state / sys_order_transition | 🟡 clear |
| Order Approval | "goes to the sales managers for approval" | Task → `sys_task_order_approval`, Rule.state on `task_status`, claim / release / approve / reject | 🟡 clear |
| Order Fulfillment | "goes to the warehouse team" | Task → `sys_task_order_fulfillment` (claim / release / ship) | 🔴 judgment call: a team queue, not a plain Ship button on the Order |
| Order Approval | "to respond within 2 days ... If it is not decided in time, it is escalated" | Deadline → `respond_by` + DeadlineTimer `approval_escalation` | 🟡 clear |
| Order Approval | "over 1,000", "2 days", "2 more days", "sales managers", "sales director" | SysConfig constants | 🟡 clear |
| Order Fulfillment | "it must have at least one Item" | Rule.count + constraint (collect=True) | 🟡 clear |
| App Integration | "send the Order's id to the Kafka topic" | Kafka publish, deferred (sys_outbox), key-only payload | 🟡 clear |

Why not rules *(one row per requirement built with no Rule.*: only services, functions or events)*:

None. Every requirement has rules; the timer (`timers/order_to_cash/approval_escalation.py:13`) only requests the
escalate action, which rules carry out. The sample data is a script (`database/test_data/seed_order_to_cash.py`), not logic.

**Phase 2 — CE / Pattern Assessment**
Files read: `logic_bank_api.md`, `logic_patterns.md`, `tasks_and_timers.md`, `security.md` (sections), `timers/readme.md`

| Step | Rule Plan |
|---|---|
| Check Credit | Rule.sum balance (where unshipped and not Cancelled), Rule.sum amount_total, Rule.formula amount, Rule.copy unit_price + `unit_price_from_product` guard, constraint credit_limit_check |
| Order Fulfillment | Rule.state(order_status, order_action, conditions needs_approval); Rule.count item_count + constraint; date_shipped formula on ship; event on Ready to Ship inserts fulfillment task; event on cancel withdraws open tasks; lock (guard 8) |
| Order Approval | event on Awaiting Approval inserts approval task; Rule.state(task_status, task_action); formulas set on insert / claim / escalate / decide; Rule.required decision_comment on reject; event requests Order approve / reject; guards 1-7, 9, 10 |
| Order Fulfillment (task) | Rule.state(task_status, task_action); claim / release / ship; event requests Order ship; guards 1-4, 6, 7, 10 |
| Controls | guard 11 `by_admin()` on sys_config, the six state / transition tables, Customer.credit_limit |
| App Integration | Rule.after_flush_row_event when date_shipped is set → publish_kafka_message (key only), deferred |

Anti-patterns confirmed clear:
- [x] No parent flag where Rule.count on child table is correct
- [x] No `as_expression=lambda row: my_func(row)` — using `calling=my_func`
- [x] No `session.query()` inside formula or row_event
- [x] EAI: no consume in this build

**Implementation Plan** *(ordered steps written before any file was changed)*:

| Step | What was planned |
|---|---|
| 1 | DDL (above) + rebuild-from-database |
| 2 | auth db users and roles; security grants |
| 3 | customize_models.py: action attributes and methods (Order, both tasks) |
| 4 | logic files: check_credit, order_fulfillment, order_approval, app_integration; system/controls_by_admin |
| 5 | timer `timers/order_to_cash/approval_escalation.py` |
| 6 | admin.yaml buttons; seed (through the API, as the users); one approval back-dated |


---

#### Execution Metrics

| Metric | Value |
|---|---|
| Started | 2026-12-27 22:20 |
| Ended | 2026-12-27 22:42 |
| Active Time | 21 min |
| User Wait | 1 min (questions and turn ends; wall time 22 min) |
| Phase Times | not recorded per phase |
| Model | claude-opus-5-5 |
| AI Responses | 83 |
| Output Tokens | 104,890 |
| Input Tokens | 1,143,338 new + 23,234,786 from cache |
| Strategy Used | States and Task patterns: Rule.state on the Order and each task; decisions on a task request the Order's own action; DeadlineTimer for the escalation; 11 guards per task table |
| CE Files Loaded | project CE, logic_bank_api.md, implement_requirements.md, logic_patterns.md, tasks_and_timers.md, security.md (sections), testing.md (workflow, running), timers/readme.md (part) |
| Schema Read First | Yes — models.py read before any logic |
| Sample Data Read | n/a (no message_formats) |
| Subagent Used | No — single pass |
| Self-Verification | Yes — server started, every path and guard tried through the API, timer debug service, logs/als.log |
| Lightweight Checks Used | Yes — curl/requests + logs |
| Gate Test Run Count | 3 (1 first run, 2 re-runs after logic edits: a reason's number format, class names written out) |
| Gate Test Purpose | Final verification |
| Error Correction Loops | 2 |
| Long-Run Diagnostics | None |

**Error Correction Loops**:

```
Loop 1:
  Symptom:   the approval task's reason read "Order 9 for 1200.0000000000 is over the approval threshold"
  Diagnosis: walkthrough check through the API
  Fix:       format the amount (order_approval.py:24)
  Time:      ~1 min
  Root cause type: model (formatting)

Loop 2:
  Symptom:   the traceability report saw 19 of 69 rules in the logic logs
  Diagnosis: the rules used local aliases (Task = models.SysTaskOrderApproval), which the report cannot map to a table
  Fix:       class names written out in order_approval.py and order_fulfillment.py
  Time:      ~2 min
  Root cause type: CE gap (no guidance against aliasing model classes in a logic file)
```

---

### 🔴 Review Required
| Location | Issue | Action |
|---|---|---|
| `logic/logic_discovery/order_to_cash/order_fulfillment.py:59` | Guard 8, locked after Submit (not in the requirements): once submitted, the Order's customer, Items and total cannot change, by anyone (a swap for other goods at the same total is refused too: `items_locked_after_submit`) | Confirm; if a change after approval should go back for approval, say so |
| `logic/logic_discovery/order_to_cash/order_approval.py:71` | Guard 9, you cannot approve your own request (not in the requirements): a sales manager who places or submits an Order over 1,000 cannot claim its approval (`Order.created_by` records who placed it) | Confirm; companies differ (eg managers may approve their own under a limit) |
| `logic/logic_discovery/order_to_cash/order_fulfillment.py:20` | "goes to the warehouse team" built as a warehouse queue: a fulfillment task (claim, release, ship), not a Ship button on the Order | Confirm the warehouse works from a queue |
| `logic/logic_discovery/order_to_cash/order_approval.py:50` | "with 2 more days" read as 2 days from the escalation (the timer runs hourly, so up to an hour after the first deadline) | Confirm, or say "2 days after the first deadline" |
| `timers/order_to_cash/approval_escalation.py:14` | Escalation happens once: an approval the director does not decide in time stays with the director (no further escalation, no reminder) | Say what should happen then, if anything |
| `logic/logic_discovery/order_to_cash/order_approval.py:65` | "Reject requires a reason": the reason is the task's Decision Comment, written before pressing Reject | Confirm |
| `database/authentication_db.sqlite` | sam's roles were dev and manager (basic_demo's users); now sales only, as the requirements list him. Users joe, ann, pat, wes, kim added with roles sales_manager, sales_director, warehouse (password p) | Confirm |
| `security/declare_security.py` | Who may place, submit or cancel an Order is not restricted to sales: any role with insert/update can (managers can place Orders, which guard 9 relies on; the warehouse can cancel) | Say if placing or cancelling should be sales only |
| `logic/logic_discovery/order_to_cash/place_order/check_credit.py:25` | Not added: domain-floor constraints (Item quantity > 0, unit_price > 0): the spec does not state them | Say so if you want them |

---

### 🟡 FYI
- `logic/logic_discovery/order_to_cash/place_order/check_credit.py:25` — "does not exceed" is `balance <= credit_limit`
- `logic/logic_discovery/order_to_cash/place_order/check_credit.py:30` — `unit_price_from_product`: the copied price cannot be changed directly (a changed Product re-copies it)
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:52` — "over 1,000" is `amount_total > sys_config.approval_threshold` (1,000 exactly goes straight to the warehouse); the threshold, the days and the roles are sys_config columns
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:69` — `date_shipped_by_ship`: date_shipped is set only by Ship (today)
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:72` — cancelling an Order withdraws its open approval and warehouse tasks
- `logic/logic_discovery/order_to_cash/order_approval.py:76` and `order_fulfillment.py:96` — Guard 10, the task's record is kept (who asked, for what; who decided; the comment only by the holder): not in the requirements
- `logic/logic_discovery/system/controls_by_admin.py:11` — Guard 11, only an admin (role sa) changes sys_config, the state and transition tables, and a Customer's credit limit: not in the requirements
- `logic/logic_discovery/order_to_cash/app_integration.py:19` — the publish is on the transition (when_condition), deferred through sys_outbox; the message is `{"id": <order id>}` (`integration/kafka/kafka_publish_discovery/order_shipped.py`). No broker is configured, so messages wait with status Not Configured
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:59` — the existing Orders were backfilled: shipped ones to Shipped, the others Started (item_count from their Items); balances were already consistent
- `database/test_data/seed_order_to_cash.py` — the sample data was seeded through the API as sam; the past-deadline approval (task 3, Order 8) was back-dated with one SQL UPDATE (respond_by), since no API path may change them. The timer escalates it when the server starts
- `ui/admin/admin.yaml` — buttons for Submit, Cancel, Claim, Release, Approve, Reject, Ship; transition tables' columns labeled "from state" / "to state"
- `docs/requirements/Requirements Traceability Report.md` — the full requirements file (`docs/requirements/basic_demo_process/requirements_as_given.md`) is listed as a 5th requirement, "Basic Demo Process", with no implementation: the report does not split its bold headings into requirements. The four requirements are traced through their excerpts (`docs/requirements/<name>/requirements.md`). The Users and Sample data lines are implemented in the auth database and the seed script

</details>
