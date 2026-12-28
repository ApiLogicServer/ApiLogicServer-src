## Ad-Libs Report
**8 items need your review. 17 FYIs — standard patterns, no action needed.**

Built by Claude Code (claude-opus-5-5), from `samples/requirements/basic_demo_process/create_script.txt`;
requirements: [basic_demo_process/requirements_as_given.md](basic_demo_process/requirements_as_given.md) (verbatim; the per-requirement excerpts are in order_to_cash/).

---

## Walkthrough

1. **Basic data model** — basic_demo's Customer, Order, Item, Product (unchanged), plus the process tables: an approval
   task and a fulfillment task per Order (the two team queues), and `sys_config` for the policy values.
2. **Derived/predicted schema additions** — constants → `sys_config` (threshold 1,000; 2 days; 2 more days; the three
   team roles); `Order.order_status` (a state, foreign key to its state table) and `Order.item_count`; three state
   tables + transition tables (Order, approval task, fulfillment task); no Allocate, no Request Pattern.
3. **Create db** — DDL (`database/ddl_order_to_cash.sql`) + rebuild-from-database: 15 tables (6 + 9 new).
4. **Run impl-req** — 3 `Rule.state`, 2 sums, 1 count, 1 copy (+1 snapshot copy), 18 formulas (13 set on an action),
   1 `Rule.required`, 17 constraints, 5 row events, 1 `DeadlineTimer`. Added 12/26/2026: 1 after-flush event (App Integration).
5. **Test data / testing** — seed by `database/test_data/seed_order_to_cash.py` through the API as each user (Orders in
   every queue, one approval past its deadline); every path checked by API calls before tests were created.

<details markdown>
<summary>Full diagnostic detail (DDL change list, rule plan, rejected alternatives, replay log)</summary>

### 🟢 Diagnostic Appendix

#### Pre-Coding Analysis
*(written before any code — both phases completed in order)*

**Phase 1 — Schema Impact Assessment**
Files read: `requirements.md` (all steps), `message_formats/*` (none), `database/models.py`

| Step | Signal |
|---|---|
| Check Credit | Rule.sum (balance where unshipped and not Cancelled: needs the Order's state), formula, copy, constraint; no new column except the state |
| Order Approval | Task (team queue, claim, decide), Deadline (escalation timer), Constants (1,000, 2 days, 2 more days) |
| Order Fulfillment | States (Started, Submit, Ship, Cancel), Existence check (Rule.count item_count), Task (warehouse team queue) |
| Users / Sample data | rows of the authentication database; seed script |

DDL change list *(one row per change — covers ALL steps, run once before any coding)*:

| Table | Change | Reason |
|---|---|---|
| sys_config | CREATE TABLE (approval_threshold, approval_respond_days, escalation_respond_days, approval_role, escalation_role, fulfillment_role) | Constants — basic_demo.sqlite has no sys_config |
| sys_order_status_state, sys_order_status_transition | CREATE TABLE + rows | Rule.state on Order.order_status |
| order | ADD COLUMN order_status (FK, default Started), item_count | Rule.state; Rule.count (submit needs an Item) |
| sys_order_approval_state, sys_order_approval_transition | CREATE TABLE + rows | Rule.state on the approval task |
| sys_task_order_approval | CREATE TABLE | Task pattern (FK to Order, task_status, holder, respond_by, escalated_on, snapshots, decision) |
| sys_order_fulfillment_state, sys_order_fulfillment_transition | CREATE TABLE + rows | Rule.state on the fulfillment task |
| sys_task_order_fulfillment | CREATE TABLE | Task pattern (warehouse queue) |

Patterns recognized *(from `logic_patterns.md`; only patterns the requirement did NOT name)*:

| Step | Phrase that matched | Pattern → construct | |
|---|---|---|---|
| Order Fulfillment 1 | "A new Order is Started. Submit sends it on" | States → `Rule.state` on `order_status`, `sys_order_status_state` / `_transition` | 🟡 clear |
| Order Fulfillment 1 | "it must have at least one Item" | Existence check → `Rule.count(item_count)` + a constraint on Submit | 🟡 clear |
| Order Approval 1 | "it goes to the sales managers for approval" | Task → `sys_task_order_approval` (claim, then approve or reject) | 🟡 clear |
| Order Approval 1, 3 | "to respond within 2 days"; "If it is not decided in time, it is escalated" | Deadline → `respond_by` + `DeadlineTimer` `approval_escalation` | 🟡 clear |
| Order Approval 1, 3 | "over 1,000"; "2 days"; "2 more days" | Constants → `sys_config` columns | 🟡 clear |
| Order Fulfillment 2 | "goes to the warehouse team" | Task → `sys_task_order_fulfillment` (claim, then ship) | 🔴 judgment call: rejected a plain Ship button on the Order (States only); "goes to the ... team" is a queue |
| App Integration 1 | "send the Order's id to the Kafka topic" | Integration → `Rule.after_flush_row_event` with a `when_condition` | 🟡 clear |
| Order Approval 2 | "Approve lets it ship" | States routing → Submit routes to Awaiting Approval (condition needs_approval) or Ready to Ship | 🟡 clear |

Why not rules *(one row per requirement built with no Rule.*: only services, functions or events)*:

*App Integration* is one event (`app_integration.py`, `_send_order_shipped`): sending a message is an action, not a
derived value. The rule decides when it is sent. Every other requirement has rules. Their events (`order_approval.py:27` `_create_approval_task`, `order_approval.py:37`
`_request_order_decision`, `order_fulfillment.py:26` `_create_fulfillment_task`, `order_fulfillment.py:35`
`_request_order_ship`, `order_fulfillment.py:44` `_withdraw_open_tasks`) only insert a task row or request an action on
another row; what those rows get is decided by their own rules. *Users* is security data (`security/declare_security.py`),
*Sample data* is the seed script.

**Phase 2 — CE / Pattern Assessment**
Files read: `logic_bank_api.md`, `logic_bank_patterns.md` (PATTERN 3c), `tasks_and_timers.md`, `logic_patterns.md`

| Step | Rule Plan |
|---|---|
| Check Credit | Rule.constraint credit_limit_check; Rule.sum balance (where unshipped, not Cancelled); Rule.sum amount_total; Rule.formula amount; Rule.copy unit_price |
| Order Fulfillment | Rule.state order_status (+ needs_approval routing); Rule.count item_count + constraint on submit; row event → fulfillment task; formula date_shipped on Shipped; guards; cancel withdraws open tasks; fulfillment task Rule.state, who/when formulas, claim-by-team / act-by-holder constraints, event requests the Order's ship |
| Order Approval | row event → approval task; task Rule.state; formulas: team, Respond By, escalated_on, who/when, decision snapshot; Rule.copy amount snapshot; Rule.required comment on reject; constraints; event requests the Order's approve/reject; DeadlineTimer requests escalate |

Anti-patterns confirmed clear:
- [x] No parent flag where Rule.count on child table is correct (item_count)
- [x] No `as_expression=lambda row: my_func(row)` — every rule is a one-line lambda; functions only for events
- [x] No `session.query()` inside formula or row_event
- [x] EAI: not present

**Implementation Plan** *(ordered steps written before any file was changed)*:

| Step | What was planned |
|---|---|
| 1 | DDL + rebuild-from-database (sys_config, three state/transition pairs, two task tables, Order columns); backfill order_status and item_count for the 5 existing Orders |
| 2 | `database/customize_models.py` — action attributes (order_action, task_action) and action methods (the buttons) |
| 3 | `logic/logic_discovery/order_to_cash/place_order/check_credit.py`, `order_fulfillment.py`, `order_approval.py`; `timers/order_to_cash/approval_escalation.py` |
| 4 | Users and roles (authentication database, `security/declare_security.py`) |
| 5 | Check every path through the API; seed through the API; `ui/admin/admin.yaml` buttons |

---

#### Execution Metrics

| Metric | Value |
|---|---|
| Started | 2026-12-23 14:54 |
| Ended | 2026-12-23 15:08 |
| Active Time | 14 min |
| User Wait | 0 min (questions and turn ends; wall time 14 min) |
| Phase Times | not recorded per phase |
| Model | claude-opus-5-5 |
| AI Responses | 68 |
| Output Tokens | 86,915 |
| Input Tokens | 160,611 new + 17,697,122 from cache |
| Strategy Used | Rule.state for the Order and each task; Task pattern for both team queues; DeadlineTimer for escalation; decisions on a task request the Order's action |
| CE Files Loaded | .github/copilot-instructions.md (Executable Requirements), implement_requirements.md, logic_bank_api.md, logic_patterns.md, tasks_and_timers.md, timers/readme.md, logic_bank_patterns.md (part) |
| Schema Read First | Yes — models.py and the live schema read before any logic |
| Sample Data Read | n/a (no message formats) |
| Subagent Used | No — single pass |
| Self-Verification | Yes — server started; every path exercised through the API (credit, empty Submit, claim by the wrong team, second claim, act by non-holder, Reject without a reason, PATCH of guarded columns, direct task insert, cancel, escalation through the timer debug service, a second escalation refused) |
| Lightweight Checks Used | Yes — curl/requests + logs/server.log |
| Gate Test Run Count | 3 — the first found the Release bug and a missing delete permission (loops 1, 2); the third re-ran after loop 3 changed the logic source |
| Gate Test Purpose | Diagnostic, then final verification |
| Error Correction Loops | 3 (below) |
| Long-Run Diagnostics | None |

**Error Correction Loops:**

```
Loop 1:
  Symptom:   Release always rejected ("claimed by None: only they can act on it"), on both task tables
  Diagnosis: first test run; the claimed_by formula (set on release) runs before constraints, so the
             holder check read the cleared value
  Fix:       act_by_holder compares logic_row.old_row.claimed_by with the user
  Time:      ~2 min
  Root cause type: model error (formulas run before constraints in Row Logic); the Task pattern's
             "only the holder can approve" row in tasks_and_timers.md does not mention Release

Loop 2:
  Symptom:   sam could not delete an Item ("does not have delete access on entity: Item")
  Diagnosis: first test run
  Fix:       security/declare_security.py: Grant delete on Item to sales
  Time:      ~1 min
  Root cause type: missing read (the new roles were given no delete)

Loop 3:
  Symptom:   Requirements Traceability Report: 3 state machines listed as "honorary" requirements, 35 task rules
             "not seen", "Place Order" and the whole spec as unimplemented requirements
  Diagnosis: read the report's parser: it finds Rule.state only as models.<Class>.<column> (the logic files used
             aliases, `Task = models.SysTaskOrderApproval`); it parses "On Placing Orders, Check Credit", not the
             spec's "**Check Credit**, on placing orders:"; any docs/requirements/**/requirements.md is a requirement
  Fix:       models.<Class> written out (no aliases); spec kept verbatim as requirements_as_given.md; the Check Credit
             excerpt and its logic docstring headed "On Placing Orders, Check Credit" (as basic_demo_states)
  Time:      ~5 min
  Root cause type: CE gap (no CE file says the report needs models.<Class>, or which headings it parses)
```

---

### 🔴 Review Required
| Location | Issue | Action |
|---|---|---|
| `logic/logic_discovery/order_to_cash/order_fulfillment.py:61` | **No lock after Submit.** The spec does not say an Order is frozen once submitted, so none was added. Items can be added after Submit or after approval: an approved Order can grow, and an Order submitted at 1,000 or less can exceed it on its way to the warehouse without approval | Say if you want a lock ("once submitted, its Items cannot change") or re-approval |
| `logic/logic_discovery/order_to_cash/order_approval.py:64` | "with 2 more days": Respond By becomes the escalation time + 2 days (not the old Respond By + 2). The timer runs hourly, so they differ by under an hour | Confirm, or change to the old Respond By + 2 |
| `timers/order_to_cash/approval_escalation.py:10` | The timer checks every hour (`every="1h"`), escalates once only (`escalated_on`), and a user cannot escalate by hand (`order_approval.py:82` `escalate_by_timer`). The spec says none of these. After escalation nothing more happens if the director does not decide either | Confirm the schedule, once-only, and what happens after the director's 2 days |
| `logic/logic_discovery/order_to_cash/order_approval.py:63` | Escalation sends the task back to Queued in the **sales director's** queue (role `sales_director`, a `sys_config` value), and clears the claim; it is not assigned to pat by name. A sales manager can no longer act on it | Confirm the director (role) owns it from then on |
| `logic/logic_discovery/order_to_cash/order_approval.py:78-79`, `order_fulfillment.py:92-93` | Claim, then act: only the team whose queue holds a task can claim it, and only the holder can approve, reject, ship or release it (checked against who held it before the action). The spec says "goes to the team"; claim and holder are the Task pattern's reading | Confirm, or allow any team member to act without claiming |
| `logic/logic_discovery/order_to_cash/order_fulfillment.py:77` | Cancelling an Order withdraws its open tasks (new task state Withdrawn), so a cancelled Order leaves the queues. Anyone who can update the Order may cancel it (no role check); the spec does not say who | Confirm who may cancel |
| `logic/logic_discovery/order_to_cash/order_approval.py:54`, `order_fulfillment.py:73` | Approve, Reject and Ship cannot be done on the Order directly: only on its task (constraints `decided_on_task`, `ship_on_task`). So the existing basic_demo way of shipping (PATCH date_shipped) is rejected (`date_shipped_by_ship`) | Confirm |
| `database/ddl_order_to_cash.sql` | Not added, the spec does not state them: quantity > 0 on an Item; a check that the approver is not the person who placed the Order | Say if you want them |

---

### 🟡 FYI
- `logic/logic_discovery/order_to_cash/place_order/check_credit.py:28` — a balance equal to the credit limit is allowed (`<=`). The requirement first said "less than the credit limit"; it was reworded to "does not exceed" on 12/26/2026 to match
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:61` — "over 1,000" is strict (`amount_total > approval_threshold`), the threshold a `sys_config` value
- `logic/logic_discovery/order_to_cash/order_fulfillment.py:72` — date_shipped is today's date when the Order becomes Shipped (a formula set on that change)
- `logic/logic_discovery/order_to_cash/order_approval.py:68` — the task keeps the Order's amount when created (`created_amount_total`, Rule.copy) and when decided (`decided_amount_total`)
- `logic/logic_discovery/order_to_cash/order_approval.py:76` — "Reject requires a reason" is `Rule.required` on `decision_comment`: enter it, then press Reject (the button takes no input)
- `logic/logic_discovery/order_to_cash/order_approval.py:84`, `order_fulfillment.py:95` — guards: who holds a task, its team and Respond By change only by its actions; tasks are created only by the rules (`created_by_rule`)
- `timers/order_to_cash/approval_escalation.py` — DeadlineTimer `approval_escalation`, every 1h, `respond_by` passed, condition Queued or Claimed and not yet escalated, requests `escalate`
- `database/ddl_order_to_cash.sql` — existing Orders backfilled: shipped ones Shipped, the rest Started; item_count counted (direct SQL, once)
- `database/customize_models.py` — buttons as API methods: `POST /api/Order/<id>/submit|cancel`, `POST /api/SysTaskOrderApproval/<id>/claim|release|approve|reject`, `POST /api/SysTaskOrderFulfillment/<id>/claim|release|ship`; `ui/admin/admin.yaml` shows them by state
- `database/authentication_db.sqlite` — roles sales_manager, sales_director, warehouse added; users joe, ann, pat, wes, kim added; sam given the sales role, and its display name set to `sam` (it was "Sam name") so tasks record "sam"
- `security/declare_security.py` — the four roles read, insert and update; the rules decide who may act
- `logic/logic_discovery/order_to_cash/app_integration.py` — sent once, when the Order becomes Shipped; later changes to a Shipped Order send nothing
- `logic/logic_discovery/order_to_cash/app_integration.py` — with no Kafka configured, the message is logged, not sent, and the Order still ships. Set `KAFKA_SERVER` in `config/default.env` to send later ones
- `logic/logic_discovery/order_to_cash/app_integration.py` — deferred send (`deferred=True`): the message is saved in `sys_outbox` with the Order, sent after the commit, and retried by the `outbox_retry` timer if Kafka is down. It can arrive twice, so the receiver must accept a duplicate
- `docs/requirements/basic_demo_process/requirements_as_given.md` — the spec, verbatim; the requirements the report reads are the excerpts in `docs/requirements/order_to_cash/*/requirements.md`. The Check Credit excerpt (and `check_credit.py`'s docstring) is headed "On Placing Orders, Check Credit" instead of "**Check Credit**, on placing orders:", the form the report parses; *Users* and *Sample data* have no excerpt (security data, seed)
- `security/declare_security.py` — Grant: sales may delete Items (to remove one while editing an Order); no other deletes
- `database/test_data/seed_order_to_cash.py` — the seed runs through the API as each user; `database/db_seeded.sqlite` is that state, to start the walkthrough over
- `readme.md` — basic_demo's tutorial readme (fetched for basic_demo* names, no TL;DR marker): left as is; this system's TL;DR is in `readme_standard.md`

</details>
