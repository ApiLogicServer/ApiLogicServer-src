---
title: Light Workflow (approvals and deadlines) - proposal
status: proposal, not implemented; for comments
created: 2026-12-21
---

# Light Workflow: approvals and deadlines

Many business systems need a small amount of process: "send the closed opportunity to an approver; mark it paid only
once approved; tell the sales rep when it is approved; escalate if nobody acts in 3 days." Today the options are a
full workflow product or hand-written code.

**The proposal in one line:** a simple approval is **data plus rules**. Work items sit in a list that people work
from; deadlines are stored as **dates**; and when a date passes, a scheduled **sweep** requests an **action**, which
the rules carry out like any other change.

**Scope: light workflow.** Approvals, team work queues, timeouts and past-due handling on business data. For
long-running, multi-step orchestration, use one of the leading workflow products (section 5).

Two examples run through this document: **approval timeout** and **order past due**. Implementation details are in
Appendix A; how this relates to process standards (BPEL, BPMN) is in Appendix B.

&nbsp;

## 1. Work items

### The work item list is the inbox

Each process has its own list of **work items** (e.g. the approvals for opportunities). People work from the list:

- **Durable.** A work item cannot be lost, filtered as spam, or buried in an inbox. It is there until someone decides it.
- **One list, several uses.** It is each person's inbox, the process owner's view of what is waiting and what is late,
  and the audit trail of who decided what, and when.
- **Per process.** Each process's work items carry their own data and rules (an approval knows its opportunity).

### Team queues: claim, then work

Work lists are usually worked by a **team**. A work item goes to the team's queue; a member **claims** it (takes it
off the queue and assigns it to themselves), works it, and decides it. Claiming prevents the real problem with teams:
two people both starting work on the same item.

| From | Action | Who | To |
|---|---|---|---|
| Queued (the team's) | **claim** | a team member | Claimed by them. If someone else claimed it first, the claim is refused ("claimed by Ann") |
| Claimed | **release** | the person who claimed it | back to the queue |
| Claimed | **approve / reject** | the person who claimed it | Decided, with who and when |
| Queued or Claimed | **reassign** | a supervisor | Claimed, by the person chosen |

- **Two views of one list:** the **team queue** (waiting for someone to claim) and **my work** (what I have claimed).
- **A work item for one person** (e.g. "the sales manager approves") skips the queue: it starts already claimed by
  that person. So the model covers both: work for a team, or for a person.
- **Claiming, not locking.** No records are locked and no lock expires. An abandoned claim is returned to the queue
  when its deadline passes (section 3).

### Email is optional

Approving is the job of the people who do it daily: they work from the list, and an email per item would be noise.
Email is for the **occasional** approver, e.g. a manager who approves only very large deals and does not watch the
list.

- **Who gets email** is a setting per person (or a rule, such as deals over an amount).
- **Escalation always notifies.** Whoever an item is escalated to is not expecting it, so they are emailed whatever
  the setting.
- **The email links to the work item.** The approver logs in and acts there. There are no one-click approve buttons
  in the email (such links are a phishing risk).
- **Replaceable.** The same notification could later go to Teams or Slack.

### Deciding

The approver opens the work item (from the list, or from the email link) and clicks **Approve** or **Reject**, with
a comment. The buttons are on the work item, so an authorized user can act however they reached it.

Who may decide comes from the requirements ("a sales manager approves", "only the assigned approver").

**The key property:** the approval policy is enforced by rules when the change is saved, on every path. An API call,
an AI agent or a message that tries to mark an opportunity paid without an approval is refused, not just a screen that
hides the button. A process model attached to a user interface does not give that.

&nbsp;

## 2. The gap: time

Rules run when data changes. When nobody acts, nothing changes, so nothing runs: no reminder, no escalation, no
past-due notice. Everything else in section 1 is data; this is not.

The same gap appears outside approvals, for example an order past due.

&nbsp;

## 3. Dates and actions

### Store dates, not "late"

A deadline is stored as a **date**, and its outcome as another date: "respond by" and "decided on", "due by" and
"paid on". **"Late" and "past due" are never stored**; they are worked out from the dates when needed.

- A stored past-due flag goes stale between checks, and can contradict the dates (someone changes a due date, and the
  flag is now wrong). Dates cannot.
- **Never store an age or a difference** ("days open", "days late"). A stored difference is wrong tomorrow. Store the
  dates, and compute the difference when it is asked for. A date worked out from a period is fine: "due 30 days after
  shipping" is a date, and stays true.

Three needs, and only one requires anything new:

| Need | How | New? |
|---|---|---|
| Show what is late | A query on the dates | No |
| Block something (no new order while one is past due) | A rule, checked against the dates when the change is saved. Correct at the moment it matters | No |
| Make something happen when a date passes (escalate, notify) | A **sweep** requests an action; the rules carry it out | **Yes** |

### Sweep

A **sweep** is a scheduled check of one list: for each item whose date has passed, it requests an **action** (e.g.
"escalate") and saves. The rules then do the work, exactly as if a person had requested the action:

- **The sweep has no business logic.** What "escalate" means (reassign to the backup, set a new deadline, notify)
  is in the rules, where it is readable, tested and traced to its requirement.
- **A timed action and a person's action are the same.** "Release" from the sweep is the same action as the Release
  button, with the same checks.
- **Safe to run again.** Handling an action moves the date on (a new deadline, a "notified on" date), so an item that
  has been handled no longer matches. A rerun does nothing twice.

The sweeps in this document:

| Requirement | The sweep finds | Action | The rules then |
|---|---|---|---|
| **Approval timeout:** not decided in 3 days | undecided, respond-by passed | escalate | reassign to the backup, new deadline, notify |
| **Order past due:** unpaid 30 days after shipping | unpaid, due-by passed, not yet notified | notify past due | email the customer, record when |
| **Queue: unclaimed too long** | queued, claim-by passed | escalate | assign to the supervisor, notify |
| **Queue: claimed but idle** | claimed, respond-by passed | release | back to the queue |

&nbsp;

## 4. Examples: requirements and tests

### Approval timeout

**Requirements:**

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

**Joe is on vacation:**

```mermaid
sequenceDiagram
    autonumber
    actor Sam
    participant O as Opportunity
    participant A as Approval
    participant S as Sweep (hourly)
    actor Joe
    actor Ann

    Sam->>O: close won
    O->>A: approval created, for Joe, respond by day 3
    A-->>Joe: email with link
    Note over Joe: on vacation
    S->>A: day 4, undecided and past respond-by, request escalate
    A->>A: rules reassign to Ann (Joe's backup), respond by day 7
    A-->>Ann: email with the same link
    Ann->>A: log in, Approve
    A->>A: rules check Ann may decide and it is still open, record who and when
    A->>O: approved, so it can be marked paid
    A-->>Sam: email, approved
```

If Ann is away too, on day 8 the sweep escalates again, to Ann's backup or the default approver. If Joe comes back
and acts first, that works too: the first decision wins, and the other person is told it has already been decided.

**Tests:**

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

### Order past due

**Requirements:**

```text
Order past due
- An order is due 30 days after it ships.
- An unpaid order is past due once its due date has passed.
- When an order becomes past due, email the customer once.
- A customer with a past due order cannot place new orders.
```

**The flow:**

```mermaid
sequenceDiagram
    autonumber
    actor Clerk
    participant O as Order
    participant S as Sweep (daily)
    actor C as Customer

    Clerk->>O: ship, due date set to 30 days after shipping
    Note over O: day 30 passes unpaid, so it is past due (from the dates, nothing stored)
    C->>O: place a new order
    O-->>C: refused, customer has past due orders
    S->>O: day 31, unpaid and past due and not yet notified, request notify
    O->>O: rules record the notice date
    O-->>C: email, order past due
    C->>O: pay
    C->>O: place a new order
    O-->>C: accepted
```

The refusal (step 3) comes before the sweep (step 5): the hold depends on the dates, not on the sweep.

**Tests:**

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

&nbsp;

## 5. Where we stop

This covers **approvals, team queues and date-driven actions on business data**. It is not orchestration.

**Use one of the leading workflow products** when you need:

- long-running processes with many steps, where status values would become the process model;
- parallel branches and joins;
- a visual process designer or BPMN;
- workload balancing, skills-based routing, or service-level management across many queues.

In those cases the workflow product calls the system's API, and the rules still guard the data. Appendix B explains
the difference: workflow products model **control flow** (the path of steps); this proposal models what the data
allows.

**The sweep stays narrow.** It requests actions on items whose date has passed. Reports, data loads and cleanup jobs
belong to the organization's own scheduler.

&nbsp;

## 6. Questions for reviewers

1. **Does claim / release / reassign match how your teams work queues?** What is missing (e.g. priorities, or
   "claim next" rather than choosing an item)?
2. **Email by default:** off for daily approvers and on for occasional ones, with escalation always notifying. Is that
   the right default?
3. **Escalation path:** backup, then a default approver. Is a supervisor chain (backup, then manager, then manager's
   manager) needed instead?
4. **Reminders before the deadline** (e.g. a day before): needed in practice?
5. **The boundary in section 5:** is it in the right place?

&nbsp;

---

## Appendix A: implementation

For the team building it; not needed to review the proposal.

### A.1 Data

**Work item table** (per process), a request object (`RequestObjectPattern.md`): `status`, `team`, `assignee`,
`created_on`, `claim_by`, `claimed_on`, `respond_by`, `decided_by`, `decided_on`, `action` (always empty at rest; see
A.3).

**Approval example:** `Approval`: `opportunity_id`, `approver_id` (original), `assignee_id` (current), `status`,
`comment`, `created_on`, `respond_by`, `escalation_count`, `decided_by`, `decided_on`, `action`. `Employee.backup_id`,
`Employee.notify_by_email`. `SysConfig.escalation_days` (3), `SysConfig.escalation_approver_id`.

**Order example:** `Order.due_by`, `Order.date_paid`, `Order.past_due_notified_on`, `Order.action`.
`SysConfig.payment_terms_days` (30).

### A.2 Rules

| Need | Built with |
|---|---|
| Claim / release / approve / reject / reassign | `Rule.state` on `status`: the transitions are rows; the actions are buttons on the row. A claim already taken is rejected (first commit wins) |
| Route | An event picks the team's queue, or a named person |
| Notify | An event inserts a row in the generic `SysEmail` request table (a link to the work item in the Admin App), if the person has `notify_by_email`, and always on escalation. Two layers of one pattern: the work item creates a notification request |
| Enforce the decision | A constraint: an Opportunity cannot be marked paid unless its approval is approved |
| Conditional / multi-level approval | Formulas and constraints, e.g. amount over a threshold (a SysConfig column) needs a VP |
| Audit | `decided_by` (current user) and `decided_on` set at decision; a history row in an event |
| Due date | Formula: `due_by` = `date_shipped` + `payment_terms_days` |
| Past due | Not stored. A query or filter (`date_paid is null and due_by < now`), or a virtual attribute for the Admin App |
| Credit hold | Constraint on a new Order: the customer has no order with `date_paid is null and due_by < now` |
| Who may decide | A security grant plus the `Rule.state` check. If the requirement is silent, the AI uses the role it names and lists that assumption in ad-libs.md |

**Approval example, rule by rule:**

| Piece | Implementation |
|---|---|
| Create | Event: when Opportunity status becomes closed won, insert an `Approval`: `approver_id` and `assignee_id` = the capturer's manager, `respond_by` = now + `escalation_days` |
| Notify | Event: when `assignee_id` changes (including on insert), insert a `SysEmail` row for the assignee. One event covers the first notification and every escalation |
| Time | Sweep: pending and `respond_by < now`, action `escalate` |
| Escalate | Event on action `escalate`: `assignee_id` = the current assignee's backup (or `SysConfig.escalation_approver_id`), `respond_by` = now + `escalation_days`, `escalation_count` + 1, clear the action |
| Decide | Approve / Reject. Check: user is the assignee or the original approver, and status is pending. `decided_by`, `decided_on` set |
| Outcome | Event: when `status` changes to approved or rejected, insert a `SysEmail` row for the capturer |

**Order example:** sweep `date_paid is null and due_by < now and past_due_notified_on is null`, action
`notify_past_due`; the event inserts a `SysEmail` row for the customer, sets `past_due_notified_on`, clears the action.

**Demos need no mail setup.** The `SysEmail` rows show what would have been sent; no mail server or credentials.

### A.3 Sweep

A possible declaration, as a new rule type (built the way Allocate is):

```python
Sweep(models.Approval,
      where=lambda now: and_(models.Approval.status == 'pending',
                             models.Approval.respond_by < now),
      action='escalate',
      every='1h')
```

The `where` is a SQL filter, so the scan runs in the database. The reaction is ordinary logic:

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

For queues, the action is a `Rule.state` action (`release`), so `Rule.state` applies the transition and its checks.

**Design rules:**

1. **State is dates; a sweep only sets an action.** No other column, and no sends, deletes or external calls.
2. **An action is consumed in the same transaction.** The event does the work, records the result in durable columns,
   and clears the action. If it fails, the commit rolls back and the next run retries: an action cannot get stuck.
3. **Idempotent.** The `where` reads only durable columns, which the event moves.
4. **One code path, two triggers.** Dev: an in-process scheduler (e.g. APScheduler), no cluster. Prod: an external
   scheduler (Kubernetes CronJob, GCP Cloud Scheduler) calls an endpoint, e.g. `POST /sweep/<name>`, running the same
   function. An in-process scheduler on N replicas would fire N times.
5. **A commit per row, or small batch.** One failure does not roll back the sweep; a large scan is not loaded at once.
6. **A system identity** (e.g. `sweeper`) for the audit. The endpoint requires authentication.
7. **One clock.** Sweeps, events and constraints read the time from one `now()` function.

### A.4 Testing

"When 4 days pass" in the Gherkin is done by **back-dating the data**, not moving the clock: "shipped 31 days ago" is a
`date_shipped` 31 days in the past, and the sweep runs against the real time. Dates the API does not let a client set
(e.g. a `respond_by` written by an event) are set in the database in the test's setup. A test clock (a test-only
endpoint that sets `now()`) is added only if a scenario cannot be expressed this way.

### A.5 Context engineering

- Add **Approval** and **Sweep** to `logic_patterns.md`, with their requirement signatures: "send to <role> for
  approval", "only once approved", "if not <done> within N days", "past due after N days", "expires after".
- A deadline becomes **a date column**: never a stored late / past-due flag, never a stored age or difference.
- Something that must **happen** when a date passes becomes a Sweep plus an event. Never cron code or a thread.
- Something that must be **blocked** after a date passes becomes a constraint on the dates, with no sweep.
- The period (3 days, 30 days) is a SysConfig column.
- ad-libs.md lists each sweep, its action and its schedule.

### A.6 Proof

- **Order past due** on `basic_demo`: due date, past-due email, credit hold. Smallest proof of dates and actions.
- **Approval timeout** on `sample_crm`: one-person approval with escalation.
- **Team queue** (claim, release): after confirming how Behave tests log in as different users.

### A.7 Open technical questions

1. **Rule type or helper?** `Sweep(...)` as a LogicBank rule type, or a project helper (for the first trial)?
2. **Schedule location:** `every=` in the declaration, or only in config?
3. **Clock source in prod:** server clock or database clock (`CURRENT_TIMESTAMP`)? The database clock avoids skew
   across replicas.
4. **The action column:** a real column (always empty at rest), or a non-persisted attribute?
5. **Large tables:** a per-run row limit?
6. **Admin App:** Approve / Reject / Claim buttons on the row (a new Admin App feature); "team queue" and "my work"
   views generated per work item table, or declared per project; a combined "My work" across processes later.

&nbsp;

---

## Appendix B: relation to process standards

### Control flow

**Control flow is the order of the steps**: what happens next, and what waits for what. A process diagram (BPMN) has
boxes for steps, arrows for "then", a fork for "in parallel", a join for "when both are done". The engine walks the
arrows and remembers where each order is.

An order process, described as control flow:

```text
1. Check credit
2. Then, in parallel:  warehouse picks the items  |  finance sends the invoice
3. When BOTH are done: ship
4. If shipping fails:  undo the invoice
```

This proposal does not describe the path. It describes **what is allowed, given the data**:

```text
- An order cannot ship unless it is picked and invoiced.
- An invoice cannot be sent unless credit is ok.
```

There is no "step 3": the order of events comes from the rules. Shipping is refused until both conditions hold,
however the work got done. The join ("when both are done") is a rule.

| Kind | Example | Covered here? |
|---|---|---|
| Deadline | "Decide within 3 days, or escalate" | Yes: a sweep |
| State | "Claimed, then decided" | Yes: state transitions |
| Gate | "Cannot ship until picked and invoiced" | Yes: a rule |
| Control flow | "After credit, fork to warehouse and finance, join, then ship; undo on failure" | No: a workflow product |

Rules stop being the clearer description when **the path itself is the point**: many steps, parallel branches that
must each report back, "undo" steps when something fails late, or a process that runs for months. Then a diagram of the
path reads better, and that is where a workflow product belongs (section 5).

### The standards

| Standard | What it models | This proposal |
|---|---|---|
| **BPEL** (WS-BPEL), and its successor **BPMN 2.0** | Control flow: steps, parallel branches, joins, undo (compensation), long-running processes | **Neither a subset nor in conflict.** No control flow here. A BPMN engine can call the system's API, and the rules still guard the data |
| **WS-HumanTask** (the human-task extension to BPEL) | The life of a human task: claimed and released, delegated, with deadlines to start and to complete, and escalation | **Close to a subset.** Claim / release and the two deadlines (claim by, respond by) follow the same model |
| **CMMN** (case management) | Data-driven work: what is allowed depends on the case's state, not on a fixed path | **The closest in spirit.** State plus rules: the data's state decides what can happen next |

**In short:** process standards model the path; this proposal models the data's rules. The two combine: the path can
live in a workflow product, while the rules guard the data on every path, including that one.
