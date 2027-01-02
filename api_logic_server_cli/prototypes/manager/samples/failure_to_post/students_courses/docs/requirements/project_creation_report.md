# Project Creation Report

This project was created by `genai-logic create`.

- **Project name:** students_courses
- **Database:** `sqlite:///samples/requirements/students_courses/docs/requirements/students_courses/db.sqlite`
- **Created:** September 27, 2026 20:41:46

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
  class Req,Start,FromDB,Model,Add,Derived,Rules,Seed,Check,Guesses taken
  class Starter,Ask,Design,Summary,Tests skipped
```

### Where you start
From your database, `samples/requirements/students_courses/docs/requirements/students_courses/db.sqlite` (6
tables), with the prompt in [students_courses/project_creation_prompt.md](students_courses/project_creation_prompt.md)
and the requirements in [course_dropoff/requirements.md](course_dropoff/requirements.md). Built 2026-09-27 (ended 8:44
PM), in Claude Code, Manager 17.04.09; the model is not recorded. `genai-logic create --project_name=students_courses
--db_url=sqlite:///samples/requirements/students_courses/docs/requirements/students_courses/db.sqlite`, then "implement
reqs students_courses". A redo of an earlier build of the same requirements (see `../students_courses_sweep`); the
session is in [transcript.md](transcript.md).

### Ask about the decisions that shape it
Not run: nothing was asked before the build. The open question (is an `absent` Attendance row ever written?) was
asked after it, and the answer was "leave it as a FIXME, don't implement".

### Data model
Added only what the requirements need: one `ALTER TABLE class_schedules ADD COLUMN attended_count`, then
`rebuild-from-database`; no new tables, and no foreign key to `sys_config` (it is read with `SysConfig.current()`).

### Add the derived columns
`class_schedules.attended_count`, the bridge for `Course.enrolled_count` (Attendance is two levels below Course).
The other derived columns were in the database already.

### Write the rules
5 rules in `logic/logic_discovery/course_dropoff.py`: 3 counts, 1 sum, 1 constraint (enrollment capacity,
total_sessions_completed, active_alert_count). The `consecutive_absences` streak and the drop-off alert are not
implemented: they are commented out with a FIXME, blocked on the write-path question.

### Load sample data, if no database
Taken, though the database has data: `database/test_data/alp_init.py` adds an Intro to Biology course with 2
sessions and two students' attendance, with no `absent` rows on purpose. No `db_seeded.sqlite` is kept.

### Smoke-test the rules
A standalone script: a second attendance in a course of capacity 1 is rejected ("enrolled_count (2) exceeds
max_capacity (1)"). The server started and answered HTTP 200.

### List the guesses
[course_dropoff/ad-libs.md](course_dropoff/ad-libs.md): 2 to review (the blocking absence-of-an-event finding, and
enrolled_count counting attendance records, not students), 4 FYI.

### Write the summary and walkthrough
Not run: this build wrote no TL;DR, and there are no tasks or timers, so no walkthrough.

### Tests and traceability
Not run: the prompt asked for no tests. There are no Behave features beyond the template's, and no traceability
report.

## Use Cases

*(each `impl req` run appends a link here to its `docs/requirements/<use_case>/ad-libs.md`)*

- [course_dropoff](course_dropoff/ad-libs.md) — Course Attendance & Drop-Off. Enrollment capacity and total_sessions_completed implemented; consecutive_absences streak + course_dropoff alert dispatch **deliberately not implemented** — blocked pending confirmation of the Attendance write path for missed sessions. 2 items need review, 4 FYIs.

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
