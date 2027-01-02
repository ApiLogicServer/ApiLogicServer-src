# Project Creation Report

This project was created by `genai-logic create`.

- **Project name:** demo_emp_types
- **Database:** `sqlite:///samples/dbs/starter.sqlite`
- **Created:** December 30, 2026 21:51:10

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
  class Req,Start,Starter,Model,Design,Derived,Rules,Seed,Check,Guesses,Summary,Tests taken
  class FromDB,Ask,Add skipped
```

### Where you start
An idea, no database: `samples/dbs/starter.sqlite` (the `sys_config` table only), with the prompt
`samples/prompts/emp_types.prompt.md` (copied verbatim to [project_creation_prompt.md](project_creation_prompt.md)).
Built from 2026-12-30 21:51 (2026-12-31T05:51Z), by claude-opus-5-5 (Claude Code), as a trial of `create` + "implement
reqs" in place of the older route. Manager version not recorded. Security is SQL (users u2, a manager, and s1); the
`add-auth` command is not recorded.

### Ask about the decisions that shape it
Not run: no questions were asked before the build. Every guess is in [ad-libs.md](ad-libs.md).

### Data model
Every table designed, in `database/test_data/ddl.sql`: 2 `sys_config` settings (`max_hourly_weekly_salary`,
`military_stipend_per_year`), `department`, `labor_union` (UNION is reserved), `employee` (one table, a `type`
discriminator, the hourly, commissioned and military columns; null-exclusion constraints) and `"order"`. The
rebuild command is not recorded.

### Add the derived columns
In the same DDL: `department.total_salary`, the employee's derived `salary`, `union_dues`, `commission_total`,
`order_count`, `military_stipend` and `total_compensation`.

### Write the rules
19 rules (17 declarative, 1 Python function, 1 Python event, as the traceability report counts them), in
`logic/logic_discovery/`: `department_budget.py`, `employee_pay.py`, `military_compensation.py`, plus
`system/outbox_guard.py`. The manager exception is `Security.current_user_has_role('manager')`; the rates are read with
`SysConfig.current()`.

### Load sample data, if no database
Taken: `database/test_data/alp_init.py` (departments such as Engineering and Sales); the seeded copy is
`database/db_seeded.sqlite`. The seed script needed the project-root path line.

### Smoke-test the rules
12 checks through the API, logged in as u2 and s1, all as expected (each refusal gave its rule's message).

### List the guesses
[ad-libs.md](ad-libs.md): 10 to review, 8 FYI, with the Patterns recognized table (subtypes in a single table,
settings in `sys_config`) and "Why not rules: None". Active time 2 min (may be under-counted).

### Write the summary and walkthrough
The README TL;DR ("What it is") in `readme_standard.md`; `readme.md` is the demo readme. No walkthrough: there are no
tasks or timers.

### Tests and traceability
Logic diagrams (3), [test_plan.md](test_plan.md) (one row per rule, 17), the Behave tests, the traceability report
and the ontology (`docs/ontology/`; not validated, rdflib is not installed). The commands are not recorded. Now: 37
scenarios pass (Department Budget 7, Employee Pay 22, Military Compensation 8), all 3 requirements implemented and
tested ([Requirements Traceability Report.md](Requirements%20Traceability%20Report.md)).

## Changes

After the build (Jan 2027)

- **Eight scenarios added,** from a fresh build of the same prompt: moving an Order between employees, a commissioned
  employee with Orders (or a union member) changed to salaried, joining and leaving a union, a union's dues_rate
  change, leaving military status, and a military employee without a branch.

## Use Cases

*(each `impl req` run appends a link here to its `docs/requirements/<use_case>/ad-libs.md`)*
- [emp_types](ad-libs.md): department budget, employee pay by type, military compensation (implement reqs, 2026-12-31)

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
