# Project Creation Report

This project was created by `genai-logic create`.

- **Project name:** basic_demo_states
- **Database:** `sqlite:///samples/dbs/basic_demo.sqlite`
- **Created:** December 10, 2026 11:39:55

## Scaffold

Every project starts from a scaffold - the template `create` clones and customizes.
This project's scaffold:

- **Base template:** `/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/venv/lib/python3.13/site-packages/api_logic_server_cli/prototypes/base` (always the foundation - every project starts here)
- **Overlay:** none - this project is the unmodified base template
- **Overlay (Project Context Engineering):** `/Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/system/project_context_engineering` (training file additions/overrides copied into `docs/training/` - see this project's `docs/training/$readme.md` for the exact overlay timestamp/version)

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

## Build (from the prompt)

- **Source prompt:** `samples/prompts/basic_demo_states.prompt` (copied verbatim to `project_creation_prompt.md`)
- **Date:** 2026-12-10 · **Model:** claude-opus-5-5 · **LogicBank:** 1.35.0 · **Manager:** 17.05.58
- **Commands:**
  - `genai-logic create --project_name=basic_demo_states --db_url=sqlite:///samples/dbs/basic_demo.sqlite`
  - `sqlite3 database/db.sqlite < ddl.sql` (5 new tables, 12 new columns, backfill of existing rows)
  - `genai-logic rebuild-from-database --db_url=sqlite:///database/db.sqlite`
  - `genai-logic add-auth --provider-type=keycloak --db-url=localhost`
- **Schema decisions:** two state columns on Order (`fulfillment_status`, `payment_status`), each with a state table and a
  transition table driven by `Rule.state`; `sys_config` for the 10-unit threshold and 10% discount; `Product.is_green`;
  derived `Order.item_count`, `Order.green_quantity`, `Item.is_green`, `Item.discount_percent`. Details and judgment
  calls: `basic_demo_states/ad-libs.md`.
- **Logic:** `logic/logic_discovery/order_to_cash/` (place_order/check_credit.py, order_fulfillment.py, order_payment.py, app_integration.py)

## CE/Training Files Read

- `.github/copilot-instructions.md` (Manager and project) — loaded at session start
- `docs/training/logic_bank_api.md` — loaded at session start (project CLAUDE.md)
- `docs/training/implement_requirements.md` — read at STEP 4, ~30 KB
- `docs/training/security.md` — lines 1-230, at STEP 4

## Next steps

See `project_creation_prompt.md` in this folder for what was requested (inferred from
the create command, unless a real requirements prompt was supplied).

You can still add business logic at any time - say **"implement requirements"** (or
"impl req") to an AI assistant, or write rules directly in `logic/logic_discovery/`.

## Use Cases

*(each `impl req` run appends a link here to its `docs/requirements/<use_case>/ad-libs.md`)*
- [basic_demo_states](basic_demo_states/ad-libs.md) — Order fulfillment and payment states (Rule.state), check credit, Kafka on Shipped, 2026-12-10
