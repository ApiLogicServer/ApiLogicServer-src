"""
create_provenance() - writes the baseline docs/requirements/ files for every
genai-logic create, regardless of method (existing db, new db, --from_git).

This is the CLI-guaranteed floor: works with zero AI involved. When an AI
assistant later runs "impl req" against this project, it enriches these same
files (real prompt text) and adds one docs/requirements/<use_case>/ad-libs.md
per use case implemented - each linked from project_creation_report.md's
"Use Cases" section (see docs/context/implement_requirements.md STEP 7) -
rather than replacing this file.

Called from create_project_and_overlay_prototypes() in project_overlay.py,
right after create_readme.create_readme() (same call site, every method).
"""

import datetime
import logging
from pathlib import Path

log = logging.getLogger('create_from_model.model_creation_services')


def _scaffold_source_lines(project, api_logic_server_dir_str: str) -> str:
    """ describes where the project's scaffold came from - base, --from_git overlay,
        and Project Context Engineering overlay, if used """
    base_dir = Path(api_logic_server_dir_str).joinpath('prototypes/base')
    lines = [f"- **Base template:** `{base_dir}` (always the foundation - every project starts here)"]
    if project.from_git:
        source = getattr(project, 'from_git_source', "")
        where = (f"default organization template, named in `{source}`" if source else "`--from_git`")
        lines.append(f"- **Overlay ({where}):** `{project.from_git}` "
                      f"(your files, applied on top of base - same mechanism as the built-in "
                      f"nw/allocation/BudgetApp sample overlays)")
    name = project.project_name_last_node
    name_overlays = [proto for prefix, proto in (('basic_demo', 'basic_demo'), ('demo_eai', 'demo_eai'))
                     if name.startswith(prefix) and Path(api_logic_server_dir_str).joinpath(f'prototypes/{proto}').exists()]
    for proto in name_overlays:   # create_readme.py copies these by project name (eg tutor.md for basic_demo*)
        lines.append(f"- **Overlay (by project name, `{name}`):** `{Path(api_logic_server_dir_str).joinpath(f'prototypes/{proto}')}` "
                      f"(a name starting with `{proto}` adds that sample's files, eg tutor.md for basic_demo)")
    if not project.from_git and not name_overlays:
        lines.append("- **Overlay:** none - this project is the unmodified base template")
    pce_source_dir = Path.cwd() / 'system' / 'project_context_engineering'
    # every Manager has this folder with just its $readme.md: an overlay is there only when it holds other files
    overlay_files = sorted(str(f.relative_to(pce_source_dir)).replace("\\", "/") for f in pce_source_dir.rglob('*')
                           if f.is_file() and not f.name.startswith('.')
                           and f.name.lower() not in ('readme.md', '$readme.md')) if pce_source_dir.is_dir() else []
    if overlay_files:
        lines.append(f"- **Overlay (Project Context Engineering):** `{pce_source_dir}` "
                      f"(context file additions/overrides copied into `docs/context/` - see "
                      f"this project's `docs/context/$readme.md` for the exact overlay "
                      f"timestamp/version)")
        lines.append("  - Overlay files: " + ", ".join(f"`{f}`" for f in overlay_files))
    return "\n".join(lines)


def _inferred_prompt(project) -> str:
    """ Methods 1/3 (no impl req prompt exists) - a short, framework-authored description
        of what was effectively requested, derived from data already in hand at create time.
    """
    lines = [
        f"Create a project providing an admin app and JSON:API for database `{project.db_url}`."
    ]
    if project.from_git:
        lines.append(f"\nScaffold overlay applied from `{project.from_git}`"
                     + (f" (the Manager's default template, `{project.from_git_source}`)." if getattr(project, 'from_git_source', "") else " (`--from_git`)."))
    return "\n".join(lines)


def create_provenance(project, api_logic_server_dir_str: str):
    """
    Writes docs/requirements/project_creation_prompt.md and docs/requirements/project_creation_report.md
    for every created project (all methods) - the baseline provenance record.

    Does NOT overwrite project_creation_prompt.md if it already exists (e.g. From Requirements has already
    copied the real originating prompt verbatim before this runs) - the CLI floor
    only fills in what's missing, never clobbers a real prompt with an inferred one.

    Does NOT touch project_creation_report.md if it already exists - once an AI
    assistant has appended Use Cases entries (see implement_requirements.md STEP 7),
    this CLI writer must never re-run and wipe them (e.g. on a rebuild-from-database call).
    """
    requirements_dir = project.project_directory_path.joinpath('docs/requirements')
    requirements_dir.mkdir(parents=True, exist_ok=True)

    prompt_path = requirements_dir.joinpath('project_creation_prompt.md')
    if not prompt_path.exists():
        log.debug(f".. ..Writing inferred {prompt_path}")
        prompt_path.write_text(_inferred_prompt(project) + "\n")

    report_path = requirements_dir.joinpath('project_creation_report.md')
    if report_path.exists():
        log.debug(f".. ..{report_path} already exists, not overwriting")
        return

    scaffold_section = _scaffold_source_lines(project, api_logic_server_dir_str)
    created_date = str(datetime.datetime.now().strftime("%B %d, %Y %H:%M:%S"))

    starter = 'starter.sqlite' in project.db_url
    where_you_start = ("An idea, no database: created from the starter database (`samples/dbs/starter.sqlite`)."
                       if starter else f"An existing database: `{project.db_url}`.")
    start_path = "Req,Start,Starter" if starter else "Req,Start,FromDB"
    not_run = "*(not run yet: `genai-logic create` made the project; an AI build fills this in)*"

    report_content = f"""# Project Creation Report

- **Project name:** {project.project_name_last_node}
- **Database:** `{project.db_url}`
- **Created:** {created_date}, by `genai-logic create`

## Build

The steps of *Create a system*, as in Docs "Building from Requirements". The path this build took is highlighted;
a step it did not run is greyed.

```mermaid
flowchart TD
  Req([Your requirements]) --> Start{{Where you start}}
  Start -->|An idea, no database| Starter[Create the project<br>from a starter database]
  Start -->|An existing database| FromDB[Create the project<br>from your database]
  Starter --> Ask
  FromDB --> Ask
  Ask[Ask about the decisions<br>that shape it] --> Model{{Data model}}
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
  class {start_path} taken
```

### Where you start
{where_you_start}

### Ask about the decisions that shape it
{not_run}

### Data model
{not_run}

### Add the derived columns
{not_run}

### Write the rules
{not_run}

### Load sample data
{not_run}

### Smoke-test the rules
{not_run}

### List the guesses
{not_run}

### Write the summary and walkthrough
{not_run}

### Tests and traceability
{not_run}

## Changes

*(each "implement reqs" on an existing project adds a dated section here, in the steps of *Change a system*:
Find the rules the requirement already has, Ask about the decisions that shape it, Data model, Add the derived
columns, Write the rules
(change only what changed), Smoke-test the rules, List the guesses)*

## Use Cases

*(each `impl req` run appends a link here to its `docs/requirements/<use_case>/ad-libs.md`)*

## Scaffold

Every project starts from a scaffold - the template `create` clones and customizes.
This project's scaffold:

{scaffold_section}

The scaffold provides, out of the box: SQLAlchemy ORM models, the Admin App, JSON:API endpoints with MCP support and
Swagger docs, the LogicBank rules engine, and wiring for security, Kafka messaging and AI rules. See the project's
readme (`readme.md`, or `readme_standard.md` for demo-named projects) for what was generated.

The scaffold is extensible: `--from_git=<git-url-or-directory>` overlays your own files on top of base at creation
time - see [github.com/ApiLogicServer/scaffold-sample](https://github.com/ApiLogicServer/scaffold-sample).

See `project_creation_prompt.md` in this folder for what was requested (inferred from the create command, unless a
real requirements prompt was supplied). To add business logic, say **"implement requirements"** to an AI assistant.
"""
    log.debug(f".. ..Writing {report_path}")
    report_path.write_text(report_content)
