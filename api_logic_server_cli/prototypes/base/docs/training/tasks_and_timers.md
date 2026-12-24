---
title: Tasks and Timers - approvals, team queues, and deadlines
version: 1.3 (Dec 23 2026) - DeadlineTimer example: description= (business terms, shown in the log), required in generated timers. 1.2: New section 5, "Walkthrough": the build writes docs/requirements/<process>/walkthrough.md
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
| "Only the holder can approve or reject" | A constraint, `when_condition` the decision actions: `row.claimed_by == Security.current_user_name()` |
| "Reject requires a comment" | `Rule.required(on=Task, columns=[decision_comment], when=reject)` |
| Decision record and snapshot at close | Formulas with `when_condition` the decision; read the subject inside a call (`str(...)`, `Decimal(...)`) so a later change to the subject does not rewrite it |
| The decision's effect on the subject ("Approve marks it Approved") | An event on the task, `when_condition` the decision, that **requests the subject's action** (`logic_row.user_row_update`, set the subject's action attribute, `update(reason=...)`), so the subject's own `Rule.state` and constraints check it. A constraint on the subject rejects that action unless it is nested (`logic_row.nest_level > 0`): it is decided on the task, not by a direct PATCH |
| "Cannot be paid until approved" | A transition on the subject's state (Mark Paid only from Approved) |
| Emails | Insert a `SysEmail` row (request pattern) from an event; its address and text are formulas on `SysEmail`. Email is **optional**: people who work from the task list need none; occasional approvers and every escalation get one |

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

**Write it as a script a person follows**, one numbered step per hand-off, in Admin App terms (never an API call):

```markdown
# Try the approval process

Passwords are all `p`. Start the server first (F5, or `python api_logic_server_run.py`).

1. **sam (sales): invoice a deal.** Open Opportunities, "Acme renewal" (id 8), press **Invoice**.
   You'll see: Billing Status Invoiced, and a new row under Approval Tasks, Queued, Respond By 3 days from now.
2. **joe (approver): take it.** Log in as joe. Open Approval Tasks, filter Task Status = Queued. Open task 8, **Claim**.
   You'll see: Claimed By joe. (Log in as ann and try Claim: "already claimed by joe".)
3. **joe: approve it.** Press **Approve**. You'll see: task Approved; the opportunity's Billing Status Approved; an
   email to sam in Sys Email.
4. **Reject instead** (another deal): ...
5. **Nobody decides in time.** Ask the AI: "simulate a missed deadline", and pick a Queued or Claimed task. Or:
   `curl -X POST "http://localhost:5656/timers/debug/approval_escalation?key=<task id>"` (log in first).
   You'll see, as pat: the task assigned to you, with a new Respond By, and an email to pat in Sys Email.
```

- Each step: **who** (log in as, in bold), **what** to do (page, row, button), **You'll see** (what changes, or the
  message, quoted as the app shows it). Name a step after what the person is doing, not after the rule.
- Cover each requirement of the process at least once, the rejected paths too (a second claim, Reject without a
  comment, Mark Paid before approval).
- The deadline step always points to "simulate a missed deadline" and the debug curl: nobody waits 3 days.
- End with "What did this show?": two or three lines naming the rules at work (the task was created by a rule, the
  decision passed to the opportunity, the timer only requested the action).

**Check it before you finish:** start the server, copy `database/db.sqlite`, do each step through the API as its user
(the same request the button sends), and confirm each You'll see. Fix the text where it is wrong; never write what you
have not seen. Then restore the database copy, so the seed rows the walkthrough names are as it says.

