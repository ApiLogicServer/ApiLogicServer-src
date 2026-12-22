---
title: Process Light (approvals and sweeps) - design proposal
status: proposal, not implemented; for comments
created: 2026-12-21
---

# Process Light: design proposal

Many business systems need a small amount of process: "send the closed opportunity to an approver; mark it paid only
once approved; email when approved; escalate if nobody acts in 3 days." Today the options are a full workflow
product or hand-written code.

**The approach in one line:** a simple approval is **data plus rules, with email as the inbox**. Deadlines are stored
as **dates**, and the passage of time becomes **an ordinary transaction**: a scheduled **sweep** finds rows whose date
has passed and sets an **action**, which the rules carry out like any other change.

Two parts:

1. **Approvals:** a pattern built from what exists today (request object, constraints, events, Admin App).
2. **Sweep:** one new piece: a declared, scheduled table scan that sets an action on rows whose date has passed.

**Scope: light workflow.** Approvals, timeouts and past-due handling on transactional data. For long-running,
multi-step orchestration, use one of the leading workflow products (section 6).

Two examples run through this document: **approval timeout** and **order past due**.

&nbsp;

## 1. Approvals: the pattern

Running example: an Opportunity is closed; an approver must approve it before it can be marked paid; an email goes out
on approval.

| Need | Built with |
|---|---|
| The work item | A request row (the request object pattern, `RequestObjectPattern.md`): `status`, `assignee`, `created_on`, `respond_by`, `decided_by`, `decided_on` |
| Route to an approver | An event picks the approver (a role member, or a delegate, below) |
| Notify | An event emails the assignee a link to the row in the Admin App |
| "What's waiting on me" | An Admin App list filtered to status pending and assignee me (linked from the email) |
| Enforce the decision | A constraint: Opportunity cannot be marked paid unless its approval is approved |
| Conditional / multi-level approval | Formulas and constraints, e.g. amount over a threshold (a SysConfig column) needs a VP |
| Reject and rework | Status transitions guarded by constraints (`Rule.state` where it fits) |
| Audit | `decided_by` and `decided_on` set at decision; a history row in an event |
| Delegation / out of office | A backup column on the employee; escalation reassigns to it (section 4) |
| Process-owner view | A query on status and `respond_by` (what is waiting, what is late) |

**The key property:** the approval policy is enforced at commit, on every path. An API call, an agent or a message that
tries to set paid without an approval is refused, not just a screen that hides the button. A process model attached
to a UI does not give that.

**The approver's steps:**

1. **Email:** a link to the row in the Admin App, e.g. `http://localhost:5656/admin-app/index.html#/Opportunity/2/show`.
2. **Open:** the Admin App asks the approver to log in, then opens that row (confirmed: works when logged out).
3. **Approve:** the approver clicks **Approve** or **Reject** (with a comment) on the row.
4. **Commit:** the rules do the rest:
   - a constraint checks the user may decide and the status is still pending;
   - `decided_by` (current user) and `decided_on` are set;
   - the Opportunity becomes approved, which unblocks "mark paid";
   - an event sends the "approved" email.

**Email as the inbox, the decisions:**

- **No one-click approve buttons in email.** They are bearer-token links (a phishing risk). The email links to the row;
  the approver logs in and acts in the Admin App.
- **Approve / Reject buttons on the row** (an Admin App feature). They act on the row, not on the email: an
  authorized user can act however they reached it (email link, list, search).
- **Who may approve comes from the requirement.** The user states it ("a sales manager approves", "only the assigned
  approver"); it becomes a security grant plus the constraint in step 4. If the requirement is silent, the AI uses the
  role it names and lists that assumption in ad-libs.md.
- **Claiming.** When an email goes to several people, two may act at once. A constraint makes the first decision win;
  the second gets a clear message. No locking or claim step.

&nbsp;

## 2. The gap: time

Rules fire on commits. When nobody acts, nothing commits, so nothing fires: no reminder, no escalation, no past-due
notice. Every other inbox feature above is data; this one is not.

The same gap appears outside approvals, for example an order past due.

&nbsp;

## 3. Dates and actions

### State is dates

A deadline is stored as a **date**, and its outcome as another date: `respond_by` and `decided_on`, `due_by` and
`date_paid`. "Late" and "past due" are **never stored**; they are worked out from the dates when needed.

A stored past-due flag goes stale between sweeps, and can contradict the dates (someone changes a due date, and the
flag is now wrong). Dates cannot.

Three needs, and only one requires a sweep:

| Need | How | Sweep? |
|---|---|---|
| Show or list late items | A query or filter on the dates (`due_by < now and date_paid is null`), or a virtual attribute computed at read | No |
| Block an action (no new order while one is past due) | A constraint, checked at commit against the dates. Correct at the moment it matters | No |
| Make something happen when a date passes (escalate, email) | A sweep sets an action; an event does the work | **Yes** |

### Sweep

A **sweep** is a declared, scheduled scan of one table. For each row whose date has passed, it sets an **action**
(e.g. `'escalate'`) and commits. The rules carry out the action.

A possible declaration, as a new rule type (built the way Allocate is):

```python
Sweep(models.Approval,
      where=lambda now: and_(models.Approval.status == 'pending',
                             models.Approval.respond_by < now),
      action='escalate',
      every='1h')
```

The `where` is a SQL filter, so the scan runs in the database, not row by row in Python.

The reaction is ordinary logic:

```python
def escalate(row: models.Approval, old_row, logic_row):
    """Reassign to the backup, give them a new deadline, clear the action."""
    if row.action == 'escalate':
        row.assignee_id = backup_of(row.assignee_id)
        row.respond_by = now() + days(SysConfig.current().escalation_days)
        row.escalation_count += 1
        row.action = None
Rule.early_row_event(on_class=models.Approval, calling=escalate)
```

### Design rules

1. **State is dates; a sweep only sets an action.** No other column, and no sends, deletes or external calls from the
   sweep itself. The policy stays in rules and events, where it is readable, tested and traced.
2. **An action is a request, consumed in the same transaction.** The event does the work, records the result in
   durable columns (a new `respond_by`, a `notified_on`), and clears the action. If the event fails, the commit rolls
   back and nothing changes; the next run tries again. So an action is never stored: it is always empty at rest, and
   cannot get stuck.
3. **Idempotent by construction.** The `where` reads only durable columns, and the event moves them (a new
   `respond_by`, a `notified_on` set). Once handled, a row no longer matches; a rerun or overlapping run does nothing.
4. **One code path, two triggers.**
   - **Dev:** an in-process scheduler (e.g. APScheduler) in the server. No cluster, no extra service.
   - **Prod:** an external scheduler (Kubernetes CronJob, GCP Cloud Scheduler, or similar) calls an endpoint, e.g.
     `POST /sweep/<name>`, which runs the same function. An in-process scheduler on N replicas would fire N times;
     the external trigger fires once.
5. **A commit per row, or per small batch.** One row's failure does not roll back the sweep, and a large scan is not
   loaded at once. Failures are logged and counted.
6. **A system identity.** The sweep runs as a named system user (e.g. `sweeper`), so the audit says who escalated.
   The endpoint requires authentication.
7. **One clock, injectable.** Sweeps, events and constraints all read the time from one `now()` function. Tests set
   it: Behave can say "when 4 days pass" without waiting, and the past-due constraint sees the same time as the sweep.

### The two examples

| Requirement | Sweep finds | Action | Rules then |
|---|---|---|---|
| **Approval timeout:** not decided in 3 days | pending, `respond_by < now` | `escalate` | reassign to the backup, new `respond_by`, email the new assignee |
| **Order past due:** unpaid 30 days after shipping | unpaid, `due_by < now`, not yet notified | `notify_past_due` | email the customer, set `past_due_notified_on` |

The order example shows the sweep is not tied to approvals: it is a scan for dates that have passed.

&nbsp;

## 4. Worked examples: requirements and tests

### Approval timeout

**Requirements** (as a user would write them):

```text
Opportunity approval
- When an opportunity is closed won, it must be approved before it can be marked paid.
- The approver is the sales manager of the person who captured the opportunity.
- Email the approver a link to the opportunity.
- The approver approves or rejects it, with a comment.
- If the approver has not decided within 3 days, reassign it to the approver's backup and email the backup.
- If there is no backup, reassign it to the default escalation approver.
- Email the person who captured the opportunity when it is approved or rejected.
```

**What gets built:**

| Piece | Implementation |
|---|---|
| Data | `Approval`: `opportunity_id`, `approver_id` (original), `assignee_id` (current), `status`, `comment`, `created_on`, `respond_by`, `escalation_count`, `decided_by`, `decided_on`, `action`. `Employee.backup_id`. `SysConfig.escalation_days` (3), `SysConfig.escalation_approver_id` |
| Create the request | Event: when Opportunity status becomes closed won, insert an `Approval`: `approver_id` and `assignee_id` = the capturer's manager, `respond_by` = now + `escalation_days` |
| Notify | Event: when `assignee_id` changes (including on insert), email the assignee the row link. **One event covers both the first email and every escalation email** |
| Time | Sweep: pending and `respond_by < now`, action `escalate` |
| Escalate | Event on action `escalate`: `assignee_id` = the current assignee's backup (or `SysConfig.escalation_approver_id` if none), `respond_by` = now + `escalation_days`, `escalation_count` + 1, clear the action |
| Decide | Approve / Reject buttons. Constraint: user is the assignee or the original approver, and status is pending (first decision wins). `decided_by`, `decided_on` set |
| Unblock "paid" | Constraint: an Opportunity cannot be marked paid unless its Approval is approved |
| Outcome | Event: when `status` changes to approved or rejected, email the capturer |

**So, for Joe on vacation:**

```mermaid
sequenceDiagram
    autonumber
    actor Sam
    participant O as Opportunity
    participant A as Approval
    participant S as Sweep (hourly)
    actor Joe
    actor Ann

    Sam->>O: status = closed won
    O->>A: insert (assignee Joe, respond_by day 3)
    A-->>Joe: email with link to the row
    Note over Joe: on vacation
    S->>A: day 4, pending and respond_by passed, set action = escalate
    A->>A: escalate event, assignee = Ann, respond_by = day 7, clear action
    A-->>Ann: email with the same link
    Ann->>A: log in, click Approve on the row
    A->>A: constraint (Ann may decide, still pending), set decided_by and decided_on
    A->>O: approved, unblocks mark paid
    A-->>Sam: email, approved
```

1. Day 0: the approval is assigned to Joe, `respond_by` day 3. Joe is emailed.
2. Day 4: the sweep finds it (pending, `respond_by` passed) and sets `escalate`.
3. The escalate event reassigns it to Joe's backup, Ann, sets `respond_by` to day 7, and clears the action.
4. The assignee change fires the notify event: Ann is emailed the same link.
5. Ann approves. If Ann is away too, on day 8 the sweep escalates again, to Ann's backup or the default approver.

If Joe comes back and acts on his original email first, that works too: whoever decides first wins, and the other gets
a "this approval has already been decided" message.

**Tests (Gherkin):**

```gherkin
Feature: Opportunity approval

  Scenario: Approval request is created and emailed when an opportunity is closed won
    Given an opportunity captured by Sam, whose manager is Joe
    When the opportunity status is set to closed won
    Then an approval is created, assigned to Joe, with status pending, to respond by 3 days from now
    And Joe is emailed a link to the opportunity

  Scenario: Opportunity cannot be marked paid before approval
    Given a closed won opportunity with a pending approval
    When the opportunity is marked paid
    Then the update is rejected with "Opportunity must be approved before it is marked paid"

  Scenario: Approver approves
    Given a pending approval assigned to Joe
    When Joe approves it with the comment "ok"
    Then the approval status is approved, decided by Joe
    And the opportunity can be marked paid
    And Sam is emailed that the opportunity was approved

  Scenario: Approval escalates to the backup after 3 days
    Given a pending approval assigned to Joe, whose backup is Ann
    When 4 days pass and the sweep runs
    Then the approval is assigned to Ann, to respond by 3 days from now
    And Ann is emailed a link to the opportunity

  Scenario: Approval escalates again when the backup does not respond
    Given a pending approval escalated from Joe to Ann, whose backup is Pat
    When 4 more days pass and the sweep runs
    Then the approval is assigned to Pat
    And its escalation count is 2

  Scenario: Approval escalates to the default approver when there is no backup
    Given a pending approval assigned to Joe, who has no backup
    When 4 days pass and the sweep runs
    Then the approval is assigned to the default escalation approver

  Scenario: Sweep does nothing before the deadline
    Given a pending approval assigned to Joe, created 2 days ago
    When the sweep runs
    Then the approval is still assigned to Joe
    And no email is sent

  Scenario: First decision wins
    Given an approval escalated from Joe to Ann
    And Ann has approved it
    When Joe rejects it
    Then the update is rejected with "This approval has already been decided"

  Scenario: Only the assignee or the original approver may decide
    Given a pending approval assigned to Joe
    When Sam approves it
    Then the update is rejected
```

"When 4 days pass" sets the injected `now()`; no test waits.

### Order past due

**Requirements:**

```text
Order past due
- An order is due 30 days after it ships.
- An unpaid order is past due once its due date has passed.
- When an order becomes past due, email the customer once.
- A customer with a past due order cannot place new orders.
```

**What gets built:**

| Piece | Implementation |
|---|---|
| Data | `Order.due_by`, `Order.date_paid`, `Order.past_due_notified_on`, `Order.action`. `SysConfig.payment_terms_days` (30) |
| Due date | Formula: `due_by` = `date_shipped` + `payment_terms_days` (it depends only on stored columns, so a formula is right) |
| Past due | Not stored. A query or filter (`date_paid is null and due_by < now`), or a virtual attribute for the Admin App |
| Time | Sweep: `date_paid is null and due_by < now and past_due_notified_on is null`, action `notify_past_due` |
| Notify | Event on action `notify_past_due`: email the customer, set `past_due_notified_on`, clear the action |
| Credit hold | Constraint on a new Order: the customer has no order with `date_paid is null and due_by < now` |
| Clear | Nothing to clear: paying sets `date_paid`, so the order is no longer past due and the hold lifts |

**The flow:**

```mermaid
sequenceDiagram
    autonumber
    actor Clerk
    participant O as Order
    participant S as Sweep (daily)
    actor C as Customer

    Clerk->>O: ship, formula sets due_by = shipped + 30 days
    Note over O: day 30 passes unpaid, so it is past due (from the dates, nothing stored)
    C->>O: place a new order
    O-->>C: rejected by constraint, customer has past due orders
    S->>O: day 31, unpaid and due_by passed and not notified, set action = notify_past_due
    O->>O: event, set past_due_notified_on, clear action
    O-->>C: email, order past due
    C->>O: pay, date_paid set
    C->>O: place a new order
    O-->>C: accepted
```

The rejection (step 3) comes before the sweep (step 5): the hold depends on the dates, not on the sweep.

**Tests (Gherkin):**

```gherkin
Feature: Order past due

  Scenario: Due date is set when the order ships
    Given an order
    When it is shipped
    Then its due date is 30 days after shipping

  Scenario: Customer is emailed once when an order becomes past due
    Given an order shipped and not paid
    When 31 days pass and the sweep runs
    Then the customer is emailed that the order is past due
    When the sweep runs again
    Then no further email is sent

  Scenario: Customer with a past due order cannot place a new order
    Given a customer with an unpaid order whose due date has passed
    When the customer places a new order
    Then the order is rejected with "Customer has past due orders"

  Scenario: The hold applies before the sweep has run
    Given a customer with an unpaid order whose due date passed an hour ago
    And the sweep has not run since
    When the customer places a new order
    Then the order is rejected with "Customer has past due orders"

  Scenario: Paying the order lifts the hold
    Given a customer with one past due order
    When the order is paid
    Then the customer can place a new order

  Scenario: Paid orders are never swept
    Given an order shipped and paid
    When 31 days pass and the sweep runs
    Then no email is sent
```

The fourth scenario is the reason for dates over a flag: the hold is correct the moment the due date passes, without
waiting for the sweep.

&nbsp;

## 5. Context engineering

The pattern is only useful if the AI builds it the same way every time from plain requirements.

- Add **Approval** and **Sweep** to `logic_patterns.md`, with their requirement signatures: "send to <role> for
  approval", "only once approved", "if not <done> within N days", "past due after N days", "expires after".
- A deadline in a requirement becomes **a date column**, never a stored late / past-due flag.
- Something that must **happen** when a date passes becomes a Sweep that sets an action, plus an event that handles it.
  Never hand-written cron code or a background thread.
- Something that must be **blocked** after a date passes becomes a constraint on the dates, with no sweep.
- The period (3 days, 30 days) is a SysConfig column, like any other constant.
- ad-libs.md lists each sweep, its action and its schedule, so a reviewer sees what runs on a timer.

&nbsp;

## 6. Where we stop

This covers **transactional approvals and date-driven actions**. It is not orchestration.

**Use one of the leading workflow products** when you need:

- long-running processes with many steps, where status columns would become the process model;
- parallel branches and joins;
- a visual process designer or BPMN;
- a dedicated task inbox with claiming, queues and workload balancing.

In those cases the workflow product calls our API, and the rules still guard the data. This is the same position we
take with heavy-duty EAI platforms.

**Guard the boundary of the sweep.** Once a scheduler exists, it will be asked to run reports, ETL and cleanup jobs.
The answer: a sweep sets an action on rows whose date has passed. Anything else belongs to the user's own scheduler.

**Naming.** We say "light workflow", "approvals" and "sweeps", never just "workflow", which suggests a full workflow
product.

&nbsp;

## 7. Proof

Build both examples:

- **Approval timeout** on `sample_crm` (a small CRM: opportunity close, approval by role, email on approval), plus
  escalation to the backup. Tests as in section 4.
- **Order past due** on `basic_demo` (Customer, Order, Item): due date, past-due email, credit hold. Tests as in
  section 4.

Both use the injected `now()` in the Behave tests.

&nbsp;

## 8. Open questions (comments welcome)

1. **Rule type or helper?** `Sweep(...)` as a LogicBank rule type (declared with the other rules, visible in the rule
   report), or a plain helper in the project's integration layer?
2. **Schedule location:** `every=` in the declaration, or only in config (so ops can change it without a code change)?
3. **Where `now()` comes from in prod:** server clock or database clock (`CURRENT_TIMESTAMP`)? The database clock
   avoids skew across replicas.
4. **The action column:** a real column (always empty at rest), or a non-persisted attribute? A real column is simpler
   for the engine's change detection; it costs one column per swept table.
5. **Reminders:** a reminder before the deadline is a second date (`remind_by`) and a second sweep with action
   `remind`. Is that enough, or should one sweep handle several dates?
6. **Large tables:** is a per-run row limit needed, so one large backlog does not hold up the next run?
7. **The Admin App "my approvals" view:** generated for every request table, or declared per project?
