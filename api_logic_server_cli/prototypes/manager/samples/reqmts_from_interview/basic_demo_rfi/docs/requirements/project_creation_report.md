# Project Creation Report

This project was created by `genai-logic create`.

- **Project name:** basic_demo_rfi
- **Database:** `sqlite:///samples/dbs/starter.sqlite`
- **Created:** November 05, 2026 21:12:41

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
  class Req,Start,Starter,Ask,Model,Design,Derived,Rules,Seed,Check,Guesses taken
  class FromDB,Add,Summary,Tests skipped
```

### Where you start
An idea, no database: `samples/dbs/starter.sqlite`, From Requirements, with the prompt pasted into the AI assistant
and preserved verbatim in [project_creation_prompt.md](project_creation_prompt.md) (its `//` line, an existing
database, was not taken). Built 2026-11-05, by claude-sonnet-5-5. `genai-logic create --project-name=basic_demo_rfi
--db_url=sqlite:///samples/dbs/starter.sqlite`.

### Ask about the decisions that shape it
Taken: a scoped interview (STEP 1b) on the one flagged clause, the green-products discount: 3 questions (a flag on
Product; one global percentage in `sys_config`; extend rule 4, option A), then a read-back the user confirmed. The Q&A
is in [basic_demo_rfi-transcript.md](basic_demo_rfi-transcript.md); the raw paste in
[transacript.md](transacript.md), and both combined in
[transacript_reconstructed.md](transacript_reconstructed.md).

### Data model
Every table designed: one DDL run via `sqlite3` (1 ALTER, 4 CREATE TABLE: customer, product, order with the
requested `notes`, item), then `genai-logic rebuild-from-database --db_url=sqlite:///database/db.sqlite`; 5 tables in
`models.py`. `sys_config.green_discount_pct` (a global flat percentage, default 0.10), `product.green` (a TEXT flag);
money columns `DECIMAL(15,2)`.

### Add the derived columns
In the same DDL: `customer.balance`, `order.amount_total`, `item.amount`, `item.discount_amount`, and `item.green`
(a snapshot of the product's flag). `item.amount` is extended by the discount (interview option A).

### Write the rules
8 rules in 3 logic files under `logic/logic_discovery/place_order/` ([check_credit](check_credit/requirements.md),
[green_discount](green_discount/requirements.md), [app_integration](app_integration/requirements.md)): 2 sums, 2
copies, 2 formulas, 1 constraint and 1 after-flush event (the Kafka publish), with the mapper
`integration/kafka/kafka_publish_discovery/order_shipping.py`.

### Load sample data, if no database
Taken: `database/test_data/alp_init.py` (2 customers, 4 products, 3 orders, 4 items; one order shipped, which
published). One error-correction loop: an optimistic-locking error on the shipping update, fixed in the seed script.
No `db_seeded.sqlite` is kept.

### Smoke-test the rules
The server started clean; a green item, a credit rejection and the publish were checked live (Kafka not enabled, so
the publish took the simulated path).

### List the guesses
[ad-libs.md](ad-libs.md): 6 to review, 8 FYI. It has no Patterns recognized table.

### Write the summary and walkthrough
Not run: this build wrote no TL;DR (`readme.md` is the demo readme), and there are no tasks or timers, so no
walkthrough.

### Tests and traceability
Not run: no tests were requested. No Behave tests and no traceability report.

## Use Cases

*(each `impl req` run appends a link here to its `docs/requirements/<use_case>/ad-libs.md`)*

- [basic_demo_rfi](ad-libs.md) — check credit + green-product discount + order_shipping publish, 2026-11-05

## Scaffold

Every project starts from a scaffold - the template `create` clones and customizes.
This project's scaffold:

- **Base template:** `/Users/val/dev/ApiLogicServer/ApiLogicServer-dev/build_and_test/genai-logic/venv/lib/python3.13/site-packages/api_logic_server_cli/prototypes/base` (always the foundation - every project starts here)
- **Overlay:** none - this project is the unmodified base template
- **Overlay (Project Context Engineering):** `/Users/val/dev/ApiLogicServer/ApiLogicServer-dev/build_and_test/genai-logic/system/project_context_engineering` (context file additions/overrides copied into `docs/context/` - see this project's `docs/context/$readme.md` for the exact overlay timestamp/version)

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

In order: `.github/rfi_transcript_format.md` (right after project creation, before the interview); project `.github/copilot-instructions.md` (via `CLAUDE.md`) and `docs/context/logic_bank_api.md` (loaded with the project); `docs/context/implement_requirements.md`; `docs/context/logic_bank_patterns.md` (first 400 of 788 lines). Not read: `RequestObjectPattern.md` (no integration service with a returned result), `eai_subscribe.md` (no inbound consume), `allocate.md`, `testing.md`.
