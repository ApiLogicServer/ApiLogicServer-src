# Project Creation Report

This project was created by `genai-logic create`.

- **Project name:** basic_demo_process
- **Database:** `sqlite:///samples/dbs/basic_demo.sqlite`
- **Created:** December 27, 2026 22:20:51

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

## Use Cases

*(each `impl req` run appends a link here to its `docs/requirements/<use_case>/ad-libs.md`)*

## Build from requirements

- **Source:** `samples/requirements/basic_demo_process/create_script.md` (copied verbatim to [project_creation_prompt.md](project_creation_prompt.md))
- **Date:** 2026-12-27 (22:20 to 22:42 local)
- **Model:** claude-opus-5-5 (Claude Code)
- **Commands:**
  - `genai-logic create --project_name=basic_demo_process --db_url=sqlite:///samples/dbs/basic_demo.sqlite`
  - `genai-logic add-auth --provider-type=sql`
  - one DDL script on `database/db.sqlite` (below), then `genai-logic rebuild-from-database --db_url=sqlite:///database/db.sqlite`
  - users and roles added to `database/authentication_db.sqlite`
  - sample data: `python database/test_data/seed_order_to_cash.py` (server running), one back-dating UPDATE, saved as `database/db_seeded.sqlite`
  - `python docs/generators/logic_diagram_gv.py --each`; `python behave_run.py --outfile=logs/behave.log`; `python requirements_traceability_report.py run`
- **Schema decisions:** sys_config (approval threshold, respond days, escalation days, the three team roles); the Order's
  `order_status` is a foreign key to sys_order_state, under Rule.state with sys_order_transition (the order table was
  recreated for the FK), plus `item_count`; two task tables (sys_task_order_approval, sys_task_order_fulfillment), each
  with its own state and transition tables; sys_outbox for the deferred Kafka send. Details: [ad-libs.md](ad-libs.md).

## Use Cases

- [basic_demo_process](ad-libs.md) — Order to Cash: check credit, order approval (with escalation timer), order fulfillment (warehouse queue), Kafka publish; 11 task guards, 2026-12-27

## CE/Training Files Read

In order, as read by this run (sizes omitted where not known):

1. `.github/copilot-instructions.md` (project CE) — loaded by CLAUDE.md at the start
2. `docs/training/logic_bank_api.md` — loaded by CLAUDE.md
3. `docs/training/logic_patterns.md` — STEP 5
4. `docs/training/tasks_and_timers.md` — STEP 5, sections 1-3, 5-6
5. `docs/training/security.md` — roles in rules section
6. `docs/training/implement_requirements.md` — the ad-libs template section
7. `timers/system/deadline_timer.py`, `timers/system/timer.py` (parts)
8. `docs/training/testing.md` — Test Generation Workflow, Running Tests and the Report, Step 1e

## Changes after the build (Dec 27 2026)

The build above was tested by trying to get around the process, then made the reference sample:

- **Items are locked after Submit** (`items_locked_after_submit`): the total alone allowed a swap for other goods at the same total.
- **You cannot approve an Order you placed,** even if someone else submitted it: new column `order.created_by`.
- **Error messages** use plain names ("Order 12", "Task 4").
- **The state** Pending Approval is named Awaiting Approval, and the sample data and walkthrough are the earlier sample's, to match the Docs.
- **The Live Demo** was added: `ui/tour`, `api/api_discovery/tour.py`, and its link in `ui/admin/home.js`.
- **`requirements.md`** (the whole prompt) is named `requirements_as_given.md`, so that the traceability report does not count it as a fifth requirement.
