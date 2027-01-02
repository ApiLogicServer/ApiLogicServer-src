# Project Creation Report

This project was created by `genai-logic create`.

- **Project name:** demo_eai
- **Database:** `sqlite:///samples/dbs/basic_demo.sqlite`
- **Created:** December 20, 2026 16:32:26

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
From your database, `samples/dbs/basic_demo.sqlite`, by the level 1 diagnostic: the script
[create_script.txt](../../../requirements/demo_eai/create_script.txt), with the requirements in
[demo_eai/requirements.md](demo_eai/requirements.md) (6 use cases). Built 2026-12-20, 16:32 to 16:49 (18 min), by
claude-opus-5-5 (Claude Code), Manager 17.06.03, FULL mode (Docker: a Kafka broker on localhost:9092, and a Keycloak
already running, reused for `add-auth`). The timed steps and deviations are in
[level1_diagnostic.md](level1_diagnostic.md), the session in [transcript.md](transcript.md).
[project_creation_prompt.md](project_creation_prompt.md) still holds the one line `create` inferred.

### Ask about the decisions that shape it
Not run: the script says "full speed ahead - ask me nothing". Every guess is in
[demo_eai/ad-libs.md](demo_eai/ad-libs.md).

### Data model
Added only what the requirements need, in one DDL pass, then `rebuild-from-database`: 3 new tables
(`order_b2b_message`, the Kafka blob; `order_b2b_request`, the B2B request log; `daily_flow`, one row per day) and
`CreatedOnDay` keys to `daily_flow` on the order and both message tables; 7 tables in all. No constants for
`sys_config` (the database has none; see ad-libs). The Admin App was then tidied as the script says (payloads as text
areas, toone tabs dropped).

### Add the derived columns
The `daily_flow` counts, sums and "not yet done" formulas for orders, messages and requests. The Check Credit
columns (balance, amount_total, amount, unit_price) were in the database already.

### Write the rules
19 rules (16 declarative, 3 Python events, as the traceability report counts them), in 4 logic files under
`logic/logic_discovery/`: `check_credit.py`, `order_b2b_consume.py`, `order_flow_dashboard.py`,
`shipping_notification.py`, plus the stamping in `system/all_classes_stamping.py`. Also a B2B API
(`api/api_discovery/order_b2b_service.py`), a Kafka subscribe pipeline, a publish mapper
(`integration/kafka/kafka_publish_discovery/order_shipping.py`), a row-level grant for sales, and a dashboard service
(`api/api_discovery/dashboard_services.py`).

### Load sample data, if no database
Taken, though the database has data: the script asks for 30 days of order history for the dashboard.
`database/test_data/seed_order_history.py` (through the rules), after `database/test_data/backfill_day_keys.py` gave
the 5 existing orders their day keys. 9 seconds. No `db_seeded.sqlite` is kept.

### Smoke-test the rules
By API before the tests: a B2B order, a credit rejection, a simulated message, the shipping publish and the sales
grant. Then the live Kafka check: blob 55 processed, order 117 created. One error-correction loop (a B2B order with no
Notes was rejected; fixed in `order_b2b_service.py`).

### List the guesses
[demo_eai/ad-libs.md](demo_eai/ad-libs.md): 6 to review, 9 FYI, with the walkthrough of the build and its
execution metrics (7 min active).

### Write the summary and walkthrough
The README TL;DR ("What it is") in `readme_standard.md`; `readme.md` is the demo readme. No walkthrough: there are no
tasks or timers.

### Tests and traceability
`python docs/generators/logic_diagram_gv.py --each` (4 diagrams); [demo_eai/test_plan.md](demo_eai/test_plan.md),
then the Behave features; two test runs (the first failure was a test bug); the traceability report; the ontology, at
the user's request (`docs/ontology/`). Now: 34 scenarios pass, all 6 requirements implemented and tested, Kafka live
([Requirements Traceability Report.md](Requirements%20Traceability%20Report.md)).

## Changes

After the build (Dec 20 2026)

- **Renamed:** the build's project `demo_eai` is the sample `basic_demo_eai`.
- **Counts moved:** the run reported 18 rules (15 declarative), 33 requirement scenarios and 4 🔴 in ad-libs; the
  current report counts 19 rules (16 declarative) and 34 scenarios, and ad-libs lists 6 to review. What changed, and
  when, is not recorded.

## Use Cases

*(each `impl req` run appends a link here to its `docs/requirements/<use_case>/ad-libs.md`)*

- [demo_eai](demo_eai/ad-libs.md) — check credit, B2B API, Kafka subscribe and publish, row-level security, order flow dashboard, 2026-12-20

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
