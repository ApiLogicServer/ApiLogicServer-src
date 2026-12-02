# Project Creation Report

This project was created by `genai-logic create`.

- **Project name:** demo_eai_modernized
- **Database:** `sqlite:///demo_eai_modernized_modernization/demo_eai_modernized.sqlite`
- **Created:** December 01, 2026 17:38:37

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

- [order_entry](order_entry/ad-libs.md) — modernized from demo_eai_legacy: pricing, totals, credit check, shipping publish, B2B intake (Kafka + REST), Keycloak security, 2026-12-01


## Build (2026-12-01)

Built by running `demo_eai_modernized_modernization/order_entry/create_script.txt` from the Manager (claude-opus-5-5), FULL
mode (Docker running: Keycloak and Kafka broker already up). Commands:

```
python demo_eai_modernized_modernization/build_dev_db.py order_entry
genai-logic create --project_name=demo_eai_modernized --db_url=sqlite:///demo_eai_modernized_modernization/demo_eai_modernized.sqlite
sqlite3 demo_eai_modernized/database/db.sqlite < demo_eai_modernized_modernization/order_entry/schema_changes.sql
cd demo_eai_modernized && genai-logic rebuild-from-database --db_url=sqlite:///database/db.sqlite
genai-logic add-auth --provider-type=keycloak --db-url=localhost
sqlite3 database/db.sqlite "CREATE TABLE order_b2b_message (...)"   # EAI blob table, then rebuild-from-database again
python ../system/ApiLogicServer-Internal-Dev/logic_diagram_gv.py demo_eai_modernized --each
cd test/api_logic_server_behave && python behave_run.py --outfile=logs/behave.log && python requirements_traceability_report.py run
```

## CE/Training Files Read

In order: Manager `.github/copilot-instructions.md` (preloaded); `system/modernization/extraction.md` (sections 5-6);
project `.github/copilot-instructions.md` (Executable Requirements, Verify Message Subscriptions, Create/Run Tests, Logic
Diagram, Security, B2B sections; ~250 KB file, read in parts); `docs/training/implement_requirements.md` (~70 KB);
`docs/training/logic_bank_api.md` (~128 KB, preloaded by CLAUDE.md); `docs/training/eai_subscribe.md` (~51 KB);
`docs/training/security.md` (~13 KB); `docs/training/logic_bank_patterns.md` (outline only); `docs/training/testing.md`
(workflow, running, rules sections).
