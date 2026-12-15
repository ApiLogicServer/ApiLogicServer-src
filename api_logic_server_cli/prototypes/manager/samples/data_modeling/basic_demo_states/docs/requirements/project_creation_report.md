# Project Creation Report

This project was created by `genai-logic create`.

- **Project name:** basic_demo_states
- **Database:** `sqlite:///samples/dbs/basic_demo.sqlite`
- **Prompt:** `samples/prompts/basic_demo_states.prompt` (verbatim copy: [project_creation_prompt.md](project_creation_prompt.md))
- **Model:** claude-opus-5-5 (Claude Code)
- **Created:** December 14, 2026 20:36:44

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

## Creation Steps (commands run, from the Manager root unless noted)

1. `genai-logic create --project_name=basic_demo_states --db_url=sqlite:///samples/dbs/basic_demo.sqlite`
2. (project) `sqlite3 database/db.sqlite < database/ddl/states_schema_changes.sql`
3. (project) `genai-logic rebuild-from-database --db_url=sqlite:///database/db.sqlite`
4. (project) `genai-logic add-auth --provider-type=keycloak --db-url=localhost` (Keycloak already running: compose up skipped)
5. Logic files in `logic/logic_discovery/order_to_cash/`; action attributes and methods in `database/customize_models.py`; buttons in `ui/admin/admin.yaml`
6. Server started, 25 API checks passed, database restored to its pre-check state, server stopped

## Schema Decisions

- Two state columns on Order (`fulfillment_status`, `payment_status`), each a foreign key to a `sys_<col>_state` table, with transitions as rows of `sys_<col>_transition` (Rule.state)
- `sys_config` (new): discount_review_quantity = 10, green_discount_percent = 10
- `Product.green` (new): which Products are green
- Order: item_count, green_quantity (derived); date_submitted, approved_by, date_approved, discount_percent (set by actions)
- Item: green (copied from Product), discount_percent (from the Order, when green)

## Next steps

See `project_creation_prompt.md` in this folder for what was requested (inferred from
the create command, unless a real requirements prompt was supplied).

You can still add business logic at any time - say **"implement requirements"** (or
"impl req") to an AI assistant, or write rules directly in `logic/logic_discovery/`.

## Use Cases

*(each `impl req` run appends a link here to its `docs/requirements/<use_case>/ad-libs.md`)*

- [order_to_cash](ad-libs.md) — Check Credit, Order Fulfillment and Order Payment states (Rule.state), Notify Shipping, 2026-12-14

## CE/Training Files Read

1. `.github/copilot-instructions.md` (Manager) — in context at start
2. `basic_demo_states/.github/copilot-instructions.md` — sections: Executable Requirements, EAI Publish (STEP 2.6), Security (~270 KB file; not read whole)
3. `docs/training/logic_bank_api.md` — loaded via the project's CLAUDE.md, ~163 KB
4. `docs/training/logic_patterns.md` — Phase 1, ~10 KB
5. `docs/training/implement_requirements.md` — Phase 1, ~76 KB
6. `docs/training/security.md` — before add-auth, ~14 KB
Not read: logic_bank_patterns.md, RequestObjectPattern.md (no events beyond the publish, no Request Pattern).
