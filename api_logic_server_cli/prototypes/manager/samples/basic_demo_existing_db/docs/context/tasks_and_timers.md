---
title: Tasks and Timers - approvals, team queues, and deadlines
version: 1.9 (Dec 31 2026) - Section 1: "only the <role> can approve" is a Task, even with no queue named: the test is who presses the button, not whether the word "queue" appears. From a blind CRM build that found the old wording unclear.
  1.8 (Dec 27 2026) - Guard 8 also locks the child rows (`items_locked_after_submit`): the total alone let 3 Gadgets become 5 Widgets, 450 either way. Guard 9 also covers who placed the subject, not only who submitted it. Error messages: plain names, no `models.`. Do not alias model classes in a logic file (the traceability report cannot match the rules, and one build's late search-and-replace put `models.` in every message). All from the first fresh build with 1.7.
  1.7 (Dec 27 2026) - Guards 8-11, built even when the requirements do not mention them, each logged as an ad-lib: locked after Submit, not your own request, the task's record kept, only an admin changes the controls. From a tester of basic_demo_process: an Order submitted at 300 and raised to 1,350 shipped with no approval; anyone could raise the threshold, rewrite a decision, or approve their own Order. The prompt said nothing about these, and users should not have to know to ask.
  1.6 (Dec 23 2026) - New section 6, "Guide me through the walkthrough": the AI conducts walkthrough.md one step per turn (you are here, how, what you'll see), stops for questions and "next", and checks each step in the database before moving on.
  1.5 (Dec 23 2026) - Section 5, the walkthrough: orientation first (who's who, start, an orientation line, the steps beside a diagram of the hand-offs), one item followed through, each step's How / You'll see / Refused, and the routed action, the claim and the timer explained where they first happen. From refining the basic_demo_process walkthrough with a first-time reader.
  1.4 (Dec 23 2026) - Section 1, "Guards: the closing check": seven guards every task table needs, each a one-line constraint, run as a check before the build is done (a blind basic_demo_process rebuild had six of seven: a client could POST a stray approval task). "Only the holder" reads logic_row.old_row.claimed_by (Release clears it before the check runs).
  1.3: DeadlineTimer example: description= (business terms, shown in the log), required in generated timers. 1.2: New section 5, "Walkthrough": the build writes docs/requirements/<process>/walkthrough.md
  for a process with tasks or timers (who logs in, what they do, what they see), checked against the running server.
  1.1: Tests use the timer debug service (POST /timers/debug/<timer>?key=<id>); new section 3,
  "Simulate a missed deadline" (the CE trigger). 1.0: first version, from the crm_approvals build
used_by: logic_patterns.md (Task, Deadline, Absence of an event), logic_bank_api.md ("Absence of an Event")
see_also: timers/readme.md (the timer framework: modes, logging, clusters)
---

# Tasks and Timers

Two patterns that work together:

- **Task**: work assigned to a person or a team, who must act on it (approve, review, decide). A row per piece of
  work, which people claim and decide, and which records who did what.
- **Deadline**: something must happen when a date passes with nobody acting (escalate, remind, notify). A date
  column, plus a `DeadlineTimer` that requests an action.

Neither needs a workflow engine. A task is a table with `Rule.state`; a deadline is a date and a timer. The policy
stays in rules, so it holds on every path (the Admin App, the API, an agent, a message).

&nbsp;

## 1. Task

**Recognize it:** "sent to <role or team> for approval", "goes to finance for review", "the manager must sign off",
"assigned to", "approvers work from a queue", "escalate if not approved". It is a Task, not plain States, when the
work goes to **someone other than the person editing the row**, or to a **team**, or has a **deadline**.

Plain States is enough when the same person or role just presses a button on the row itself ("Submit", "Ship").
Use a Task when the requirement implies a queue, an assignee, a decision record, or escalation.

**The test is who presses the button.** If a decision on the row is reserved for a **different role** from the one
that works the row ("Approve, by the approver role only", "only finance can release it", "a manager signs off"), it is
a Task, even when the requirement names no queue or deadline: the approvers need to find what is waiting for them, and
the decision needs its own record (who, when, the comment). Same role, own row ("the rep marks it Won"): plain States.

| Requirement | Task or States |
|---|---|
| "The rep marks the opportunity Won" | States: same person, own row |
| "Approve, by the approver role only" | Task: a different role decides |
| "Goes to the warehouse team to ship" | Task: a team works from a queue |
| "Submit sends it for approval; escalate after 2 days" | Task, with a deadline |

### Schema (Phase 1, on the DDL list)

- **Table `sys_task_<process>`**, eg `sys_task_opportunity_approval` (class `SysTaskOpportunityApproval`). The
  `sys_` prefix marks tables the system creates for a larger objective (config, transitions, integration requests,
  process tasks), not business domain objects; they sort after the domain tables. A task table is **not** an
  integration request table: it does **not** get the request pattern's `request` column.
- **Foreign key to its subject** (`opportunity_id`, NOT NULL): the Admin App then shows the task on the subject, and
  the subject on the task, with no URL needed.
- **Task state**: a `task_status` column under `Rule.state` (states Queued, Claimed, and one per decision, eg
  Approved, Rejected), with the action attribute `task_action` (not stored). If a project has several task tables
  with the same life cycle, they may share one state and transition table.
- **Who holds it**: `claimed_by`, `claimed_on`.
- **Deadline**: `respond_by` (a date, never a stored "late" flag or an age; see section 2).
- **Audit and snapshots**: who and why it was created (`created_by`, `created_on`, `reason`); the subject's key
  values when it was created (`created_<col>`) and when it was decided (`decided_<col>`, `decided_by`,
  `decided_on`, `decision_comment`). Snapshot only the few values the decision depends on (state, amount).
- **Escalation**, if required: `escalated_on`; the escalation target is a `sys_config` column (a constant).

The subject keeps its **business state** (eg `billing_status`: Invoiced, Approved, Paid), which other rules read. The
task's state is about the **work** (Queued, Claimed, decided). Never let a task status stand in for the subject's.

### Rules

| Requirement | Construct |
|---|---|
| "When an opportunity is invoiced, it goes to the approver team" | An event on the subject, `when_condition` the triggering state, inserts the task (`logic_row.new_logic_row`, linked to the subject, `reason` set). `RuleExtension.copy_row` also works; set every like-named column in `initialize_target` |
| Created by, created on, Respond By | Formulas with `when_condition` insert (`Security.current_user_name()`, `now()`, `now() + days` from `sys_config`) |
| Snapshot at creation | `Rule.copy` from the subject |
| Claim / Release, "only one can hold it" | Transitions: Claim only from Queued, Release back to Queued. `claimed_by` = the current user on claim (a formula, `when_condition` the action); a constraint that the user has the approving role |
| "Only the holder can approve or reject" | A constraint, `when_condition` the decision actions and release: `logic_row.old_row.claimed_by == Security.current_user_name()`. Read the OLD holder: Release clears `claimed_by` in a formula, and formulas run before constraints, so `row.claimed_by` is already empty and Release is always rejected |
| "Reject requires a comment" | `Rule.required(on=Task, columns=[decision_comment], when=reject)` |
| Decision record and snapshot at close | Formulas with `when_condition` the decision; read the subject inside a call (`str(...)`, `Decimal(...)`) so a later change to the subject does not rewrite it |
| The decision's effect on the subject ("Approve marks it Approved") | An event on the task, `when_condition` the decision, that **requests the subject's action** (`logic_row.user_row_update`, set the subject's action attribute, `update(reason=...)`), so the subject's own `Rule.state` and constraints check it. A constraint on the subject rejects that action unless it is nested (`logic_row.nest_level > 0`): it is decided on the task, not by a direct PATCH |
| "Cannot be paid until approved" | A transition on the subject's state (Mark Paid only from Approved) |
| A decision that inserts rows (the next task, a `sys_outbox` or `SysEmail` row) | The deciding roles need **insert** access to those tables in `security/declare_security.py`, not only update on the task: the decision is their transaction. Without it, Approve fails with a grant error |
| Emails | Insert a `SysEmail` row (request pattern) from an event; its address and text are formulas on `SysEmail`. Email is **optional**: people who work from the task list need none; occasional approvers and every escalation get one |

### Guards: the closing check

A task is the record of who decided what. Each way around the process is a hole that no test finds by itself (the
tests use the buttons), so every task table gets these guards. Each is one constraint (names are suggestions; the
check is by what the constraint does):

| # | Guard | Constraint on | Form |
|---|---|---|---|
| 1 | Tasks are created by the rules, not posted directly | the task | `as_condition=lambda row, logic_row: not logic_row.is_inserted() or logic_row.nest_level > 0` (`created_by_rule`) |
| 2 | Only the task's team can claim it | the task | `when_condition` claim: `Security.current_user_has_role(row.assigned_role)` (`claim_by_team`) |
| 3 | Only the holder can decide or release | the task | `when_condition` the decisions and release: `logic_row.old_row.claimed_by == Security.current_user_name()` (`act_by_holder`) |
| 4 | Who holds it, the team and Respond By change only by actions | the task | `logic_row.is_inserted() or row.task_action in (...) or not logic_row.are_attributes_changed([claimed_by, assigned_role, respond_by])` (`holder_by_action`) |
| 5 | Escalation only by the timer | the task | `when_condition` escalate: `timer_context.get() is not None` (`escalate_by_timer`), if there is escalation |
| 6 | Withdraw only by the subject's cancel | the task | `when_condition` withdraw: `logic_row.nest_level > 0` (`withdraw_on_cancel`), if the subject can be cancelled |
| 7 | The subject's decision is made on the task, not by a PATCH of the subject | the subject | `when_condition` the subject's decision actions: `logic_row.nest_level > 0` (`decided_on_task`) |
| 8 | What was submitted cannot change afterwards: the values the decision depends on (the ones snapshotted), and the subject's parents (eg its customer) | the subject | `logic_row.is_inserted() or logic_row.old_row.order_status == 'Started' or not logic_row.are_attributes_changed([models.Order.amount_total, models.Order.customer_id])` (`locked_after_submit`). The total covers a changed quantity or price, and an added, deleted or moved Item, **but not a swap for the same total** (3 Gadgets to 5 Widgets, 450 either way). So also lock the child rows, on the child (eg Item): `logic_row.is_inserted() or row.order.order_status == 'Started' or not logic_row.are_attributes_changed([models.Item.product_id, models.Item.quantity, models.Item.order_id])` (`items_locked_after_submit`), and include the child count (`item_count`), if there is one, in the first constraint |
| 9 | You cannot approve your own request | the approval task | `when_condition` claim: `row.created_by != Security.current_user_name()` (`not_own_request`). The task's `created_by` is whoever submitted; if one person can enter the subject and another submit it, also record who entered it (`Order.created_by`: a formula on insert, and a constraint that it never changes) and check both: `Security.current_user_name() not in (row.created_by, row.order.created_by)`. Approval and review tasks only, not work tasks (eg fulfillment) |
| 10 | The task's record is kept: who asked and for what, who decided, when and why | the task | Three constraints, each `logic_row.is_inserted() or ...`: `created_*`, `reason` and the subject's key never change (`request_record_kept`; without it, editing `created_by` gets around #9); `decided_*` change only when `row.task_action` is a decision (`decision_by_action`); `decision_comment` changes only when `logic_row.old_row.task_status == 'Claimed'` and `logic_row.old_row.claimed_by == Security.current_user_name()` (`comment_by_holder`) |
| 11 | Only an admin changes the controls | `sys_config`, each state and transition table, and each limit the rules check (eg `Customer.credit_limit`) | `by_admin()`, below. For a limit column: `by_admin() or not (logic_row.is_inserted() or logic_row.are_attributes_changed([models.Customer.credit_limit]))`, so the rules can still adjust the row's other columns (eg `balance`) (`controls_by_admin`) |

```python
from flask import has_request_context

def by_admin() -> bool:
    """ an admin is signed in, or there is no request (our own code: a seed script, a timer, a consumer) """
    return not has_request_context() or any(Security.current_user_has_role(r) for r in ADMIN_ROLES)
```

`ADMIN_ROLES`: read the project's admin role(s) from `security/declare_security.py` and its users, never assume the
name. In the default SQL users, `admin` has the role `sa`, not `admin`. Write #11 as one constraint per table, with
`models.<Class>` written out. Use rules for it, not only grants: a user's roles add up, so one leftover broad role
(sam has `manager` in basic_demo) gets around a tighter grant.

**In every logic file, write `models.<Class>` out in rules, never a local alias** (`Task = models.SysTaskOrderApproval`): the
traceability report matches rules to the test log by class name. **In error messages, the reverse:** the user reads them, so
`"Task {row.id}: ..."` and `"Order {row.id} is ..."`, never `models.`.

**Build 8-11 even when the requirements do not mention them.** The person writing an approval requirement rarely
thinks of these, and a gap here means unapproved work goes out. This is the one exception to "never ad-lib business
logic" (implement_requirements.md, rule 8): these protect the process, they do not decide the business.

- **If the requirements say otherwise, they win** (eg "managers may approve their own orders under 500"; "a change after
  approval goes back for approval").
- **Log each one in ad-libs.md:** what was assumed, and how to change it. #8 and #9 are 🔴 (companies differ), #10 and
  #11 are 🟡.
- **No security in the project:** #9, #10 (the comment) and #11 need a signed-in user, as #2 and #3 do. Leave them out, with one 🔴
  ad-lib naming what is not protected.

**Run it before the build is done**, as a check against the finished logic files, not from memory: for each
`sys_task_` table, list the constraint (file:line) for each guard. A guard with no constraint is written now; one
left out on purpose is a 🔴 ad-lib with the reason. Add a scenario for #1 (a direct POST of a task is rejected),
#7 (a PATCH of the subject's decision is rejected), and each of #8-#11 (try to get around it, and check the refusal).
Tests that create a row with a limit (eg a Customer) sign in as an admin for that step.
REAL CASE (basic_demo_process blind rebuild, Dec 2026): guards 2-7 were built, under other names; #1 was not, so any
client could POST an approval task for an Order that was never submitted. All 41 scenarios passed.

**Actions and buttons** come from `Rule.state` as usual: action methods (`claim`, `release`, `approve`, `reject`) in
`database/customize_models.py`, buttons in `admin.yaml` with `show_when` on `task_status`.

**Team queue and My Work** are filters on the task table (Queued; claimed by me). The Admin App's list filters
serve; dedicated views are optional.

&nbsp;

## 2. Deadline (Timers)

**Recognize it:** "if not decided within 3 days, escalate", "past due 30 days after it ships", "remind them after 2
days", "expires after a year", "if unpaid by the due date, email the customer". Something must **happen** when a
date passes and nobody acts.

**Store dates, never late flags or ages.** The deadline is a date column (`respond_by`, `due_by`), set by a formula
when the clock starts (`date_shipped + 30 days`). "Late" is `deadline < now()`, computed when needed. Never store a
"past due" flag, an age, or "days late": a stored difference is wrong tomorrow. The period is a `sys_config` column.

**Three needs, only one needs a timer:**

| Need | Construct | Timer? |
|---|---|---|
| Show or list late items | A filter on the dates | No |
| Block an action ("no new orders while one is past due") | A constraint on the dates, checked at commit | No |
| Make something happen when the date passes (escalate, notify) | A `DeadlineTimer` requests an action; an event does the work | **Yes** |

**The timer**, a file in `timers/` (or `timers/<process>/`), found at startup like logic:

```python
from database import models
from timers.system.deadline_timer import DeadlineTimer

Task = models.SysTaskOpportunityApproval

def declare_timers():
    """ If a task is not decided by its Respond By date, it is escalated (logic/logic_discovery/.../escalation.py). """
    DeadlineTimer(name="approval_escalation", every="1h",
                  table=Task, deadline="respond_by",
                  condition=lambda q: q.filter(Task.task_status.in_(['Queued', 'Claimed']), Task.escalated_on == None),
                  action="escalate", action_attribute="task_action",
                  description="Approvals not decided by their Respond By date: escalate to the escalation approver")
```

- `description` is **required in generated timers**: which rows, and what happens, in the requirement's words (not
  column names). The log shows it at startup and on every run.

- `condition` reads **only durable columns** that handling the action changes (`escalated_on`, a new `respond_by`,
  `past_due_notified_on`), so a second run finds nothing new.
- `action_attribute`: the row's action attribute (default `action`; for a `Rule.state` table, its action attribute).
- `every`: how often it runs ("1h", "1d"). It is a check interval, not the deadline.

**The action's handling is ordinary logic** (an event or formulas, `when_condition` the action): do the work,
record it in durable columns, and (for a plain action column) clear the action. With `Rule.state`, the action is a
transition (eg escalate: Queued or Claimed to Claimed by the escalation approver).

- Repeated escalation: move the deadline forward (a new `respond_by`) instead of setting `escalated_on`; the timer
  then finds it again if it is missed again. Once only: set `escalated_on` and filter on it.
- To stop a user requesting the timer's action by hand: a constraint, `when_condition` the action,
  `as_condition=lambda row: timer_context.get() is not None` (`from timers.system.timer import timer_context`).

**The one clock:** use `now()` and `today()` from `timers.system.timer` in timers, formulas, events and constraints.

**Never** write a thread, a cron job or a polling loop for a deadline: that is what the timer framework is.

**In ad-libs.md**, list each timer as a 🟡 FYI: its file, name, schedule, the deadline and condition, and the action
it requests. Flag as 🔴 any choice the requirement did not make: the schedule (`every`), escalating once or
repeatedly, and whether a user may request the timer's action by hand.

### Tests

"When 4 days pass" is done by **back-dating the data**, not moving the clock. Use the timer debug service
(`timers/readme.md`, "Testing a deadline"): create the row as a user would (invoice the opportunity, so its task
exists), then `POST /timers/debug/<timer>?key=<id>`. It sets that row's deadline to just past (a direct UPDATE, so a
derived or guarded date such as `respond_by` needs no workaround), runs the timer on that row only, and returns the
outcome and the row after. Check what the action did (the new state, the new deadline, the email row). Call it again
to show it acts once: the second call is refused (409, the row no longer meets the condition).

```gherkin
Scenario: An approval not decided in time is escalated
  Given an opportunity invoiced by sam, with its approval task Queued
  When its Respond By passes and the escalation timer runs
  Then the task is escalated to pat, with a new Respond By 3 days later
  And an email to pat is queued
```

The `When` step is the one POST. A test for "the hold applies before the timer has run" needs no timer call at all.

&nbsp;

## 3. Simulate a missed deadline (for a person trying the system)

Trigger: "simulate a missed deadline", "what happens if nobody approves", "test the escalation", "show me a timer
work". The user wants to SEE the outcome in the Admin App, not read a test result. Work from what the project
declares; do not assume (each project's timers, tables and people differ):

```
STEP 1: Read the declarations in timers/ (not timers/system/). One DeadlineTimer: use it. Several: list them, with
        what each does in a phrase ("escalate approvals not decided by Respond By"), and ask which.
STEP 2: Start the server if none is running (and say so). Check APILOGICPROJECT_TIMER_DEBUG is true in
        config/default.env; if not, say that it must be, for development only, and stop.
STEP 3: GET /timers/debug/<timer> (log in first when security is on; any user with access to the table).
        No rows: say so, and say how to make one ("invoice an opportunity: that creates its approval task"),
        or offer to make one through the API. Rows: list them in business terms (task 4, opportunity "Acme
        renewal", Queued, Respond By Dec 26) and ask which one. Do not pick for the user.
STEP 4: Tell the user, in one line, that this changes the data and that the first time saves the database as
        database/db_before_timer_debug.sqlite. Then POST /timers/debug/<timer>?key=<id>.
STEP 5: Read what the action did: the response's row_after, and the rules and events that handle the action (the
        event or formulas on the action, any SysEmail insert), so you can name WHO is affected and WHAT changed.
STEP 6: Finish with what to look at, as a person would: who to log in as (a user from security, with password),
        which Admin App page, which row, and what they will see. For example:
            "Done. Log in as pat (password p) and open Approval Tasks: task 4 is now escalated to you, with Respond By
             Dec 29. The email to pat is in Sys Email. Log in as joe: task 4 is no longer in the team queue."
        Name only what you checked in STEP 5. Offer to restore the saved database.
```

Never back-date by editing rows yourself, and never run the timer for every row: the debug service changes one row
and runs the timer on it alone.

&nbsp;

## 4. Absence of an event, revisited

A deadline on a row that **exists** (a task's `respond_by`, an order's `due_by`) is a Deadline: implement it with a
timer. The blocking question in logic_bank_api.md ("Absence of an Event") remains for a row that is **expected but
never written** (a no-show: no Attendance row at all). There, a `Timer` or `DeadlineTimer` over the row that does
exist (the class schedule, its end time) is one of the options to list for the user; do not choose it unasked.

&nbsp;

## 5. Walkthrough (the build writes it)

A process with tasks or timers is hard to try from the Admin App alone: several people act in turn, and the deadline
part needs time to pass. So the build writes `docs/requirements/<process>/walkthrough.md` for each process that applied
the Task or Deadline pattern, and links it from the readme's TL;DR ("Try it: docs/requirements/<process>/walkthrough.md").
No tasks and no timers: no walkthrough.

**Read first:** the process's requirements.md, its logic files (the actions and what each does), `timers/`, the users
and roles (`security/`, the seed of the authentication database), the seed data, and `ui/admin/admin.yaml` (page labels,
`actions:` buttons). Use rows that EXIST in the seed, by id and a name a person recognizes.

**Orientation is everything.** A person who is lost after one step gives up. So the walkthrough is a story a person
follows, with a map: who they are, where they are, what to press, what they will see. Write it in this order
(an example: samples/basic_demo_process, docs/requirements/order_to_cash/walkthrough.md, built and refined with a
first-time user, Dec 2026; a blind build or a test run does not read it, this recipe is enough):

1. **Who's who:** a table of the users (from the seed), their role, and what they do. Passwords.
2. **Start:** F5 or `python api_logic_server_run.py`, http://localhost:5656, log out to switch people, and the queue
   pages by their Admin App names (left menu).
3. **Orientation line:** which steps are the pattern (the first action and the first claim), which add one new idea
   (one process handing work to another; the timer), and which repeat the pattern with the refusals.
4. **The steps beside a diagram of the hand-offs** (the diagram stays in view while the person scrolls):
   - one box per place work waits: the document, each queue, the escalation target. Each box names who works there
     and the numbers of its steps (`Approval queue<br>joe, ann<br>2 · 3 · 4`); end states as rounded boxes
   - the arrows are the actions, labeled as their buttons (`Submit, over 1,000`); the timer's arrow says so
     (`Escalate: timer, 2 days`). `flowchart TD`, short labels
   - layout: a flex row, the steps `flex: 3; min-width: 22em`, the diagram `flex: 2; min-width: 18em; position: sticky;
     top: 4em` (see the reference). On a narrow pane it stacks
5. **What did this show?**: two or three lines. The process is built from two primitives, actions (transition rows
   route each one and allow it only from the right state) and a timer (it requests an action when a deadline passes);
   the tasks were created by rules; a decision on a task requested the document's own action.

**Each step:**

```markdown
2. **Approval queue: joe claims sam's task.** <one sentence: what this step means>

    - How: log in as **joe**, open **SysTaskOrderApproval**, open task 4, press **Claim**.
    - You'll see: Task Status Claimed, Claimed By joe.
    - *Refused:* before joe claims, **wes** tries Claim: "Task 4 is for the sales_manager team".
```

- The heading starts with the step's **box on the diagram**, then the person and what they do (not the rule's name).
- **How:** who to log in as (bold), the page (its Admin App name), the row (id, and a name a person recognizes),
  the button. Never an API call, except for a refusal that only the API can reach (say so).
- **You'll see:** what changed, and the new rows (with their ids), or the message quoted as the app shows it.
- ***Refused:*** each guard as a sub-dot, under the step where it can be tried, so the main path reads first. Try it
  in the state where it is the one that fires: a wrong-team Claim must come before the holder claims, or the person
  sees "already Claimed" instead.
- Detail where the idea is new: the pattern steps and the timer step get full How / You'll see; the repeats get a line.

**Follow one item through.** The document the person creates in step 1 is the one claimed in step 2 and decided in
step 3 (its ids are the next ones after the seed: check them). A story about one Order is easy to follow; a story that
switches to a seeded row each step is not. Seeded rows are for what needs time (a task already past its deadline) or a
second case (a reject, a release).

**Explain three things where they first happen:**
- **The routed action** (the first action with more than one transition row): show those rows, and say the transitions
  do two jobs: they route the work (the condition picks the row), and they allow an action only from the current state.
- **The claim:** a team shares one queue; claiming is how one person takes a task; it is theirs until they decide or
  release it.
- **The timer:** nobody pressed a button. One sentence on how it works (what it reads, how often, the action it requests;
  the rules do the rest), then see it: seed one task already past its deadline, so the timer escalated it a minute after
  the server started. Then the simulate step: "simulate a missed deadline" in the IDE's AI chat (or the debug curl) on a
  task nobody claimed. Nobody waits 2 days.

Cover each requirement of the process at least once, the rejected paths too (a second claim, Reject without a comment).

**Check it before you finish:** start the server (if port 5656 is taken, by the user's own server for example, use `--port 5657 --swagger_port 5657`; never stop theirs), copy `database/db.sqlite`, do each step through the API as its user
(the same request the button sends), and confirm each You'll see. Fix the text where it is wrong; never write what you
have not seen. Then restore the database copy, so the seed rows the walkthrough names are as it says.

&nbsp;

## 6. Guide me through the walkthrough (the AI conducts it)

The walkthrough is a script; you conduct it. **One step per turn, then stop**: the person does it, looks, asks, and says
"next". That pause, for questions and confirmation, is the point: a person reading a long page alone gets lost; a person
taking one step with a guide does not. Lessons from the basic_demo tutor (tutor.md) apply: you drive, no menus, short turns.

**Start:**
1. Find the walkthrough: `docs/requirements/*/walkthrough.md`. Several: ask which. Read it COMPLETELY, silently, and make a
   todo list with one item per step.
2. Is the server running? (`curl -s -o /dev/null -w '%{http_code}' http://localhost:5656/api/`.) If not, ask the person to
   start it (F5), and wait. Never start or stop their server.
3. The walkthrough's ids assume a freshly seeded database. If it is not (compare a row the walkthrough names), say so, and
   offer the reset it gives ("stop the server, copy database/db_seeded.sqlite over database/db.sqlite"); they do it.
4. Open with three lines: what they will see (the walkthrough's opening sentence), who's who (point to the table), and
   that you will go one step at a time ("type next when you're ready, or ask anything").

**Each step, one turn:**
- First line: **"Step N of M: <box>"**, the box on the diagram (you are here).
- Who to log in as, what to open, what to press: the step's How, in your words, a few lines.
- What they should see.
- Then stop: "Type next, or ask a question." Nothing else in the turn.

**When they say next, check it before moving on.** Read the database (`sqlite3 database/db.sqlite`, SELECT only) or
`logs/als.log` / `logs/timers.log` for what the step changed: "task 4 is Claimed by joe: good." If it is not there, say
what you see and help ("task 4 is still Queued: were you logged in as joe?"). Move on only when it is there, or they say
skip.

**Refusals:** after the main action of a step, offer its *Refused* sub-dot once: "Want to try a refusal? Log in as ann
and press Claim." If yes, check that nothing changed, and name the rule that stopped it.

**Questions:** answer briefly (a few lines; point to the rule, file:line, when it helps), then return: "Back to step 3: ...".
A deep question: offer to come back to it at the end.

**The timer steps:** you may do the simulate step yourself (tasks_and_timers.md, section 3; it saves the database first),
since that is what the walkthrough asks the person to ask you. Then send them to look: "log in as pat".

**Never** click for them or change data for them (except the simulate step): seeing it happen is the point. **Never**
skip ahead because a step seems obvious.

**End:** the walkthrough's "What did this show?", in two or three lines of your own, then offer the questions you
parked, and where to read more (the readme's "The rules", the Process and Timer pages).
