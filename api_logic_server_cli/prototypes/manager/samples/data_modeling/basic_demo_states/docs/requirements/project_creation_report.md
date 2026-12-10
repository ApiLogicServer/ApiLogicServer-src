# Project Creation Report

This project was created by `genai-logic create`.

- **Project name:** basic_demo_states
- **Database:** `sqlite:///samples/dbs/basic_demo.sqlite`
- **Created:** December 09, 2026 11:39:29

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

## Next steps

See `project_creation_prompt.md` in this folder for what was requested (inferred from
the create command, unless a real requirements prompt was supplied).

You can still add business logic at any time - say **"implement requirements"** (or
"impl req") to an AI assistant, or write rules directly in `logic/logic_discovery/`.

## Use Cases

*(each `impl req` run appends a link here to its `docs/requirements/<use_case>/ad-libs.md`)*
- [basic_demo_states](basic_demo_states/ad-libs.md) — Order to Cash: Check Credit, Order Fulfillment, Order Payment, App Integration (Dec 9 2026)

## Build Details

- **Source prompt:** `samples/prompts/basic_demo_states.prompt` (verbatim copy: [project_creation_prompt.md](project_creation_prompt.md));
  as implemented, with the two clauses the user resolved: [basic_demo_states/requirements.md](basic_demo_states/requirements.md)
- **Date / model:** Dec 9 2026, claude-opus-5-5 (Claude Code)
- **Commands:**
  - `genai-logic create --project_name=basic_demo_states --db_url=sqlite:///samples/dbs/basic_demo.sqlite`
  - `genai-logic add-auth --provider-type=keycloak --db-url=localhost` (Keycloak already running in Docker)
  - `sqlite3 database/db.sqlite < docs/requirements/basic_demo_states/schema_changes.sql`
  - `genai-logic rebuild-from-database --db_url=sqlite:///database/db.sqlite`
- **Schema decisions:** two state columns on Order (fulfillment_status, payment_status) plus `action` (the button);
  `Product.green` for "green Products"; sys_config created for the 10-unit threshold and 10% discount. Details in ad-libs.md.
- **Logic:** `logic/logic_discovery/order_to_cash/` (place_order/check_credit.py, order_fulfillment.py, order_payment.py, app_integration.py)

## CE/Training Files Read

1. Manager `.github/copilot-instructions.md` (session context)
2. `.github/copilot-instructions.md` (project CE) — Executable Requirements, SysConfig, Before-you're-done scan, Security sections
3. `docs/training/logic_bank_api.md` — whole (session context)
4. `docs/training/implement_requirements.md` — Spec = Floor, Data Model Principles (part), Relationships, SysConfig, Quick Reference / ad-libs template
5. `docs/training/security.md` — Bootstrap, Roles inside business rules
