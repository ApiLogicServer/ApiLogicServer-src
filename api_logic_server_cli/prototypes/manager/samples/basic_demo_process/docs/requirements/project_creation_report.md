# Project Creation Report

This project was created by `genai-logic create`.

- **Project name:** basic_demo_process
- **Database:** `sqlite:///samples/dbs/basic_demo.sqlite`
- **Created:** December 27, 2026 22:20:51

## Build

The steps of *Create a system*, as in Docs "Building from Requirements". The path this build took is highlighted;
a step it did not run is greyed.

```mermaid
flowchart TD
  Req([Your requirements]) --> Start{Where you start}
  Start -->|An idea, no database| Starter[Create the project<br>from a starter database]
  Start -->|An existing database| FromDB[Create the project<br>from your database]
  Starter --> Ask
  FromDB --> Ask
  Ask[Ask about the decisions<br>that shape it] --> Model{Data model}
  Model -->|No database| Design[Design every table]
  Model -->|Your database| Add[Add only what the<br>requirements need]
  Design --> Derived
  Add --> Derived
  Derived[Add the derived columns<br>the rules fill] --> Rules
  Rules[Write the rules,<br>one file per requirement] --> Seed[Load sample data,<br>if no database]
  Seed --> Check[Smoke-test the rules]
  Check --> Guesses[List the guesses]
  Guesses --> Summary[Write the summary<br>and walkthrough]
  Summary --> Tests[Tests and traceability]
  classDef taken fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px
  classDef skipped fill:#eeeeee,stroke:#9e9e9e,color:#9e9e9e,stroke-dasharray:4
  %% BUILD PATH: the AI build adds the steps it ran to "taken", and the ones it did not run to "skipped"
  class Req,Start,FromDB,Model,Add,Derived,Rules,Seed,Check,Guesses,Summary,Tests taken
  class Starter,Ask,Design skipped
```

### Where you start
From your database, `samples/dbs/basic_demo.sqlite`, with the requirements in
`samples/requirements/basic_demo_process/create_script.md` (copied verbatim to
[project_creation_prompt.md](project_creation_prompt.md)). Built 2026-12-27, 22:20 to 22:42, by claude-opus-5-5
(Claude Code). `genai-logic create --project_name=basic_demo_process --db_url=sqlite:///samples/dbs/basic_demo.sqlite`,
then `genai-logic add-auth --provider-type=sql`, with users and roles added to `database/authentication_db.sqlite`.

### Ask about the decisions that shape it
Not run: full speed ahead. Every guess is in [ad-libs.md](ad-libs.md).

### Data model
Added only what the process needs, in one DDL script on `database/db.sqlite`, then
`genai-logic rebuild-from-database --db_url=sqlite:///database/db.sqlite`:
- `sys_config`: the approval threshold, the respond and escalation days, the three team roles.
- The Order's `order_status` is a foreign key to `sys_order_state`, under `Rule.state` with `sys_order_transition`
  (the order table was recreated for the foreign key).
- Two task tables, `sys_task_order_approval` and `sys_task_order_fulfillment`, each with its own state and
  transition tables.
- `sys_outbox`, for the deferred Kafka send.

### Add the derived columns
`order.item_count` (a count of the Items), for the empty-order check. The Check Credit columns (balance,
amount_total, amount, unit_price) were in the database already. The tasks' who-and-when columns (created_by,
claimed_by, decided_by and their times) are filled by formulas, in the same DDL.

### Write the rules
72 rules in 4 logic files under `logic/logic_discovery/order_to_cash/` (check credit, order approval, order
fulfillment, app integration), plus the admin-only controls in `logic/logic_discovery/system/controls_by_admin.py`.
An escalation timer in `timers/`. The 11 task guards of `docs/context/tasks_and_timers.md` are all written.

### Load sample data, if no database
Taken: the requirements ask for orders in every state, for the work queues. `python
database/test_data/seed_order_to_cash.py` (server running, so the seed goes through the rules), one back-dating
UPDATE for the escalation, saved as `database/db_seeded.sqlite`.

### Smoke-test the rules
Done as the walkthrough check: each step of the walkthrough tried against the running server, as each user, before
the tests below.

### List the guesses
[ad-libs.md](ad-libs.md): 10 to review, with the Patterns recognized table and the check of all 11 task guards.

### Write the summary and walkthrough
The README TL;DR, and [order_to_cash/walkthrough.md](order_to_cash/walkthrough.md): who logs in, what they do, and
what they see in each queue.

### Tests and traceability
`python docs/generators/logic_diagram_gv.py --each`; `python behave_run.py --outfile=logs/behave.log`; `python
requirements_traceability_report.py run`: 61 scenarios pass, all 4 requirements implemented and tested
([Requirements Traceability Report.md](Requirements%20Traceability%20Report.md)).

## Changes

After the build (Dec 27 2026)

The build above was tested by trying to get around the process, then made the reference sample:

- **Items are locked after Submit** (`items_locked_after_submit`): the total alone allowed a swap for other goods at the same total.
- **You cannot approve an Order you placed,** even if someone else submitted it: new column `order.created_by`.
- **Error messages** use plain names ("Order 12", "Task 4").
- **The state** Pending Approval is named Awaiting Approval, and the sample data and walkthrough are the earlier sample's, to match the Docs.
- **The Live Demo** was added: `ui/tour`, `api/api_discovery/tour.py`, and its link in `ui/admin/home.js`.
- **`requirements.md`** (the whole prompt) is named `requirements_as_given.md`, so that the traceability report does not count it as a fifth requirement.

## Use Cases

- [basic_demo_process](ad-libs.md) — Order to Cash: check credit, order approval (with escalation timer), order fulfillment (warehouse queue), Kafka publish; 11 task guards, 2026-12-27

## Scaffold

Every project starts from a scaffold - the template `create` clones and customizes.
This project's scaffold:

- **Base template:** `/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/venv/lib/python3.13/site-packages/api_logic_server_cli/prototypes/base` (always the foundation - every project starts here)
- **Overlay:** none - this project is the unmodified base template

The scaffold provides, out of the box:

* SQLAlchemy ORM models
* Admin Web App
* JSON:API endpoints, MCP Support, and Swagger docs
* LogicBank rules engine
* Framework wiring for security/RBAC, Kafka Message Integration, and AI Rules

See this project's root readme (`readme.md`, or `readme_standard.md` for
demo-named projects where a demo-specific readme replaces it) for what was
actually generated.

The scaffold is extensible: `--from_git=<git-url-or-directory>` overlays your own files
on top of base at creation time - see
[github.com/ApiLogicServer/scaffold-sample](https://github.com/ApiLogicServer/scaffold-sample)
for a minimal example you can clone and extend.

## Next steps

See `project_creation_prompt.md` in this folder for what was requested (inferred from
the create command, unless a real requirements prompt was supplied).

You can still add business logic at any time - say **"implement requirements"** (or
"impl req") to an AI assistant, or write rules directly in `logic/logic_discovery/`.

## CE/Context Files Read

In order, as read by this run (sizes omitted where not known):

1. `.github/copilot-instructions.md` (project CE) — loaded by CLAUDE.md at the start
2. `docs/context/logic_bank_api.md` — loaded by CLAUDE.md
3. `docs/context/logic_patterns.md` — STEP 5
4. `docs/context/tasks_and_timers.md` — STEP 5, sections 1-3, 5-6
5. `docs/context/security.md` — roles in rules section
6. `docs/context/implement_requirements.md` — the ad-libs template section
7. `timers/system/deadline_timer.py`, `timers/system/timer.py` (parts)
8. `docs/context/testing.md` — Test Generation Workflow, Running Tests and the Report, Step 1e

