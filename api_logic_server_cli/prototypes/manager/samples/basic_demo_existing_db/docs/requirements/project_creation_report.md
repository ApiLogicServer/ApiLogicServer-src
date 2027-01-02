# Project Creation Report

- **Project name:** basic_demo_existing_db
- **Database:** `sqlite:///samples/dbs/basic_demo.sqlite`
- **Created:** January 01, 2027 15:57:39, by `genai-logic create`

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
  class Req,Start,FromDB,Model,Add,Derived,Rules,Check,Guesses,Summary taken
  class Starter,Ask,Design,Seed,Tests skipped
```

### Where you start
An existing database: `sqlite:///samples/dbs/basic_demo.sqlite`.

### Ask about the decisions that shape it
Not run: the QUESTIONS SETTING was "full speed ahead" (system/style-guide.yaml; the prompt says nothing). No questions asked; every guess is listed in ad-libs.md.

### Data model
Your database: added only what the requirements need. `Order.notes` already existed, so "Include a notes field for orders" needed no change. Added `sys_outbox` (DDL from integration/kafka/outbox.py) for the Kafka deferred send, then `rebuild-from-database`: 7 tables. 2027-01-01, Claude Code (Claude Opus 5.5).

### Add the derived columns
None needed: the database had them.

| Column | Rule | Requirement |
|---|---|---|
| Customer.balance | Rule.sum of Order.amount_total where date_shipped is None | Check Credit 2 |
| Order.amount_total | Rule.sum of Item.amount | Check Credit 3 |
| Item.amount | Rule.formula quantity * unit_price | Check Credit 4 |
| Item.unit_price | Rule.copy from Product.unit_price | Check Credit 5 |

### Write the rules
6 rules in 2 files: `logic/logic_discovery/place_order/check_credit.py` (constraint `Customer.credit_limit_check`, 2 sums, 1 formula, 1 copy) and `logic/logic_discovery/app_integration.py` (after_flush_row_event `Order.shipping_publish`, topic `order_shipping`, deferred send). Per-use-case requirements: `docs/requirements/check_credit/requirements.md`, `docs/requirements/app_integration/requirements.md`.

### Load sample data
Not run: your database's data (5 customers, 5 orders, 5 items, 6 products); the requirements ask for no data. Its stored balances and totals already agree with the rules.

### Smoke-test the rules
Server started, one API check per requirement, all passed: Item 2 quantity 1 to 2 gives amount 180, Order 180, Alice balance 180; quantity 100 is rejected ("Customer balance (9000) exceeds credit limit (5000)"); a new Item copies unit_price 150 from its Product and rolls up (balance 330); shipping Order 2 drops the balance to 0 and writes one `order_shipping` message to sys_outbox (status Not Configured: Kafka not enabled); a later notes edit writes no second message. Server stopped.

### List the guesses
[ad-libs.md](basic_demo_existing_db/ad-libs.md): 2 🔴 to review (null credit limit passes; domain-floor constraints not added), 9 🟡.

### Write the summary and walkthrough
TL;DR written in `readme_standard.md` (this is a demo-named project: `readme.md` is the demo readme fetched from Docs, with its own TL;DR), with a Mermaid chart of the rules. No walkthrough: no tasks or timers.

### Tests and traceability
Not run: on request ("create tests").

## Changes

*(each "implement reqs" on an existing project adds a dated section here, in the steps of *Change a system*:
Find the rules the requirement already has, Ask about the decisions that shape it, Data model, Add the derived
columns, Write the rules
(change only what changed), Smoke-test the rules, List the guesses)*

## Use Cases

*(each `impl req` run appends a link here to its `docs/requirements/<use_case>/ad-libs.md`)*

- [basic_demo_existing_db](basic_demo_existing_db/ad-libs.md) — check credit (sums, formula, copy, constraint) and Kafka publish on shipping, 2027-01-01

## Scaffold

Every project starts from a scaffold - the template `create` clones and customizes.
This project's scaffold:

- **Base template:** `/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/venv/lib/python3.13/site-packages/api_logic_server_cli/prototypes/base` (always the foundation - every project starts here)
- **Overlay (by project name, `basic_demo_existing_db`):** `/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/venv/lib/python3.13/site-packages/api_logic_server_cli/prototypes/basic_demo` (a name starting with `basic_demo` adds that sample's files, eg tutor.md for basic_demo)

The scaffold provides, out of the box: SQLAlchemy ORM models, the Admin App, JSON:API endpoints with MCP support and
Swagger docs, the LogicBank rules engine, and wiring for security, Kafka messaging and AI rules. See the project's
readme (`readme.md`, or `readme_standard.md` for demo-named projects) for what was generated.

The scaffold is extensible: `--from_git=<git-url-or-directory>` overlays your own files on top of base at creation
time - see [github.com/ApiLogicServer/scaffold-sample](https://github.com/ApiLogicServer/scaffold-sample).

See `project_creation_prompt.md` in this folder for what was requested (inferred from the create command, unless a
real requirements prompt was supplied). To add business logic, say **"implement requirements"** to an AI assistant.

## CE/Context Files Read

In the order read, this run (Claude Code):

1. `/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/.github/copilot-instructions.md` — version 2.69 (Manager CE; also loaded at session start through the Manager's CLAUDE.md, same file)
2. `/Users/val/dev/genai-logic/.github/copilot-instructions.md` — version 2.38 (a parent folder's CLAUDE.md points at it; an older copy, present in the session)
3. `/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/basic_demo_existing_db/.github/copilot-instructions.md` — version 3.120, ~294 KB (read by part: Build Steps, Executable Requirements, STEP 2.6 EAI Publish)
4. `.../basic_demo_existing_db/docs/context/implement_requirements.md` — version 1.1, ~30 KB (whole)
5. `.../basic_demo_existing_db/docs/context/logic_patterns.md` — version 1.8 (pattern table only)
6. `.../basic_demo_existing_db/docs/context/implement_requirements_reference.md` — no version line read (Part 2, Kafka publish lines only)
7. `.../basic_demo_existing_db/docs/context/logic_bank_api.md` — version header not read (changelog 1.0.66 at top; RULE NAMES and Directory Structure sections only, of ~180 KB)
