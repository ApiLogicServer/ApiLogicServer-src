> 💡 **New here?** Ask your AI assistant: *"show me a table of all samples and their TL;DRs"* — a one-screen overview of every sample below, before you dive into any one of them.

## Pre-built samples

See https://apilogicserver.github.io/Docs/Data-Model-Examples/.  The Manager includes the following pre-built samples:

* `samples/nw_sample` illustrates important customization sample code - a key part of training.  **Search for #als to find customization samples.**

* `samples/nw_sample_nocust` is the same database, but without customizations.  With no customizations, the default nw example illustrates the **level of automation you should expect for your own projects.**

* `samples/basic_demo_sample` is the pre-built demo tutorial.  You can r**ebuild it using the readme's, either by cli (`README.md`) or natural language (`readme_vibe.md`).**

* `samples/basic_demo_process` is a multi-user process: two team queues on one Order (approval, then fulfillment), and an approval that a timer escalates when nobody decides in time.  **Try it with `docs/requirements/order_to_cash/walkthrough.md`; rebuild it with `samples/requirements/basic_demo_process/create_script.txt`.**

## Sample groups

Some samples are grouped by what they teach. Each group folder has its own `readme_<group>.md`.

| Group | Samples | What it covers |
|---|---|---|
| `data_modeling/` | `demo_emp_types`, `basic_demo_sales_by_month` | Shaping the data for rules: entity subtypes (single-table inheritance) and `insert_parent` rollup rows |
| `native_ai_a_b_tests/` | `basic_demo_genai_logic`, `bd_claude_native_ai` | The same requirement built with GenAI-Logic and by native AI |
| `modernization/` | `erpnext_credit_modernized`, `demo_eai_legacy`, `demo_eai_modernized`, `demo_eai_native` | Recovering requirements from existing code and rebuilding as rules; includes the native-AI comparison |
| `failure_to_post/` | `students_courses`, `students_courses_sweep` | Logic about a row that never arrives, and resolving it with a sweep |
| `reqmts_from_interview/` | `basic_demo_rfi`, `library_rfi` | Requirements from interview (RFI): supply incomplete requirements and AI interviews you to complete them |

The `basic_demo_*` tutorial family and the other samples stay at the top level.

Other samples are *reference implementations* of the Strategic Use Cases.  They are not meant to be customized.  You can run them:

```bash title="To Run Pre-built samples"
# cd samples/basic_demo_sample && genai-logic run
genai-logic run --project-name=samples/basic_demo_sample
```

<br>

## Sqlite Sample Databases

The `samples/db` files are pre-installed sqlite databases.  These allow you to explore creating projects from existing databases.

**Note — New subsystem projects should use `starter.sqlite` instead. It contains a single `sys_config` table (runtime-configurable settings: `discount_rate`, `tax_rate`, etc.) that serves as a useful seed for domain projects. Keep the table and add your domain columns, or use it as a trigger in the AI prompt. See `samples/dbs/readme_dbs.md` for details.

For example, create Northwind and basic_demo like this:

```bash
genai-logic create  --project_name=nw --db_url=sqlite:///samples/dbs/nw.sqlite

genai-logic create --project_name=basic_demo --db_url=sqlite:///samples/dbs/basic_demo.sqlite
```
<br>

## Database Connectivity

Sample project creation commands:

```bash
# local sqlite
genai-logic create --db_url=sqlite:///c:\genai-logic\nw.sqlite --project_name=nw
genai-logic create --db_url=sqlite:///samples/dbs/todos.sqlite --project_name=todo
genai-logic create --db_url=sqlite:////Users/val/dev/ApiLogicServer/ApiLogicServer-dev/clean/ApiLogicServer/samples/dbs/todos.sqlite --project_name=todo

# postgres, from the Postgres container (start it per the Manager README, "Containers: Podman or Docker")
genai-logic create --project_name=nw_pg --db_url=postgresql://postgres:p@localhost/northwind
genai-logic create --project_name=my_schema --db_url=postgresql://postgres:p@localhost/my_schema
genai-logic create --db_url=postgresql://postgres:password@localhost:5432/postgres?options=-csearch_path%3Dmy_db_schema

# microsoft sql server (setup: https://apilogicserver.github.io/Docs/Install-pyodbc/)
genai-logic create --db_url='mssql+pyodbc://sa:Posey3861@localhost:1433/NORTHWND?driver=ODBC+Driver+18+for+SQL+Server&trusted_connection=no&Encrypt=no' --project-name=NORTHWND

# oracle
genai-logic create --project_name=oracle_hr --db_url='oracle+oracledb://hr:tiger@localhost:1521/?service_name=ORCL'

# pythonanywhere
genai-logic create --project_name=Chinook \
  --host=ApiLogicServer.pythonanywhere.com --port= \
  --db_url=mysql+pymysql://ApiLogicServer:@ApiLogicServer.mysql.pythonanywhere-services.com/ApiLogicServer\$Chinook
```

<br>

## Docker Databases

You probably don't need _all_ these. Use either Docker or Podman: `export CONTAINER_CLI=docker` (or `podman`) first - see the Manager README, "Containers: Podman or Docker".

```
$CONTAINER_CLI run -d --restart always --name postgresql-container -p 5432:5432 -e POSTGRES_PASSWORD=p docker.io/apilogicserver/postgres:latest

$CONTAINER_CLI run --name sqlsvr-container -p 1433:1433 -d apilogicserver/sqlsvr:latest

$CONTAINER_CLI run --name sqlsvr-container -p 1433:1433 -d apilogicserver/sqlsvr-m1:latest  # Mac M1
```

The Postgres image includes sample databases such as `northwind`.  A server on your machine reaches the container through its published port (`localhost:5432`).  Only when API Logic Server itself runs in a container, and connects by container name, do you need a shared network: `$CONTAINER_CLI network create dev-network`, then `--net dev-network`.

<br>

## Creating Projects with AI

Execute these from the Manager using Claude Code terminal.   They use Context Engineering.

```
implement project basic_demo from samples/prompts/genai_demo.prompt

implement demo_allo_dept_gl from samples/prompts/allocation.prompt

implement project customs_cbsa from samples/prompts/customs_cbsa.prompt.md

implement project customs_cn_25_28 from samples/prompts/customs_cn_25_28.prompt
```

<br>

## Creating Projects with GenAI

You can create projects with AI via the CLI.  This requires an OpenAI key:

```
genai-logic genai --using=samples/prompts/genai_demo.prompt
```

<br>

## Extend Context Engineering

Drag `samples/extend_context_engineering/instructions` into your `.github` folder.  This will bootstrap some orientation training, and illustrates how you can **extend the Context Engineering.**