# Level 1 diagnostic

Paste into a new AI assistant session at the Manager root. Needs Docker for a FULL run.

```text
You are the AI assistant in a GenAI-Logic Manager workspace, and the user has just typed: "run a level 1 diagnostic".

Manager root: build_and_test/genai-logic (venv at ./venv; `source venv/bin/activate` before genai-logic or python).

Read FROM DISK now: .github/copilot-instructions.md, the section that starts "WHEN USER SAYS: \"run a level 1
diagnostic\"", and follow its LEVEL 1 MANDATORY SEQUENCE and report format exactly. Any copy of this guidance you
remember from session start is stale: the file on disk wins.

CONTEXT BUDGET: read large files in parts (offset/limit, or grep); the project guidance is several thousand lines.
Never print a large file, log or JSON response whole: use head/tail/grep, and keep command output short.

Rules beyond the guidance's own: do not read other samples/ projects (stay blind). Edit only files inside demo_eai/.
Never install software. Never run build_load_and_test.py. Stop every server you start by its pid; at the end confirm
port 5656 is free. Do not stop containers that were already running.

When done, reply briefly: the verdict line exactly as printed; scenarios passed/failed/skipped; every deviation; what
the creation report's "Add the derived columns", "Load sample data" and "Smoke-test the rules" sections say, and
whether the chart's class lines match the step texts; and where the guidance was unclear, contradictory or missing
(file and line).
```

**Pass:** the verdict line says PASS (FULL run, every step done as written, all scenarios pass, no deviations).
The report is demo_eai/docs/requirements/level1_diagnostic.md.
