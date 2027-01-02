# Context Engineering Tests

Tests of the **context engineering** (CE): the Manager and project guidance (`.github/copilot-instructions.md`) and
the context files (`docs/context/*.md`). Unit tests and the BLT check the code; these check what an AI assistant
actually builds when it follows the guidance, blind.

Run them **after a BLT** whenever the guidance changed. Each one is a prompt to paste into an AI assistant (a new
Claude Code session, or an agent) at the Manager root, `build_and_test/genai-logic`.

## The suite

Run them in this order, **cheapest first**, so a broken piece of guidance shows up early and cheaply (see *Fix as you
go*, below):

| Order | Test | Prompt | What it checks | Takes |
|---|---|---|---|---|
| first | **Level 2 diagnostic** | [prompts/level2.md](prompts/level2.md) | the basic_demo tour (`tutor.md`): every command works and every claim is true; no AI build | ~5 min |
| then | **Quick check: the existing-database prompt** | [prompts/three_prompts.md](prompts/three_prompts.md), its first prompt only | the route, the rules and the creation report, on the smallest build | ~3 min |
| then | **The other two prompts** | [prompts/three_prompts.md](prompts/three_prompts.md), the second and third | from no database, and with an interview | ~10 min |
| if security changed | **Keycloak samples** | [prompts/keycloak_samples.md](prompts/keycloak_samples.md) | the Behave tests of the samples that use Keycloak | ~15 min |
| then | **Sample rebuilds** | [prompts/sample_rebuild.md](prompts/sample_rebuild.md), one per row of the table below | guidance the tests above do not reach, compared with the reference sample | 10-20 min each |
| last | **Level 1 diagnostic** | [prompts/level1.md](prompts/level1.md) | `demo_eai` end to end: build, tests, traceability report, live Kafka; a timed report with a verdict | ~20-40 min |

### The sample rebuilds

Each rebuilds a sample blind from its own prompt, then compares the result with the sample, the reference
implementation. Each covers a part of the guidance that the tests above do not. One prompt serves them all:
[prompts/sample_rebuild.md](prompts/sample_rebuild.md), with the prompt file and the reference filled in.

| Test | Prompt | Reference | What it adds |
|---|---|---|---|
| **Change a system** | `samples/prompts/basic_demo_existing_db_iteration.prompt` | `samples/basic_demo_existing_db` | the only test of changing a requirement in an existing project: finds the rule it already has, changes only what changed |
| **A process** | `samples/requirements/basic_demo_process/create_script.md` | `samples/basic_demo_process` | tasks, work queues, a timer, states, the walkthrough: the largest part of the guidance |
| **Subtypes** | `samples/prompts/emp_types.prompt.md` | `samples/data_modeling/demo_emp_types` | kinds of a thing in one table: `show_when` in the Admin App, type guards, SysConfig |
| **An event that never arrives** | `samples/requirements/students_courses/RECREATE_PROMPT.md` | `samples/failure_to_post/students_courses` | logic about a missing row, blocked and flagged, not guessed. Blind: the build reads only the prompt's own instructions and inputs, never the folder's README.md or the prompt's evaluator notes (they describe the traps) |

Later, as time allows: `samples/requirements/customs_demo_clvs/create_script.txt` (a larger domain: lookups, rates,
a reason and a flag), `samples/requirements/demo_ai_rules_supplier/create_script.txt` (the Request Pattern, an AI
choice; needs an AI key), and the modernization scripts (extraction, then "add <package> to project": long enough
to be a level of their own). The other samples repeat what these cover.

If a build agent stops partway (it ran out of context), [prompts/finish_a_build.md](prompts/finish_a_build.md)
finishes that build from where it stopped, rather than starting over.

## How to run

- **Keep the Mac awake:** `caffeinate -ims -t 14400` (4 hours) in a terminal. A sleeping Mac stops the agent, silently.
- **One at a time.** Every test starts a server on port 5656.
- **Move old test projects aside** first (`basic_demo_existing_db`, `demo_eai`, ...): a BLT removes them anyway, and
  the guidance refuses to build into a folder that exists.
- **Read the guidance from disk.** An assistant started in this repo may carry an older copy of the guidance from
  session start (a parent folder's CLAUDE.md loads one). Each prompt says the file on disk wins; the creation report's
  files-read list, with versions, shows what was actually read.
- **Watch the context budget.** The project guidance is several thousand lines. Each prompt says to read it in parts;
  an agent that reads it whole, or prints long logs, runs out of room and stops.

## Fix as you go

- **Stop at the first real finding.** Fix it in gold, then copy the changed files into this Manager (its installed
  package, `venv/lib/python3.13/site-packages/api_logic_server_cli/...`, and its own `.github/`), so the next test
  uses the fix. No BLT is needed for that: run one BLT at the end, to confirm.
- **After a fix, rerun the cheap tests** (Level 2 and the quick check): tests that passed earlier ran on the older
  guidance. Level 1 runs once, last.

## What to check, beyond the verdicts

- **The creation report** (`docs/requirements/project_creation_report.md`): every step's section filled in, in place;
  the chart's `class ... taken` / `skipped` lines agree with the step texts; "Add the derived columns" lists each
  column with its rule; the files-read list gives full paths and versions.
- **The agent's notes on the guidance:** each prompt asks where the guidance was unclear, contradictory or missing.
  That list is the fix list for gold.
- **Claims against the files.** An agent's own summary is not evidence: check it against the report and the code.

## Results

One file per run, in [results/](results/), named by date: what ran, the verdicts, and the findings. The findings
are fixed in gold (`prototypes/base`, `prototypes/manager`), not in the test projects.

## When a fresh build is better than its reference

A test build may beat the reference implementation in `prototypes/manager/samples/` (for example, a guard nobody asked
for). Port the improvement into the sample in gold, rerun its tests, regenerate its report. Do not replace a
documented sample wholesale: its transcript and reports are linked from Docs.
