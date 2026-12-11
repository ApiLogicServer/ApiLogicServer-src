---
title: Customize and Extend
description: The two ways to add to GenAI-Logic - customizing a project, and extending the system itself - with where each one lives.
version: 1.1 (Dec 3 2026) - section 1 points to samples/nw_sample for customization examples. 1.0 (Dec 2 2026)
usage: Read by the AI only when the user takes an offer from the "customize vs extend" answer in the Manager or project CE. Not loaded at startup.
---

# Customize and Extend

Two terms, often confused:

| Term | What it means | Who does it | Where it lives |
|---|---|---|---|
| **Customization** | Adding your code to **one project**: events, custom APIs, security, integration, UI layout | Every project team, all the time | The project's own files |
| **Extensibility** | Extending the **automation itself**: new rule types, what every new project starts with, extra build steps, what the AI knows | A platform or architecture team, occasionally | Python packages, a template repo, the Manager's `system/` folder |

Customization changes a system. Extensibility changes how systems get built.

&nbsp;

## 1. Customization: adding code to a project

Each generated service has a Python extension point. Where there is a discovery folder, files in it are loaded at
startup: add a file, never edit generated code. `rebuild-from-database` leaves these files alone.

| Service | Where | What you add |
|---|---|---|
| Logic | `logic/logic_discovery/` | Rules, plus Python **events** for what a rule cannot express (publish, call a service or an AI). Events run in the same transaction, in the engine's phases; see the "can I add code" answer in the project CE. |
| API | `api/api_discovery/`, `api/customize_api.py` | Custom endpoints next to the generated JSON:API; they use the same session, so the rules run |
| Security | `security/declare_security.py`, `security/authentication_provider/` | Row-level grants; SQL, Keycloak or your own auth provider |
| Integration | `integration/kafka/`, `integration/mcp/`, `integration/row_dict_maps/` | Kafka consumers and producers, MCP, message-to-row mappers |
| Models | `database/customize_models.py` | Hybrid attributes, relationships, key generators; survives rebuilds |
| Admin UI | `ui/admin/admin.yaml` | Layout, labels, search, `show_when` |
| Config | `config/config.py`, `config/server_setup.py` | Settings and startup hooks |

The stack is standard (Flask, SQLAlchemy, SAFRS, LogicBank), so anything those frameworks support also works.

**Examples: `samples/nw_sample`** (in the Manager; `../samples/nw_sample` from a project). Its customizations cover
most of the table above, so point the user there first when they ask for examples:

| What | Where in `samples/nw_sample/` |
|---|---|
| Events in every phase | `logic/logic_discovery/order_place/check_credit.py` (`early_row_event` defaults; `commit_row_event` that rejects an empty order once it is `Ready`), `order_clone/clone_order.py` (`row_event` that copies a multi-row object), `order_place/app_integration.py` (`commit_row_event` publishing a Kafka message through a RowDictMapper), `integration.py` (`after_flush_row_event` posting n8n webhooks) |
| Kafka publish, 5 ways | `logic/logic_discovery/integration.py`, `fn_customer_workflow`: best practice first (`publish_kafka_message`, by example with `integration/kafka/kafka_publish_discovery/customer.py`, or key only), then the older `send_kafka_message` forms (row as-is, a dict, a RowDictMapper), with when to use each |
| Audit | `logic/logic_discovery/employee_auditing/employee_audit.py` (`RuleExtension.copy_row`, and the same done as an event) |
| Cross-cutting | `logic/declare_logic.py`, `handle_all` (one early event for every class: optimistic locking, grants, date/user stamping) |
| Custom APIs | `api/customize_api.py` (Flask routes; SAFRS `JABase` endpoints in Swagger; `OrderB2B`, a RowDictMapper with aliases and lookups), `api/api_discovery/` (dashboard and query services) |
| Security | `security/declare_security.py` (`GlobalFilter`s, which AND, and role `Grant`s, which OR) |
| Models | `database/customize_models.py` (a relationship and a derived attribute added without changing the schema) |
| Tests | `test/api_logic_server_behave/features/steps/place_order.py` (Behave steps that call the API from Python) |
| React app | `ui/reference_react_app/src/` (map and tree views) |

Each key example is marked with an `#als:` comment: tell the user to search the project for `#als` to list them. Read nw_sample, do not edit it: it is also the LogicBank regression
test, regenerated from `prototypes/nw` by every build.

&nbsp;

## 2. Extensibility: extending the automation

### 2a. New rule types (LogicBank)

LogicBank rule types are Python classes, and you can add your own. **Allocate is built this way**: it is a subclass of
the engine's event rule, published through a small class so it is declared like any built-in rule (with code
completion for its arguments). `copy_row` (audit) and `copy_children` are built the same way.

The recipe:

1. Subclass an event rule type (`EarlyRowEvent` or `RowEvent`, in `logic_bank.rule_type.row_event`), take your rule's
   arguments in `__init__`, and do the work in `execute(self, logic_row)`.
2. Publish it from a class of static methods (as LogicBank's own `RuleExtension` does), so users declare
   `MyRuleExtension.my_rule(...)` beside `Rule.sum(...)`.
3. Declare it in `logic/logic_discovery/`, like any rule. It runs inside the engine's phases and its changes are seen
   by the other rules.

References:

- [New Rule Types (Docs)](https://apilogicserver.github.io/Docs/Logic-Type-New/): the full walkthrough, with
  `CopyRow` as the worked example; which event class to subclass for which phase; points to watch (`execute()`
  replaces the standard `calling=`/`when_condition=` handling, so conditions are the rule's own arguments; do not set
  the triggering row's attributes from a `RowEvent`)
- [Rule Extensibility (LogicBank wiki)](https://github.com/valhuber/LogicBank/wiki/Rule-Extensibility)
- [Allocation sample (LogicBank wiki)](https://github.com/valhuber/LogicBank/wiki/Sample-Project---Allocation): the
  worked example of an extension
- [Extensible Rules (DZone article)](https://dzone.com/articles/logic-bank-now-extensible-drive-95-automation-even)
- Working code: LogicBank's `examples/nw/logic/extensibility/` (`nw_copy.py` is the rule, `nw_rule_extensions.py`
  publishes it); installed source: `logic_bank/extensions/` (`allocate.py`, `copy_row.py`, `rule_extensions.py`)

A related, smaller hook: `Rule.early_row_event_all_classes(early_row_event_all_classes=my_handler)` runs one handler for every table (stamping,
audit), without writing a rule type.

### 2b. Your organization's project template (`--from_git`)

`genai-logic create --from_git=<git url or directory>` lays a template over the standard project; files in the
template replace the standard ones. Put the value in the Manager's `system/config/default_from_git.txt` and every
project gets it, with nothing to remember: your security roles, training files, `*.instructions.md`, report intro,
config. `--from_git=none` skips it for one project. If the template cannot be used, `create` stops (it never silently
creates a project without it), and each project's `docs/requirements/project_creation_report.md` records which
template was used. The template is applied once, at creation: changing it later does not change existing projects.

Details: the Manager's `system/config/readme.md`. Example template: `https://github.com/ApiLogicServer/scaffold-sample`.

### 2c. Your training files in every project (Manager overlay)

Files placed in the Manager's `system/project_context_engineering/` are copied into every new project's
`docs/training/`, after the standard files and any `--from_git` template. No flag is needed. Use it to add or
override what the AI is taught (your patterns, naming standards, review rules). To add a logic pattern the AI
should recognize in requirements, add `logic_patterns_<name>.md` (see `logic_patterns.md`): its rows add to the starter
kit rather than replacing it. Each project records the overlay in
`docs/training/$readme.md` and in `project_creation_report.md`.

Inside one project, `.github/*.instructions.md` files are loaded by the assistant automatically; this is the
lightest way to add a standing instruction (see the Manager's `samples/extend_context_engineering/`).

Docs: [Extensible Scaffold, Context Engineering](https://apilogicserver.github.io/Docs/Project-Existing-DB/#extensible-scaffold-context-engineering).

### 2d. Extra build steps (`--extended_builder`)

`genai-logic create --extended_builder=your_builder.py` calls your module's
`extended_builder(db_url, project_directory, model_creation_services)` after the standard build, so your code runs as
part of generation: introspect the database and write more files into the project. The shipped example
(`api_logic_server_cli/extended_builder.py`) exposes database functions (table-valued functions) as API endpoints.

Docs: [Project Builders](https://apilogicserver.github.io/Docs/Project-Builders/).

&nbsp;

## Which one do I need?

- A requirement in **this** system that a rule cannot express: **customization** (an event, an endpoint).
- The same pattern written by hand in **several** systems (an allocation, an audit copy): a **new rule type**.
- Every new project should start with your standards: **template** (whole project) or **Manager overlay**
  (training files only).
- Generation should produce something more from the database: **extended builder**.
