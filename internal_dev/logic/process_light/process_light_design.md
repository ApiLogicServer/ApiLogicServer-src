---
title: Light Workflow (approvals and deadlines) - proposal
status: proposal, not implemented; for comments
created: 2026-12-21
---

# Light Workflow: approvals and deadlines

Many business systems need a small amount of process: "send the closed opportunity to an approver; mark it paid only
once approved; tell the sales rep when it is approved; escalate if nobody acts in 3 days." Today the options are a
full workflow product or hand-written code.

**The proposal in one line:** a simple approval is **data plus rules**. A **rule creates the task** when its
condition becomes true (an opportunity is closed won); tasks sit in a list that people work from; deadlines are
stored as **dates**; and when a date passes, a scheduled **sweep** requests an **action**, which the rules carry out
like any other change.

**Scope: light workflow.** Approvals, team work queues, timeouts and past-due handling on business data. For
long-running, multi-step orchestration, use one of the leading workflow products (section 5).

Two examples run through this document: **approval timeout** and **order past due**. Implementation details are in
Appendix A; how this relates to process standards (BPEL, BPMN) is in Appendix B.

&nbsp;

## 1. Tasks

### The task list is the inbox

Each process has its own list of **tasks** (e.g. the approvals for opportunities). People work from the list:

- **Durable.** A task cannot be lost, filtered as spam, or buried in an inbox. It is there until someone decides it.
- **One list, several uses.** It is each person's inbox, the process owner's view of what is waiting and what is late,
  and the audit trail of who decided what, and when.
- **Per process.** Each process's tasks carry their own data and rules (an approval knows its opportunity).

### A rule creates the task

Tasks are not created by a screen or by code that someone has to remember to call. A **rule** declares when one
is needed: "when an opportunity becomes closed won, create an approval for it", with who it goes to and when it is
due.

- **On every path.** The opportunity can be closed from a screen, an API call, an AI agent or a message: the rule
  creates the approval each time, because it runs when the data changes, not when a particular button is pressed.
- **Once.** It fires on the change that makes the condition true (the opportunity *becomes* closed won), not on every
  later update of a closed opportunity.
- **Readable.** The requirement ("when an opportunity is closed won, it must be approved") and the rule say the same
  thing, and the rule is traced to the requirement.

### Team queues: claim, then work

Work lists are usually worked by a **team**. A task goes to the team's queue; a member **claims** it (takes it
off the queue and assigns it to themselves), works it, and decides it. Claiming prevents the real problem with teams:
two people both starting work on the same item.

| From | Action | Who | To |
|---|---|---|---|
| Queued (the team's) | **claim** | a team member | Claimed by them. If someone else claimed it first, the claim is refused ("claimed by Ann") |
| Claimed | **release** | the person who claimed it | back to the queue |
| Claimed | **approve / reject** | the person who claimed it | Decided, with who and when |
| Queued or Claimed | **reassign** | a supervisor | Claimed, by the person chosen |

- **Two views of one list:** the **team queue** (waiting for someone to claim) and **my work** (what I have claimed).
- **A task for one person** (e.g. "the sales manager approves") skips the queue: it starts already claimed by
  that person. So the model covers both: work for a team, or for a person.
- **Claiming, not locking.** No records are locked and no lock expires. An abandoned claim is returned to the queue
  when its deadline passes (section 3).

**An AI agent as a team member** *(initial thinking; needs more analysis)*. An agent could work the same queue as the
people: claim the tasks it is allowed to decide (e.g. approvals under an amount, for a known customer) and leave the
rest. The task records which agent decided, and why. The rules still enforce the policy: an agent cannot mark a deal
paid without an approval, any more than a person can. Human-in-the-loop comes for free: whatever the agent does not
take, a person does. Open points: the agent's own identity and least-privilege grants, recording its reasoning,
limits on cost and volume, and testing (the agent is not deterministic; the rules are, so tests check that the rules
hold whatever it decides).

### Email is optional

Approving is the job of the people who do it daily: they work from the list, and an email per item would be noise.
Email is for the **occasional** approver, e.g. a manager who approves only very large deals and does not watch the
list.

- **Who gets email** is a setting per person (or a rule, such as deals over an amount).
- **Escalation always notifies.** Whoever an item is escalated to is not expecting it, so they are emailed whatever
  the setting.
- **The email links to the task.** The approver logs in and acts there. There are no one-click approve buttons
  in the email (such links are a phishing risk).
- **Replaceable.** The same notification could later go to Teams or Slack.

### Deciding

The approver opens the task (from the list, or from the email link) and clicks **Approve** or **Reject**, with
a comment. The buttons are on the task, so an authorized user can act however they reached it.

Who may decide comes from the requirements ("a sales manager approves", "only the assigned approver").

**The key property:** the approval policy is enforced by rules when the change is saved, on every path. An API call,
an AI agent or a message that tries to mark an opportunity paid without an approval is refused, not just a screen that
hides the button. A process model attached to a user interface does not give that.

### Several processes on one object

An order can be in several processes at once: fulfillment (started, submitted, shipped) and payment (unpaid,
invoiced, paid). **Each process has its own state, and its transitions change only that state.** The processes
coordinate through rules that read each other's state: an order cannot ship unless it is paid; it cannot be invoiced
until it is submitted.

This is how processes compose without a process engine. A process diagram joins parallel work with a fork and a join;
here they simply run side by side, and the join is a rule (Appendix B). It also keeps each process small: one combined
state would multiply the states (5 fulfillment states times 3 payment states is 15 combinations), each needing its own
transitions. Statecharts call these independent states **orthogonal regions**.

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

**Sweeps are timers.** A project has **timers** as a first-class part, next to its logic and its APIs: each timer has a
name, a schedule, and what it calls. A sweep is the standard thing a timer calls; a timer can also call other code (a
nightly summary, say), and any data it changes is still checked by the rules.

Timers are useful well beyond deadlines:

| Use | A sweep? | Why it fits |
|---|---|---|
| **Pull a feed:** exchange rates, prices, a partner's shipment status, when the source cannot push | No | The timer fetches data and saves it (e.g. a rates table); the rules recompute whatever depends on it (order totals in other currencies). The timer only fetches; the rules do the rest |
| **Period close:** at month end, roll balances into a period table and close the period | No | The timer writes the period rows; rules then refuse changes to a closed period |
| **Scheduled outbound:** a nightly file to a partner, or a daily summary message | No | Reads data and sends it; common in enterprise systems |
| **Retry failed requests:** resend notifications or messages that failed | Yes: failed, and the retry time has passed | Builds on the request rows the system already keeps for outbound messages |
| **Start an AI agent** *(initial thinking; needs more analysis)*: e.g. each morning, review stalled tasks, summarize what is overdue, check suppliers' prices, look for anomalies | No | The timer only starts it. The agent works through the API, under its own identity and permissions, so whatever it changes is checked by the same rules as everyone else: agents can go out and do whatever, but what they write is governed |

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

**Timers are general; what the AI builds from requirements is a sweep.** A timer may call any code, and the data it
changes is checked by the rules like any other change. But a deadline in a requirement ("escalate after 3 days")
becomes a sweep, not hand-written code, so the policy stays in rules.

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

**Naming: `sys_task_<process>`**, e.g. `sys_task_opportunity_approval` (class `SysTaskOpportunityApproval`). The
`sys_` prefix marks tables the system creates to support a larger objective (config, transitions, integration
requests, and now process tasks), not business domain objects; they also sort together, after the domain tables. The
fixed `sys_task_` prefix lets tools find every task table by name (queue views, sweeps, reports).

**Task table** (per process), a request object (`RequestObjectPattern.md`): `status`, `team`, `assignee`,
`created_on`, `claim_by`, `claimed_on`, `respond_by`, `decided_by`, `decided_on`, `decision`, `comment`, `action`
(always empty at rest; see A.3), plus the audit columns in A.2a (snapshots at open and at close, `created_by`,
`created_reason`).

**Approval example:** `SysTaskOpportunityApproval` (table `sys_task_opportunity_approval`): `opportunity_id`, `approver_id` (original), `assignee_id` (current), `status`,
`decision`, `comment`, `created_on`, `respond_by`, `escalation_count`, `decided_by`, `decided_on`, `action`, and the audit columns `business_state_at_open`, `business_state_at_close`, `amount_at_open`, `amount_at_close`, `created_by`, `created_reason` (A.2a). `Opportunity.approved`, derived from the task's `decision`. `Employee.backup_id`,
`Employee.notify_by_email`. `SysConfig.escalation_days` (3), `SysConfig.escalation_approver_id`.

**Order example:** `Order.due_by`, `Order.date_paid`, `Order.past_due_notified_on`, `Order.action`.
`SysConfig.payment_terms_days` (30).

### A.2 Rules

| Need | Built with |
|---|---|
| Create the task | `RuleExtension.copy_row` with `copy_when` (the condition becoming true) and `initialize_target` (assignee, deadline, initial status). See the approval example below |
| Claim / release / approve / reject / reassign | `Rule.state` on `status`: the transitions are rows; the actions are buttons on the row. A claim already taken is rejected (first commit wins) |
| Route | An event picks the team's queue, or a named person |
| Notify | An event inserts a row in the generic `SysEmail` request table (a link to the task in the Admin App), if the person has `notify_by_email`, and always on escalation. Two layers of one pattern: the task creates a notification request |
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
| Create | `RuleExtension.copy_row(copy_from=Opportunity, copy_to=SysTaskOpportunityApproval, copy_when=<status becomes closed won>, initialize_target=...)`: inserts the task, linked to its Opportunity, with its own rules running. `initialize_target` sets `approver_id` and `assignee_id` (the capturer's manager), `respond_by` (now + `escalation_days`) and the task's own `status`. Caution: copy_row first copies like-named columns (it skips keys and derived columns), so a task column with the same name as an Opportunity column (e.g. `status`) is copied unless `initialize_target` sets it; Rule.state then rejects a status that is not an initial state. Alternative: an event that inserts the row |
| Notify | Event: when `assignee_id` changes (including on insert), insert a `SysEmail` row for the assignee. One event covers the first notification and every escalation |
| Time | Sweep: pending and `respond_by < now`, action `escalate` |
| Escalate | Event on action `escalate`: `assignee_id` = the current assignee's backup (or `SysConfig.escalation_approver_id`), `respond_by` = now + `escalation_days`, `escalation_count` + 1, clear the action |
| Decide | Approve / Reject. Check: user is the assignee or the original approver, and status is pending. `decided_by`, `decided_on` set |
| Outcome | Event: when `status` changes to approved or rejected, insert a `SysEmail` row for the capturer |

**Order example:** sweep `date_paid is null and due_by < now and past_due_notified_on is null`, action
`notify_past_due`; the event inserts a `SysEmail` row for the customer, sets `past_due_notified_on`, clears the action.

**Demos need no mail setup.** The `SysEmail` rows show what would have been sent; no mail server or credentials.

### A.2a Business state and task state

Two different states, kept apart:

| | Lives on | Values | What it is about |
|---|---|---|---|
| **Business state** | The business object (Order, Opportunity) | lead, qualified, closed won, paid ... | The business truth, which other rules read |
| **Task state** | The task | queued, claimed, decided | The work: who has it, and whether it is done |

"Closed won" and "paid" belong to the opportunity, never to the task. The task records the work around one step.

**The decision is recorded on the task, and derived onto the business object.** The task holds approved or rejected,
by whom, when, with a comment. The opportunity derives its result from it (e.g. `Opportunity.approved` from its
task's `decision`), and the rule "cannot mark paid unless approved" reads the opportunity. The business object stays
the place other rules look.

**One state column per process.** In `basic_demo_states` the Order has `fulfillment_status` (Rule.state with
`SysFulfillmentTransition`, action `fulfillment_action`) and `payment_status` (Rule.state with `SysPaymentTransition`,
action `payment_action`). Each process's transitions touch only its column. They coordinate by constraints that read
the other column: ship requires `payment_status == 'Paid'` (`order_fulfillment.py`); invoice requires
`fulfillment_status == 'Submitted'` (`order_payment.py`). A task belongs to one process (`sys_task_<process>`).

Two cautions:

- **Circular dependencies.** "Ship requires Paid" plus "pay requires Shipped" means neither can happen. Easy to see in
  the rules, but nothing flags it today; a check could come later.
- **A strict sequence is not two processes.** If one always finishes before the other starts, one state column is
  simpler. Separate columns are for processes that run side by side.

**The task state could even be dates** (section 3's rule): queued = no assignee and not decided; claimed = an
assignee and not decided; decided = `decided_on` set. `Rule.state` is kept on the task anyway, for the guards (claim
only if nobody has it; decide only if you hold it) and because the Release button and the sweep's `release` then use
the same transition.

**The task is the audit record, so it captures the business context twice**: a snapshot when the task **opens**
(created) and another when it **closes** (decided, or closed without a decision, e.g. the opportunity was cancelled).
Snapshots are values copied at that moment, not formulas, so later changes do not rewrite history.

| Column | Example | Why |
|---|---|---|
| `business_state_at_open` | `Opportunity closed won` (for an Order: fulfillment and payment states) | Every process state of the object when the task was created, not just its own process's: another process's state is often why something was blocked |
| `business_state_at_close` | `Opportunity closed won` (or `Cancelled`) | The business state when the work ended |
| `amount_at_open`, `amount_at_close` (the values decided on) | 1,200,000 and 1,350,000 | What triggered the task, and what the approver actually saw when deciding |
| `created_by` | `sam` (or `sweeper`, or an API client) | Who made the change that created the task |
| `created_reason` | `copy_row: Opportunity became closed won` | Which rule created it, in words |

Two snapshots answer more than one:

- **Open vs. close:** what changed while the task was waiting (the amount went up during review).
- **Close vs. now:** what changed after the decision (the amount went up after approval).

Keep the snapshot to the few values the decision depends on; each one is two columns.

These answer the questions users and developers ask when debugging: why does this task exist, what was it about, and
what did the approver actually approve?

**Open question:** if a value decided on changes after approval (close vs. now), should the approval be reopened?
That is a requirement to ask about, not a default to pick; the close snapshot makes it detectable either way.

### A.3 Timers

**Timers are a first-class part of the project**, at the project root next to `logic/` and `api/` (as in Live API
Creator). Two classes:

- **`Timer`**: a name, a schedule, and a function to call. General purpose; it needs no tables.
- **`DeadlineTimer(Timer)`**: the standard kind. It sweeps one business table for rows whose deadline has passed
  (`due_by`, `respond_by`, `claim_by`) and requests an action on each. It reads the application's own tables and adds
  none.

**Declared in code, discovered like logic and APIs.** The project's timers go straight in `timers/` (subfolders by
process are optional). The framework code is in `timers/system/`, the same in every project:

```text
timers/
  readme.md                    what timers are, how to add one
  system/
    timer.py                   Timer
    deadline_timer.py          DeadlineTimer(Timer)
    discovery.py               loads every .py in timers/ (sorted), except system/ and _files, calls declare_timers()
    runner.py                  when timers run: the dev thread, POST /timers/run[/<name>], timer_logger
  order_to_cash/               optional subfolder by process
    approval.py
    past_due.py
```

```python title="timers/order_to_cash/approval.py"
def declare_timers():
    DeadlineTimer(name="approval_timeout", every="1h",
                  table=models.SysTaskOpportunityApproval, deadline="respond_by",
                  condition=lambda q: q.filter(models.SysTaskOpportunityApproval.status == "pending"),
                  action="escalate")
```

```python title="timers/order_to_cash/past_due.py"
def declare_timers():
    DeadlineTimer(name="past_due_orders", every="1d",
                  table=models.Order, deadline="due_by",
                  condition=lambda q: q.filter(models.Order.date_paid == None,
                                               models.Order.past_due_notified_on == None),
                  action="notify_past_due")

    Timer(name="nightly_summary", every="1d", calls=build_summary)   # any function: not a deadline timer
```

`Timer(...)` and `DeadlineTimer(...)` only register, like `Rule.sum`; nothing runs at declaration. When it runs, a
deadline timer queries `deadline < now()` plus the condition (a SQL filter, so the scan runs in the database), and
requests the action on each row, one commit per row.

**Requesting the action** sets the row's action attribute (`action` by default; for a `Rule.state` column, its action
attribute, e.g. `fulfillment_action`) and saves: the same thing the generated action method (`POST
/api/<Class>/<id>/<action>`, the button) does, in-process, with no HTTP request per row. Its handling is ordinary
logic:

```python
def escalate(row: models.SysTaskOpportunityApproval, old_row, logic_row):
    """Reassign to the backup, give them a new deadline, clear the action."""
    if row.action == 'escalate':
        row.assignee_id = backup_of(row.assignee_id)
        row.respond_by = now() + days(SysConfig.current().escalation_days)
        row.escalation_count += 1
        row.action = None
Rule.early_row_event(on_class=models.SysTaskOpportunityApproval, calling=escalate)
```

For queues, the action is a `Rule.state` action (`release`), so `Rule.state` applies the transition and its checks.

**Policy in code; no tables in the first version.** The declarations are code: in git, reviewed, listed in the
traceability report (name, schedule, what each calls). Each run is logged to `timer_logger` (below), which answers "did
it run?". Optional later, as operational add-ons: a `sys_timer_run` table (one row per run, queryable), and a
per-timer on/off switch and schedule override, so ops can pause a timer without a deploy.

**Logging: confirm a timer started, and see what it did.** Two levels, connected:

| Level | Where | Shows |
|---|---|---|
| **The run** | Its own logger, `timer_logger` (in `config/logging.yml`, next to `logic_logger`) | At startup, the mode and each timer found, with its schedule; per run, `Timer past_due_orders@2026-12-23T02:00:00: started (by ...)` ... each row's key and action, each failure with its reason ... `2 rows found, 2 done, 0 failed (0.1s)` |
| **What each action did** | The logic log (`logic_logger`), as for any transaction | The rules that fired for each row |

Not the same log: the run is about the timer, and the logic log is about one transaction. A separate logger can be
turned up or down on its own (a busy hourly timer should not flood the logic log). They are tied together by the
**run id**: the timer's transactions show `user=timer, run=<name>@<start time>` in the logic log.

**Done (LogicBank 1.36.3):** the logic log's phase lines show a context the caller supplies,
`LogicBank.activate(..., log_context=<function>)`. LogicBank stays unaware of security; it prints what the function
returns. `config/activate_logicbank.py` supplies the user and the request for API calls, and the timer runner sets a
context variable that the same function reads:

```text
Logic Phase:    ROW LOGIC    (session=0x1a2b, user=admin, request=PATCH /api/Customer/1)
Logic Phase:    ROW LOGIC    (session=0x1a2b, user=timer, run=past_due_orders@2026-12-23T02:00:00)
```

**Startup:** `config/server_setup.py` calls the runner, next to the Kafka consumer (`kafka_consumer.kafka_consumer(...)`),
which has the same shape: read config, log the mode, start in the background. The runner discovers the timers, reads
`TIMER_MODE`, and logs it:

| Mode | What runs the timers | For |
|---|---|---|
| `in_process` (default) | A background thread checks every minute and runs the timers that are due | Dev, demos, single-instance |
| `external` | No thread. An external scheduler (Kubernetes CronJob, GCP Cloud Scheduler) calls `POST /timers/run` | Production |
| `off` | Nothing | |

`POST /timers/run` runs every timer that is due (not in `external` mode); `POST /timers/run/<name>` runs one now
(tests, and the external scheduler).

**Design rules:**

1. **State is dates; a deadline timer only requests an action.** The policy (what "escalate" means) is in rules and
   events.
2. **An action is consumed in the same transaction.** The event does the work, records the result in durable columns,
   and clears the action. If it fails, the commit rolls back and the next run retries: an action cannot get stuck.
3. **Idempotent.** The condition reads only durable columns, which handling the action moves.
4. **A commit per row.** One failure does not roll back the run; a large scan is not loaded at once.
5. **A system identity** (`timer`) for the audit. The endpoints require authentication.
6. **One clock.** Timers, events and constraints read the time from one `now()` function.
7. **No new dependency.** A plain thread with a sleep loop is enough (APScheduler is not installed today).
8. **The in-process thread runs once per server.** Guard against Flask's debug reloader (it starts the app twice).
   A production server with several workers, or several replicas, would start one thread each: use `external` there.
9. **Clusters: the scheduler decides when.** In `external` mode, each timer is its own scheduler entry calling
   `POST /timers/run/<name>` (a server only remembers its own runs, so `POST /timers/run` is refused there).
   Overlapping runs are safe: each row is re-read with the condition and locked (`with_for_update(skip_locked=True)`)
   before its action is requested. Run ids carry the start time, and the host in `external` mode.

### A.4 Testing

"When 4 days pass" in the Gherkin is done by **back-dating the data**, not moving the clock: "shipped 31 days ago" is a
`date_shipped` 31 days in the past, and the test calls `POST /timers/run/<name>`, which runs against the real time. Dates the API does not let a client set
(e.g. a `respond_by` written by an event) are set in the database in the test's setup. A test clock (a test-only
endpoint that sets `now()`) is added only if a scenario cannot be expressed this way.

### A.5 Context engineering

**Done (Dec 23 2026), after the crm_approvals build:** new `docs/training/tasks_and_timers.md`; Task and Deadline rows
in `logic_patterns.md` (1.5), with "Absence of an event" narrowed to rows that may never be written; the same carve-out
in `logic_bank_api.md` (1.0.58) and the project CE's STEP 8 (3.97); the request-pattern columns scoped to integration
tables in `implement_requirements.md`; timer tests in `testing.md` (Step 1e); and the Docs `sys_` sentence. The list
below is what was asked for.

- Add **Approval** and **Timer / sweep** to `logic_patterns.md`, with their requirement signatures: "send to <role> for
  approval", "only once approved", "if not <done> within N days", "past due after N days", "expires after".
- A deadline becomes **a date column**: never a stored late / past-due flag, never a stored age or difference.
- Something that must **happen** when a date passes becomes a `DeadlineTimer` in `timers/` (or
  `timers/<process>/`), plus an event that handles the action. Never cron code or a thread.
- Something that must be **blocked** after a date passes becomes a constraint on the dates, with no sweep.
- The period (3 days, 30 days) is a SysConfig column.
- ad-libs.md lists each timer, what it calls, and its schedule.
- Task tables are named `sys_task_<process>`.
- **Update the `Sys*` rules in `implement_requirements.md`**, which today assume every `Sys*` table is an integration
  request: define `sys_` as system tables supporting a larger objective (config, transitions, integration requests,
  process tasks), and scope two rules to integration request tables only: the column checklist (`request TEXT`,
  `created_on TEXT`) and "Complex Inserts" ("NOT `Sys*` wrapper tables"). Otherwise the AI adds a meaningless
  `request` column to a task table, or avoids creating one.
- **Update the Docs too:** `Sample-Basic-States.md`, under "What the build creates for a state", says the `sys_` prefix
  marks "configuration, like `sys_config`: policy that the business edits as data, not daily transactions". Tasks are
  daily transactions, so widen it to the same definition: tables the system creates to support a larger objective
  (config, transitions, integration requests, process tasks), grouped at the end of the Admin App menu.

### A.6 Proof

**Step 0: logging, first.** The log is the debugging lifeline, and timers run in the background: without it, "did
not run", "ran and found nothing" and "ran and failed" look the same. Useful on its own, before any timer exists:
every transaction in the logic log shows who made it (a person, an agent, the API, a timer).

1. **LogicBank: print a context in the logic log.** `LogicBank.activate(..., log_context=<function>)`: an optional
   function LogicBank calls when it writes a transaction's `Logic Phase:` lines, and appends what it returns
   (`user=sam`, `user=timer, run=approval_timeout#42`). Without it, nothing changes. LogicBank stays unaware of
   security: it prints what the function gives it. A failing function never breaks the transaction.
2. **ApiLogicServer: supply the user.** `config/activate_logicbank.py` passes a function that returns the logged-in
   user of the current request (from the security token), and anything a context variable holds (the timer runner, an
   agent).
3. **The timer runner logs from its first line:** `timer_logger` (startup: mode and discovered timers; each run:
   start, rows, actions, failures, summary), `sys_timer_run`, and the run id in the context variable, so the logic log
   ties each transaction to its run.

Steps 1 and 2 are a LogicBank release and an ApiLogicServer version that requires it.

- **Order past due** on `basic_demo`: due date, past-due email, credit hold. Smallest proof of dates and actions.
- **Approval timeout** on `sample_crm`: one-person approval with escalation.
- **Team queue** (claim, release): after confirming how Behave tests log in as different users.

### A.7 Before we start

**Very little must be decided before work starts.** Each decision either has a default to trial with, or is not
needed until later. Trials in the order of A.6: (1) order past due, (2) approval with escalation, (3) team queue.

**Technical decisions:**

| Decision | Proposed | Needed before |
|---|---|---|
| Action: a real column (always empty at rest), or a transient attribute? | Real column: simplest for the engine to see a change | **Trial 1** |
| Timers: where they live and how they are found | Settled (A.3): `timers/` at the project root, declared in code, discovered like logic; `Timer` and `DeadlineTimer` are project template code for the trials, LogicBank / ApiLogicServer later if proven | **Trial 1** |
| `copy_row` like-named columns (A.2): a reminder, or a `copy_like_named=False` option? | Reminder: `initialize_target` sets every task column that shares a name with the source; add the option if it gets in the way | Trial 2 |
| Clock in production: server or database (`CURRENT_TIMESTAMP`)? | Server `now()` for the trials; the database clock avoids skew across replicas | Production |
| The user and timer run in the logic log (A.3, Logging) | Done: `LogicBank.activate(log_context=)`, LogicBank 1.36.3 | - |
| Schedule: in the declaration, or in data? | Settled (A.3): in the declaration (`every=`); a per-timer override and on/off switch in data are optional, later | - |
| A per-run row limit? | None until a large table needs one | Production |
| "Team queue" and "my work" views: generated per task table, or declared per project? | Buttons are not a question: the Admin App already has action buttons (`admin.yaml` `actions:` with `show_when` on the state, as in `basic_demo_states`), so Claim / Release / Approve / Reject are actions on the task. For the views, tests use the API meanwhile | Trial 3 (and for demos) |

**Checks** (facts to find out, not decisions):

- **Logging in as different users in Behave tests** (Joe, Ann, Sam): the decide and claim checks need the current
  user. Needed before trial 2.
- **WS-HumanTask details in Appendix B:** check against the spec before the doc goes out.

**To-dos:**

- **Before a blind run** (the AI builds it from the section 4 requirements): the context engineering in A.5 (the
  Approval and Sweep patterns, the `sys_task_<process>` naming, the `Sys*` rules scoped to integration tables).

**Later, not technical:**

- Section 6, the reviewer questions: best asked with the first trial's results in hand.
- Reopening an approval when a decided value changes (A.2a): a requirement to ask about.
- **Timer health (remember, not part of this work).** "Am I up" is the cluster's job (liveness / readiness probes).
  But an `in_process` timer thread can die while the server still answers: the health check could report the last run
  per timer (from `sys_timer_run`) and fail when one is overdue. Optionally, a timer pinging an external monitor (a
  dead man's switch).
- **Business days and holidays.** "3 days" will become "3 business days". Probably a calendar table and a
  `business_days_after()` function; out of scope for the first trials, but expect a reviewer to ask.

**Stop rule:** if a trial needs any new engine piece besides timers, stop and reconsider before building it. Light
workflow stays light only if it is patterns plus one small feature.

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
